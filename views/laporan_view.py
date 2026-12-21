"""Halaman Laporan: stok, barang masuk, dan barang keluar (filter periode, ekspor CSV)."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from services.laporan_service import KOLOM_KELUAR, KOLOM_MASUK, KOLOM_STOK
from views.filter_periode import FilterPeriode
from views.komponen import BaseView, TabelData, buat_kolom, format_angka
from views.tema import WARNA, font
from views.widget import KartuBulat, TombolBulat

PUTIH = WARNA["kartu"]

MODE = {   # kunci: (judul tab, spesifikasi kolom, lebar kolom)
    "stok": ("Stok Barang", KOLOM_STOK, {"kode_barang": 90, "nama_barang": 230, "nama_kategori": 140,
                                         "satuan": 80, "stok": 80, "minimum_stok": 110, "status_stok": 110}),
    "masuk": ("Barang Masuk", KOLOM_MASUK, {"tanggal": 132, "kode_barang": 75, "nama_barang": 165,
                                            "nama_supplier": 135, "jumlah": 60, "satuan": 60,
                                            "pencatat": 75, "keterangan": 140}),
    "keluar": ("Barang Keluar", KOLOM_KELUAR, {"tanggal": 132, "kode_barang": 75, "nama_barang": 200,
                                               "jumlah": 65, "satuan": 65, "pencatat": 85, "keterangan": 210}),
}


class LaporanView(BaseView):
    JUDUL = "Laporan"
    MENDUKUNG_PENCARIAN = True
    PLACEHOLDER_CARI = "Cari di laporan..."

    def __init__(self, master, layanan) -> None:
        super().__init__(master, layanan)
        self._mode = "stok"
        self._kata = ""
        self._baris_semua: list = []
        self._baris_tampil: list = []

        kartu = KartuBulat(self, padding=(22, 16))
        kartu.pack(fill="both", expand=True)
        isi = kartu.isi

        atas = tk.Frame(isi, bg=PUTIH)
        atas.pack(fill="x")
        self._tab: dict = {}
        for kunci, (judul, _spesifikasi, _lebar) in MODE.items():
            tombol = TombolBulat(atas, judul, lambda k=kunci: self._ganti_mode(k), gaya="lembut", latar=PUTIH,
                                 tinggi=38, ukuran_font=10, pad_x=34)
            tombol.pack(side="left", padx=(0, 8))
            self._tab[kunci] = tombol
        TombolBulat(atas, "Ekspor CSV", self._ekspor, gaya="utama", latar=PUTIH, tinggi=38, ikon_nama="unduh",
                    ukuran_font=10, pad_x=34).pack(side="right")

        self.wadah_konteks = tk.Frame(isi, bg=PUTIH)
        self.wadah_konteks.pack(fill="x", pady=(12, 0))
        self.var_menipis = tk.BooleanVar(value=False)
        self.cek_menipis = ttk.Checkbutton(self.wadah_konteks, text="Tampilkan hanya stok menipis",
                                           variable=self.var_menipis, style="Kartu.TCheckbutton",
                                           command=self._muat)
        self.filter = FilterPeriode(self.wadah_konteks, self._muat, latar=PUTIH)

        self.wadah_tabel = tk.Frame(isi, bg=PUTIH)
        self.wadah_tabel.pack(fill="both", expand=True, pady=(12, 0))
        self.tabel = None
        self.label_info = tk.Label(isi, text="", bg=PUTIH, fg=WARNA["teks_redup"], font=font(9))
        self.label_info.pack(anchor="w", pady=(8, 0))
        self._atur_tampilan_mode()

    def subjudul_header(self, user) -> str:
        return "Tinjau laporan lalu ekspor ke CSV untuk dibuka atau dicetak lewat Excel."

    # ---------- Mode ----------
    def _ganti_mode(self, mode: str) -> None:
        if mode == self._mode:
            return
        self._mode = mode
        self._atur_tampilan_mode()
        self._muat()

    def _atur_tampilan_mode(self) -> None:
        for kunci, tombol in self._tab.items():
            tombol.atur_gaya("utama" if kunci == self._mode else "lembut")
        self.cek_menipis.pack_forget()
        self.filter.pack_forget()
        if self._mode == "stok":
            self.cek_menipis.pack(anchor="w")
        else:
            self.filter.pack(fill="x")
        if self.tabel is not None:
            self.tabel.destroy()
        _judul, spesifikasi, lebar = MODE[self._mode]
        self.tabel = TabelData(self.wadah_tabel, kolom=buat_kolom(spesifikasi, lebar), tinggi=4,
                               teks_kosong="Tidak ada data untuk laporan ini.")
        self.tabel.pack(fill="both", expand=True)

    # ---------- Data ----------
    def muat_ulang(self) -> None:
        self._muat()

    def _muat(self) -> None:
        laporan = self.layanan.laporan
        if self._mode == "stok":
            ok, baris = self.jalankan(laporan.laporan_stok, hanya_menipis=self.var_menipis.get())
        else:
            try:
                dari, sampai = self.filter.rentang()
            except ValueError:
                return
            ambil = laporan.laporan_masuk if self._mode == "masuk" else laporan.laporan_keluar
            ok, baris = self.jalankan(ambil, dari, sampai)
        if ok:
            self._baris_semua = baris
            self._tampilkan()

    def cari(self, kata_kunci: str) -> None:
        self._kata = kata_kunci.strip().lower()
        self._tampilkan()

    def _tampilkan(self) -> None:
        kata = self._kata
        self._baris_tampil = [b for b in self._baris_semua
                              if not kata or kata in " ".join(str(v or "") for v in b.values()).lower()]
        self.tabel.isi(self._baris_tampil)
        n = len(self._baris_tampil)
        if self._mode == "stok":
            menipis = sum(1 for b in self._baris_tampil if b["status_stok"] == "Menipis")
            self.label_info.configure(text=f"{n} barang · {menipis} menipis")
        else:
            unit = sum(int(b["jumlah"]) for b in self._baris_tampil)
            self.label_info.configure(text=f"{n} transaksi · total {format_angka(unit)} unit")

    # ---------- Ekspor ----------
    def _ekspor(self) -> None:
        induk = self.winfo_toplevel()
        if not self._baris_tampil:
            messagebox.showwarning("Tidak ada data", "Belum ada data pada tampilan ini untuk diekspor.", parent=induk)
            return
        jalur = filedialog.asksaveasfilename(
            parent=induk, title="Simpan laporan", defaultextension=".csv",
            initialfile=self.layanan.laporan.nama_file_default(self._mode), filetypes=[("File CSV", "*.csv")])
        if not jalur:
            return
        ok, jumlah = self.jalankan(self.layanan.laporan.ekspor_csv, jalur, self._baris_tampil,
                                   MODE[self._mode][1])
        if ok:
            messagebox.showinfo("Laporan tersimpan",
                                f"{jumlah} baris disimpan ke:\n{jalur}\n\n"
                                "Buka file ini dengan Excel untuk melihat atau mencetak laporan.", parent=induk)
