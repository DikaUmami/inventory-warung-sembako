"""Halaman Barang Keluar: catat barang yang keluar (terjual/rusak/dipakai) dan lihat riwayatnya."""

import tkinter as tk

from services.laporan_service import KOLOM_KELUAR
from views.halaman_transaksi import HalamanTransaksi
from views.komponen import buat_kolom, format_angka, normalisasi_angka
from views.tema import WARNA
from views.widget import PilihanBulat

ALASAN = ("Terjual", "Dipakai sendiri", "Rusak / kedaluwarsa", "Lainnya")


class BarangKeluarView(HalamanTransaksi):
    JUDUL = "Barang Keluar"
    JUDUL_FORM = "Catat barang keluar"
    LABEL_KOLOM_KEDUA = "Alasan umum"
    LABEL_KETERANGAN = "Keterangan (wajib)"
    PLACEHOLDER_KETERANGAN = "mis. Terjual ke pelanggan"
    TEKS_TOMBOL = "Simpan"
    JUDUL_RIWAYAT = "Riwayat barang keluar"
    PLACEHOLDER_CARI = "Cari di riwayat..."
    KOLOM_RIWAYAT = buat_kolom(KOLOM_KELUAR, {"tanggal": 132, "kode_barang": 75, "nama_barang": 200,
                                              "jumlah": 65, "satuan": 65, "pencatat": 85, "keterangan": 210})

    def subjudul_header(self, user) -> str:
        return "Setiap barang keluar otomatis mengurangi stok. Stok tidak boleh kurang dari nol."

    def bangun_kolom_kedua(self, wadah) -> None:
        self.var_alasan = tk.StringVar()
        self.pilih_alasan = PilihanBulat(wadah, self.var_alasan, list(ALASAN), lebar=16, latar=WARNA["kartu"],
                                         pad_y=8, saat_pilih=self._saat_pilih_alasan)
        self.pilih_alasan.pack(fill="x", pady=(4, 0))

    def _saat_pilih_alasan(self) -> None:
        """Alasan umum mengisi kolom keterangan (masih bisa diedit)."""
        alasan = self.var_alasan.get()
        self.var_ket.set("" if alasan == "Lainnya" else alasan)
        self.isian_ket.entry.focus_set()

    def petunjuk_jumlah(self, barang, jumlah_teks: str) -> str:
        try:
            jumlah = int(normalisasi_angka(jumlah_teks))
        except ValueError:
            return ""
        if jumlah > barang["stok"]:
            return f"Jumlah melebihi stok tersedia ({format_angka(barang['stok'])} {barang['satuan']})."
        return ""

    def ambil_riwayat(self, dari, sampai) -> list:
        return self.layanan.transaksi.riwayat_keluar(dari, sampai)

    def catat(self, barang: dict, jumlah: str, keterangan: str) -> str:
        transaksi = self.layanan.transaksi.catat_barang_keluar(barang["id_barang"], jumlah, keterangan)
        stok_baru = self.layanan.barang.ambil(barang["id_barang"]).stok
        self.var_alasan.set("")
        return (f"Tersimpan: -{transaksi.jumlah} {barang['satuan']} {barang['nama_barang']}. "
                f"Stok sekarang {format_angka(stok_baru)}.")
