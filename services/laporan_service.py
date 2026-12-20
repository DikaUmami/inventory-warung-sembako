"""Service laporan: ringkasan dashboard, laporan stok/masuk/keluar, dan ekspor CSV."""

import csv
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Optional

from services.base_service import BaseService, tangani_error_db
from services.transaksi_service import TransaksiService

# Pemisah titik koma dipilih karena Excel dengan pengaturan regional Indonesia
# memakai ";" sebagai pemisah kolom (bukan ",").
PEMISAH_CSV = ";"

# Spesifikasi kolom: (nama kunci di data, judul kolom). Dipakai tabel GUI dan file CSV.
KOLOM_STOK = [
    ("kode_barang", "Kode"), ("nama_barang", "Nama Barang"), ("nama_kategori", "Kategori"),
    ("satuan", "Satuan"), ("stok", "Stok"), ("minimum_stok", "Minimum Stok"),
    ("status_stok", "Status Stok"),
]
KOLOM_MASUK = [
    ("tanggal", "Tanggal"), ("kode_barang", "Kode"), ("nama_barang", "Nama Barang"),
    ("nama_supplier", "Supplier"), ("jumlah", "Jumlah"), ("satuan", "Satuan"),
    ("pencatat", "Pencatat"), ("keterangan", "Keterangan"),
]
KOLOM_KELUAR = [
    ("tanggal", "Tanggal"), ("kode_barang", "Kode"), ("nama_barang", "Nama Barang"),
    ("jumlah", "Jumlah"), ("satuan", "Satuan"), ("pencatat", "Pencatat"),
    ("keterangan", "Keterangan"),
]


def _aman_untuk_excel(teks: str) -> str:
    """Mencegah 'CSV injection': teks berawalan = + - @ bisa dijalankan Excel sebagai rumus."""
    return "'" + teks if teks[:1] in ("=", "+", "-", "@") else teks


def _ke_teks(nilai) -> object:
    """Mengubah nilai dari database menjadi sel CSV yang rapi."""
    if nilai is None:
        return ""
    if isinstance(nilai, datetime):
        return nilai.strftime("%d-%m-%Y %H:%M")
    if isinstance(nilai, Decimal):
        return float(nilai)
    if isinstance(nilai, str):
        return _aman_untuk_excel(nilai)
    return nilai


class LaporanService(BaseService):
    def __init__(self, db, auth) -> None:
        super().__init__(db, auth)
        self.__transaksi = TransaksiService(db, auth)   # memakai ulang query riwayat

    # ---------- Dashboard ----------
    @tangani_error_db
    def ringkasan_dashboard(self, hari: int = 30) -> dict:
        """Angka-angka ringkas untuk kartu dashboard (ringkasan transaksi: N hari terakhir)."""
        self._pastikan_akses("dashboard")
        sampai = date.today()
        dari = sampai - timedelta(days=hari - 1)

        barang = self._db.fetch_one(
            "SELECT COUNT(*) AS jenis, COALESCE(SUM(stok), 0) AS total_stok, "
            "COALESCE(SUM(stok <= minimum_stok), 0) AS menipis "
            "FROM barang WHERE status = 'aktif'")

        def ringkas(tabel: str) -> dict:
            row = self._db.fetch_one(
                f"SELECT COUNT(*) AS transaksi, COALESCE(SUM(jumlah), 0) AS unit "
                f"FROM {tabel} WHERE DATE(tanggal) BETWEEN %s AND %s", (dari, sampai))
            return {"transaksi": int(row["transaksi"]), "unit": int(row["unit"])}

        return {
            "total_jenis_barang": int(barang["jenis"]),
            "total_stok": int(barang["total_stok"]),
            "stok_menipis": int(barang["menipis"]),
            "masuk": ringkas("barang_masuk"),
            "keluar": ringkas("barang_keluar"),
            "periode": (dari, sampai),
        }

    # ---------- Laporan ----------
    @tangani_error_db
    def laporan_stok(self, hanya_menipis: bool = False, hanya_aktif: bool = True) -> list[dict]:
        self._pastikan_akses("laporan")
        sql = ("SELECT b.kode_barang, b.nama_barang, k.nama_kategori, b.satuan, b.stok, "
               "b.minimum_stok, "
               "CASE WHEN b.stok <= b.minimum_stok THEN 'Menipis' ELSE 'Aman' END AS status_stok "
               "FROM barang b JOIN kategori k ON k.id_kategori = b.id_kategori WHERE 1 = 1")
        if hanya_aktif:
            sql += " AND b.status = 'aktif'"
        if hanya_menipis:
            sql += " AND b.stok <= b.minimum_stok"
        return self._db.fetch_all(sql + " ORDER BY b.nama_barang")

    @tangani_error_db
    def laporan_masuk(self, dari: Optional[date] = None, sampai: Optional[date] = None) -> list[dict]:
        self._pastikan_akses("laporan")
        return self.__transaksi.riwayat_masuk(dari, sampai)

    @tangani_error_db
    def laporan_keluar(self, dari: Optional[date] = None, sampai: Optional[date] = None) -> list[dict]:
        self._pastikan_akses("laporan")
        return self.__transaksi.riwayat_keluar(dari, sampai)

    # ---------- Ekspor ----------
    @staticmethod
    def nama_file_default(jenis: str) -> str:
        return f"laporan_{jenis}_{datetime.now():%Y%m%d_%H%M%S}.csv"

    def ekspor_csv(self, jalur: str, baris: list[dict], kolom: list[tuple[str, str]]) -> int:
        """Menulis laporan ke file CSV (bisa dibuka di Excel). Mengembalikan jumlah baris data."""
        self._pastikan_akses("laporan")
        try:
            # utf-8-sig = UTF-8 dengan "BOM" agar Excel membaca huruf dengan benar
            with open(jalur, "w", newline="", encoding="utf-8-sig") as berkas:
                penulis = csv.writer(berkas, delimiter=PEMISAH_CSV)
                penulis.writerow([judul for _, judul in kolom])
                for data in baris:
                    penulis.writerow([_ke_teks(data.get(kunci)) for kunci, _ in kolom])
        except OSError as err:
            raise RuntimeError(f"Gagal menyimpan file: {err.strerror or err}") from err
        return len(baris)