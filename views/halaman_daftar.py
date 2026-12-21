"""Kelas dasar halaman data master (tabel + tombol aksi + pencarian)."""

import tkinter as tk
from abc import abstractmethod
from tkinter import messagebox

from views.form import DialogForm
from views.komponen import BaseView, TabelData
from views.tema import WARNA, font
from views.widget import KartuBulat, TombolBulat

PUTIH = WARNA["kartu"]


class HalamanDaftar(BaseView):
    """Kerangka halaman CRUD. Subclass cukup mengisi KOLOM, ambil_data(), dan daftar_aksi().

    Tombol aksi hanya tampil untuk pengguna yang punya izin IZIN_KELOLA (Admin).
    Petugas melihat tabel yang sama dalam mode "hanya lihat".
    """

    MENDUKUNG_PENCARIAN = True
    IZIN_KELOLA = ""
    KOLOM: list = []
    TEKS_KOSONG = "Belum ada data."
    SATUAN_DATA = "data"

    def __init__(self, master, layanan) -> None:
        super().__init__(master, layanan)
        self._kata = ""
        self._aksi: list = []                   # pasangan (tombol, definisi aksi)
        self._boleh_kelola = layanan.auth.user_aktif.punya_akses(self.IZIN_KELOLA)

        kartu = KartuBulat(self, padding=(22, 16))
        kartu.pack(fill="both", expand=True)
        isi = kartu.isi
        bilah = tk.Frame(isi, bg=PUTIH)
        bilah.pack(fill="x")
        kiri = tk.Frame(bilah, bg=PUTIH)
        kiri.pack(side="left")
        self.bangun_filter(kiri)
        kanan = tk.Frame(bilah, bg=PUTIH)
        kanan.pack(side="right")
        self._bangun_tombol(kanan)

        self.tabel = TabelData(isi, kolom=self.KOLOM, tinggi=5, teks_kosong=self.TEKS_KOSONG,
                               warna_baris=self.warna_baris, saat_pilih=self._perbarui_tombol,
                               saat_klik_ganda=self._klik_ganda)
        self.tabel.pack(fill="both", expand=True, pady=(12, 0))
        self.label_info = tk.Label(isi, text="", bg=PUTIH, fg=WARNA["teks_redup"], font=font(9))
        self.label_info.pack(anchor="w", pady=(8, 0))
        self._perbarui_tombol()                 # keadaan awal: tombol yang butuh pilihan dinonaktifkan

    # ---------- Hook untuk subclass ----------
    @abstractmethod
    def ambil_data(self, kata_kunci: str) -> list:
        """Mengambil daftar baris (list of dict) dari service."""

    def daftar_aksi(self) -> list:
        """Daftar tombol: dict(teks, ikon, gaya, perintah, perlu_pilihan, ganda, teks_dinamis, lebar)."""
        return []

    def bangun_filter(self, wadah) -> None:
        """Tempat subclass menambah filter di sisi kiri bilah alat."""

    def warna_baris(self, baris: dict):
        return None

    # ---------- Tombol ----------
    def _bangun_tombol(self, wadah) -> None:
        if not self._boleh_kelola:
            tk.Label(wadah, text="Mode lihat saja: perubahan data hanya dapat dilakukan Admin.",
                     bg=PUTIH, fg=WARNA["teks_redup"], font=font(9)).pack(side="right")
            return
        for aksi in self.daftar_aksi():
            tombol = TombolBulat(wadah, aksi["teks"], lambda a=aksi: self._jalankan_aksi(a),
                                 gaya=aksi.get("gaya", "lembut"), latar=PUTIH, tinggi=38,
                                 ikon_nama=aksi.get("ikon"), lebar=aksi.get("lebar"), ukuran_font=9,
                                 pad_x=28)
            tombol.pack(side="left", padx=(8, 0))
            self._aksi.append((tombol, aksi))

    def _perbarui_tombol(self) -> None:
        baris = self.tabel.terpilih()
        for tombol, aksi in self._aksi:
            tombol.nonaktifkan(aksi.get("perlu_pilihan", False) and baris is None)
            if baris is not None and "teks_dinamis" in aksi:
                tombol.atur_teks(aksi["teks_dinamis"](baris))

    def _jalankan_aksi(self, aksi: dict) -> None:
        baris = self.tabel.terpilih()
        if aksi.get("perlu_pilihan") and baris is None:
            return
        aksi["perintah"](baris)

    def _klik_ganda(self) -> None:
        if self.tabel.terpilih() is None:
            return
        for _tombol, aksi in self._aksi:
            if aksi.get("ganda"):
                self._jalankan_aksi(aksi)
                return

    # ---------- Data ----------
    def muat_ulang(self) -> None:
        ok, data = self.jalankan(self.ambil_data, self._kata)
        if ok:
            self.tabel.isi(data)
            keterangan = f"{len(data)} {self.SATUAN_DATA}"
            if self._kata:
                keterangan += f" · hasil pencarian “{self._kata}”"
            self.label_info.configure(text=keterangan)
        self._perbarui_tombol()

    def cari(self, kata_kunci: str) -> None:
        kata = kata_kunci.strip()
        if kata != self._kata:
            self._kata = kata
            self.muat_ulang()

    # ---------- Alat bantu untuk subclass ----------
    def buka_form(self, judul, bidang, nilai_awal, saat_simpan, subjudul="", teks_simpan="Simpan", catatan="") -> None:
        DialogForm(self.winfo_toplevel(), judul, subjudul, bidang, nilai_awal, saat_simpan, teks_simpan, catatan)

    def konfirmasi(self, judul: str, pesan: str) -> bool:
        return messagebox.askyesno(judul, pesan, parent=self.winfo_toplevel())

    def jalankan_dan_muat(self, fungsi, *args) -> bool:
        """Menjalankan aksi service, lalu memuat ulang tabel jika berhasil."""
        ok, _ = self.jalankan(fungsi, *args)
        if ok:
            self.muat_ulang()
        return ok
