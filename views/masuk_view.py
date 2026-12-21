"""Halaman Barang Masuk: catat penerimaan barang dari supplier dan lihat riwayatnya."""

import tkinter as tk

from services.laporan_service import KOLOM_MASUK
from views.halaman_transaksi import HalamanTransaksi
from views.komponen import buat_kolom, format_angka
from views.tema import WARNA
from views.widget import PilihanBulat


class BarangMasukView(HalamanTransaksi):
    JUDUL = "Barang Masuk"
    JUDUL_FORM = "Catat barang masuk"
    LABEL_KOLOM_KEDUA = "Supplier"
    LABEL_KETERANGAN = "Keterangan (opsional)"
    PLACEHOLDER_KETERANGAN = "mis. Restock mingguan"
    TEKS_TOMBOL = "Simpan"
    JUDUL_RIWAYAT = "Riwayat barang masuk"
    PLACEHOLDER_CARI = "Cari di riwayat..."
    KOLOM_RIWAYAT = buat_kolom(KOLOM_MASUK, {"tanggal": 132, "kode_barang": 75, "nama_barang": 160,
                                             "nama_supplier": 135, "jumlah": 60, "satuan": 60,
                                             "pencatat": 75, "keterangan": 140})

    def subjudul_header(self, user) -> str:
        return "Setiap barang masuk otomatis menambah stok."

    def bangun_kolom_kedua(self, wadah) -> None:
        self._peta_supplier: dict = {}
        self.var_supplier = tk.StringVar()
        self.pilih_supplier = PilihanBulat(wadah, self.var_supplier, [], lebar=16, latar=WARNA["kartu"], pad_y=8)
        self.pilih_supplier.pack(fill="x", pady=(4, 0))

    def muat_pendukung(self) -> None:
        ok, daftar = self.jalankan(self.layanan.supplier.daftar, hanya_aktif=True)
        if not ok:
            return
        sebelum = self.var_supplier.get()
        self._peta_supplier = {s["nama_supplier"]: s["id_supplier"] for s in daftar}
        self.pilih_supplier.atur_nilai(list(self._peta_supplier))
        if sebelum not in self._peta_supplier:
            self.var_supplier.set("")

    def kata_pencarian(self, baris: dict) -> str:
        return super().kata_pencarian(baris) + " " + str(baris.get("nama_supplier") or "")

    def ambil_riwayat(self, dari, sampai) -> list:
        return self.layanan.transaksi.riwayat_masuk(dari, sampai)

    def catat(self, barang: dict, jumlah: str, keterangan: str) -> str:
        id_supplier = self._peta_supplier.get(self.var_supplier.get())
        if id_supplier is None:
            raise ValueError("Pilih supplier terlebih dahulu.")
        transaksi = self.layanan.transaksi.catat_barang_masuk(barang["id_barang"], id_supplier, jumlah, keterangan)
        stok_baru = self.layanan.barang.ambil(barang["id_barang"]).stok
        return (f"Tersimpan: +{transaksi.jumlah} {barang['satuan']} {barang['nama_barang']}. "
                f"Stok sekarang {format_angka(stok_baru)}.")
