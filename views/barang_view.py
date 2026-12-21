"""Halaman Data Barang: tabel, filter kategori/stok menipis, dan formulir tambah/ubah."""

import tkinter as tk
from tkinter import ttk

from views.halaman_daftar import HalamanDaftar
from views.tema import WARNA
from views.widget import PilihanBulat

SEMUA = "Semua kategori"


def _teks_harga(nilai) -> str:
    """Harga untuk kolom isian: 68000.00 -> '68000'."""
    angka = float(nilai)
    return str(int(angka)) if angka.is_integer() else str(angka)


class BarangView(HalamanDaftar):
    JUDUL = "Data Barang"
    IZIN_KELOLA = "barang.kelola"
    PLACEHOLDER_CARI = "Cari barang..."
    SATUAN_DATA = "barang"
    TEKS_KOSONG = "Belum ada barang."
    KOLOM = [("kode_barang", "Kode", 85, "w"), ("nama_barang", "Nama Barang", 200, "w"),
             ("nama_kategori", "Kategori", 110, "w"), ("satuan", "Satuan", 60, "w"),
             ("harga_beli", "Harga Beli", 90, "e"), ("stok", "Stok", 60, "e"), ("minimum_stok", "Min", 50, "e"),
             ("kondisi", "Kondisi", 80, "center"), ("status_teks", "Status", 70, "center")]

    def subjudul_header(self, user) -> str:
        return "Kelola barang, harga beli, dan batas minimum stok."

    # ---------- Filter ----------
    def bangun_filter(self, wadah) -> None:
        self._peta_kategori: dict = {}
        self.var_kategori = tk.StringVar(value=SEMUA)
        self.pilih_kategori = PilihanBulat(wadah, self.var_kategori, [SEMUA], lebar=16,
                                           latar=WARNA["kartu"], pad_y=7, saat_pilih=self.muat_ulang)
        self.pilih_kategori.pack(side="left")
        self.var_menipis = tk.BooleanVar(value=False)
        ttk.Checkbutton(wadah, text="Hanya stok menipis", variable=self.var_menipis,
                        style="Kartu.TCheckbutton", command=self.muat_ulang).pack(side="left", padx=(14, 0))

    def _segarkan_kategori(self) -> None:
        ok, daftar = self.jalankan(self.layanan.kategori.daftar)
        if not ok:
            return
        self._peta_kategori = {k["nama_kategori"]: k["id_kategori"] for k in daftar}
        label = [SEMUA] + list(self._peta_kategori)
        self.pilih_kategori.atur_nilai(label)
        if self.var_kategori.get() not in label:
            self.var_kategori.set(SEMUA)

    def muat_ulang(self) -> None:
        self._segarkan_kategori()
        super().muat_ulang()

    # ---------- Data ----------
    def ambil_data(self, kata_kunci: str) -> list:
        baris = self.layanan.barang.daftar(kata_kunci, id_kategori=self._peta_kategori.get(self.var_kategori.get()),
                                           hanya_menipis=self.var_menipis.get())
        for b in baris:
            b["status_teks"] = b["status"].capitalize()
            if b["status"] != "aktif":
                b["kondisi"] = "-"
            elif b["stok"] == 0:
                b["kondisi"] = "Habis"
            elif b["stok"] <= b["minimum_stok"]:
                b["kondisi"] = "Menipis"
            else:
                b["kondisi"] = "Aman"
        return baris

    def warna_baris(self, baris: dict):
        return "redup" if baris["status"] == "nonaktif" else None

    # ---------- Aksi ----------
    def daftar_aksi(self) -> list:
        return [
            {"teks": "Tambah", "ikon": "tambah", "gaya": "utama", "perintah": self._tambah},
            {"teks": "Ubah", "ikon": "ubah", "perlu_pilihan": True, "ganda": True, "perintah": self._ubah},
            {"teks": "Nonaktifkan", "ikon": "status", "perlu_pilihan": True, "lebar": 140,
             "teks_dinamis": lambda b: "Nonaktifkan" if b["status"] == "aktif" else "Aktifkan",
             "perintah": self._ubah_status},
            {"teks": "Hapus", "ikon": "hapus", "gaya": "garis", "perlu_pilihan": True, "perintah": self._hapus},
        ]

    def _bidang(self) -> list:
        opsi = list(self._peta_kategori.items())
        return [
            {"kunci": "kode_barang", "label": "Kode barang", "placeholder": "mis. BRS-003"},
            {"kunci": "nama_barang", "label": "Nama barang", "placeholder": "mis. Beras Premium 5 kg"},
            {"kunci": "id_kategori", "label": "Kategori", "jenis": "pilihan", "opsi": opsi},
            {"kunci": "satuan", "label": "Satuan", "placeholder": "mis. karung"},
            {"kunci": "harga_beli", "label": "Harga beli (Rp)", "jenis": "angka", "placeholder": "mis. 68000"},
            {"kunci": "minimum_stok", "label": "Minimum stok", "jenis": "angka", "placeholder": "mis. 5"},
        ]

    _CATATAN = "Stok tidak diisi di sini. Stok awal 0 dan bertambah lewat menu Barang Masuk."

    def _tambah(self, _baris) -> None:
        if not self._peta_kategori:
            self.jalankan(self._tolak, "Tambahkan kategori terlebih dahulu di menu Kategori.")
            return

        def simpan(n):
            self.layanan.barang.tambah(n["kode_barang"], n["nama_barang"], n["id_kategori"],
                                       n["satuan"], n["harga_beli"], n["minimum_stok"])
            self.muat_ulang()
        self.buka_form("Tambah Barang", self._bidang(), {}, simpan, "Isi data barang baru.", catatan=self._CATATAN)

    def _ubah(self, baris) -> None:
        awal = dict(baris, harga_beli=_teks_harga(baris["harga_beli"]))

        def simpan(n):
            self.layanan.barang.ubah(baris["id_barang"], n["kode_barang"], n["nama_barang"], n["id_kategori"],
                                     n["satuan"], n["harga_beli"], n["minimum_stok"])
            self.muat_ulang()
        self.buka_form("Ubah Barang", self._bidang(), awal, simpan, "Perbarui data barang.", catatan=self._CATATAN)

    def _ubah_status(self, baris) -> None:
        baru = "nonaktif" if baris["status"] == "aktif" else "aktif"
        if baru == "nonaktif" and not self.konfirmasi(
                "Nonaktifkan barang", f"Nonaktifkan “{baris['nama_barang']}”?\n"
                                      "Barang nonaktif tidak bisa ditransaksikan."):
            return
        self.jalankan_dan_muat(self.layanan.barang.ubah_status, baris["id_barang"], baru)

    def _hapus(self, baris) -> None:
        if self.konfirmasi("Hapus barang", f"Hapus barang “{baris['nama_barang']}”?\n"
                           "Barang yang sudah punya riwayat transaksi tidak dapat dihapus (gunakan Nonaktifkan)."):
            self.jalankan_dan_muat(self.layanan.barang.hapus, baris["id_barang"])

    @staticmethod
    def _tolak(pesan: str):
        raise ValueError(pesan)
