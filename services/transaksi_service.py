"""Service transaksi: mencatat barang masuk/keluar dan menampilkan riwayatnya."""

from datetime import date
from typing import Optional

from models.transaksi import BarangKeluar, BarangMasuk, Transaksi
from services.base_service import BaseService, tangani_error_db


def _filter_tanggal(kolom: str, dari: Optional[date], sampai: Optional[date]):
    """Membuat potongan SQL + parameter untuk filter periode (tanggal saja, tanpa jam)."""
    sql, params = "", []
    if dari is not None:
        sql += f" AND DATE({kolom}) >= %s"
        params.append(dari)
    if sampai is not None:
        sql += f" AND DATE({kolom}) <= %s"
        params.append(sampai)
    return sql, params


class TransaksiService(BaseService):
    @tangani_error_db
    def catat(self, transaksi: Transaksi) -> bool:
        """Mencatat transaksi APA PUN. Inilah polymorphism yang sungguh dipakai aplikasi."""
        self._pastikan_akses(f"barang_{transaksi.jenis}")
        return transaksi.proses_transaksi(self._db)   # masuk -> stok naik, keluar -> stok turun

    @tangani_error_db
    def catat_barang_masuk(self, id_barang: int, id_supplier: int, jumlah, keterangan: str = "") -> BarangMasuk:
        self._pastikan_akses("barang_masuk")
        supplier = self._db.fetch_one("SELECT status FROM supplier WHERE id_supplier = %s", (id_supplier,))
        if supplier is None:
            raise ValueError("Supplier tidak ditemukan.")
        if supplier["status"] != "aktif":
            raise ValueError("Supplier nonaktif tidak dapat dipilih.")
        # Pencatat selalu pengguna yang sedang login (bukan isian dari form)
        transaksi = BarangMasuk(None, id_barang, id_supplier, self._auth.user_aktif.id_user, jumlah, keterangan)
        self.catat(transaksi)
        return transaksi

    @tangani_error_db
    def catat_barang_keluar(self, id_barang: int, jumlah, keterangan: str) -> BarangKeluar:
        self._pastikan_akses("barang_keluar")
        transaksi = BarangKeluar(None, id_barang, self._auth.user_aktif.id_user, jumlah, keterangan)
        self.catat(transaksi)
        return transaksi

    @tangani_error_db
    def riwayat_masuk(self, dari: Optional[date] = None, sampai: Optional[date] = None) -> list[dict]:
        self._pastikan_akses("barang_masuk")
        filter_sql, params = _filter_tanggal("m.tanggal", dari, sampai)
        return self._db.fetch_all(
            "SELECT m.id_masuk, m.tanggal, b.kode_barang, b.nama_barang, s.nama_supplier, "
            "m.jumlah, b.satuan, u.username AS pencatat, m.keterangan "
            "FROM barang_masuk m JOIN barang b ON b.id_barang = m.id_barang "
            "JOIN supplier s ON s.id_supplier = m.id_supplier "
            "JOIN users u ON u.id_user = m.id_user WHERE 1 = 1" + filter_sql +
            " ORDER BY m.tanggal DESC, m.id_masuk DESC", tuple(params))

    @tangani_error_db
    def riwayat_keluar(self, dari: Optional[date] = None, sampai: Optional[date] = None) -> list[dict]:
        self._pastikan_akses("barang_keluar")
        filter_sql, params = _filter_tanggal("k.tanggal", dari, sampai)
        return self._db.fetch_all(
            "SELECT k.id_keluar, k.tanggal, b.kode_barang, b.nama_barang, "
            "k.jumlah, b.satuan, u.username AS pencatat, k.keterangan "
            "FROM barang_keluar k JOIN barang b ON b.id_barang = k.id_barang "
            "JOIN users u ON u.id_user = k.id_user WHERE 1 = 1" + filter_sql +
            " ORDER BY k.tanggal DESC, k.id_keluar DESC", tuple(params))