"""Kerangka halaman transaksi: formulir pencatatan di atas, riwayat dengan filter periode di bawah."""

import tkinter as tk
from abc import abstractmethod

from views.filter_periode import FilterPeriode
from views.komponen import BaseView, TabelData, format_angka, normalisasi_angka
from views.tema import WARNA, font
from views.widget import IsianBulat, KartuBulat, PilihanBulat, TombolBulat

PUTIH = WARNA["kartu"]


class HalamanTransaksi(BaseView):
    """Induk halaman Barang Masuk dan Barang Keluar. Subclass mengisi hook di bawah."""

    MENDUKUNG_PENCARIAN = True
    PLACEHOLDER_CARI = "Cari di riwayat..."
    JUDUL_FORM = ""
    LABEL_KOLOM_KEDUA = ""
    LABEL_KETERANGAN = "Keterangan"
    PLACEHOLDER_KETERANGAN = ""
    TEKS_TOMBOL = "Simpan Transaksi"
    JUDUL_RIWAYAT = ""
    KOLOM_RIWAYAT: list = []

    def __init__(self, master, layanan) -> None:
        super().__init__(master, layanan)
        self._peta_barang: dict = {}
        self._baris_semua: list = []
        self._kata = ""
        self._bangun_form()
        self._bangun_riwayat()

    # ---------- Hook untuk subclass ----------
    @abstractmethod
    def bangun_kolom_kedua(self, wadah) -> None:
        """Mengisi kolom tengah formulir (mis. pilihan supplier)."""

    @abstractmethod
    def catat(self, barang: dict, jumlah: str, keterangan: str) -> str:
        """Memanggil service untuk mencatat transaksi. Mengembalikan pesan sukses."""

    @abstractmethod
    def ambil_riwayat(self, dari, sampai) -> list:
        """Mengambil riwayat transaksi pada periode tertentu dari service."""

    def muat_pendukung(self) -> None:
        """Memuat data tambahan (mis. daftar supplier) setiap halaman dibuka."""

    def petunjuk_jumlah(self, barang, jumlah_teks: str) -> str:
        """Teks peringatan tentang jumlah yang diketik (kosong = tidak ada peringatan)."""
        return ""

    def kata_pencarian(self, baris: dict) -> str:
        return " ".join(str(baris.get(k) or "") for k in ("kode_barang", "nama_barang", "pencatat", "keterangan"))

    # ---------- Formulir ----------
    def _sel(self, grid, label: str, baris: int, kolom: int, span: int = 1):
        sel = tk.Frame(grid, bg=PUTIH)
        sel.grid(row=baris, column=kolom, columnspan=span, sticky="new", pady=(0, 4),
                 padx=(0, 14) if kolom + span < 3 else 0)
        tk.Label(sel, text=label, bg=PUTIH, fg=WARNA["teks_redup"], font=font(9, True)).pack(anchor="w")
        return sel

    def _bangun_form(self) -> None:
        kartu = KartuBulat(self, padding=(22, 14))
        kartu.pack(fill="x")
        isi = kartu.isi
        tk.Label(isi, text=self.JUDUL_FORM, bg=PUTIH, fg=WARNA["teks"], font=font(12, True)).pack(anchor="w")
        grid = tk.Frame(isi, bg=PUTIH)
        grid.pack(fill="x", pady=(8, 0))
        for kolom, bobot in enumerate((3, 2, 1)):
            grid.columnconfigure(kolom, weight=bobot, uniform="form")

        self.var_barang, self.var_jumlah, self.var_ket = tk.StringVar(), tk.StringVar(), tk.StringVar()
        sel = self._sel(grid, "Barang", 0, 0)
        self.pilih_barang = PilihanBulat(sel, self.var_barang, [], lebar=22, latar=PUTIH, pad_y=8,
                                         saat_pilih=self._perbarui_info)
        self.pilih_barang.pack(fill="x", pady=(4, 0))
        self.label_stok = tk.Label(sel, text="", bg=PUTIH, fg=WARNA["teks_samar"], font=font(9), anchor="w")
        self.label_stok.pack(fill="x", pady=(4, 0))

        sel2 = self._sel(grid, self.LABEL_KOLOM_KEDUA, 0, 1)
        self.bangun_kolom_kedua(sel2)

        sel3 = self._sel(grid, "Jumlah", 0, 2)
        IsianBulat(sel3, self.var_jumlah, placeholder="0", lebar=6, latar=PUTIH, pad_y=8).pack(fill="x", pady=(4, 0))
        self.var_jumlah.trace_add("write", lambda *_: self._perbarui_info())

        sel4 = self._sel(grid, self.LABEL_KETERANGAN, 1, 0, span=2)
        self.isian_ket = IsianBulat(sel4, self.var_ket, placeholder=self.PLACEHOLDER_KETERANGAN, lebar=30,
                                    latar=PUTIH, pad_y=8)
        self.isian_ket.pack(fill="x", pady=(4, 0))
        self.isian_ket.entry.bind("<Return>", lambda _e: self._simpan())

        wadah_tombol = tk.Frame(grid, bg=PUTIH)
        wadah_tombol.grid(row=1, column=2, sticky="new")
        tk.Label(wadah_tombol, text=" ", bg=PUTIH, font=font(9, True)).pack()     # penyejajar dengan label kolom lain
        self.tombol = TombolBulat(wadah_tombol, self.TEKS_TOMBOL, self._simpan, gaya="utama", latar=PUTIH,
                                  tinggi=42, ikon_nama="centang")
        self.tombol.pack(fill="x", pady=(4, 0))

        self.label_hasil = tk.Label(isi, text="", bg=PUTIH, fg=WARNA["hijau"], font=font(10, True),
                                    anchor="w", justify="left", wraplength=900)
        self.label_hasil.pack(fill="x", pady=(4, 0))

    # ---------- Riwayat ----------
    def _bangun_riwayat(self) -> None:
        kartu = KartuBulat(self, padding=(22, 14))
        kartu.pack(fill="both", expand=True, pady=(14, 0))
        isi = kartu.isi
        atas = tk.Frame(isi, bg=PUTIH)
        atas.pack(fill="x")
        tk.Label(atas, text=self.JUDUL_RIWAYAT, bg=PUTIH, fg=WARNA["teks"], font=font(12, True)).pack(side="left")
        self.label_ringkasan = tk.Label(atas, text="", bg=PUTIH, fg=WARNA["teks_redup"], font=font(9))
        self.label_ringkasan.pack(side="right")
        self.filter = FilterPeriode(isi, self._muat_riwayat, latar=PUTIH)
        self.filter.pack(fill="x", pady=(8, 8))
        self.tabel = TabelData(isi, kolom=self.KOLOM_RIWAYAT, tinggi=3,
                               teks_kosong="Belum ada transaksi pada periode ini.")
        self.tabel.pack(fill="both", expand=True)

    # ---------- Data ----------
    def muat_ulang(self) -> None:
        self._muat_barang()
        self.muat_pendukung()
        self._muat_riwayat()

    def _muat_barang(self) -> None:
        ok, baris = self.jalankan(self.layanan.barang.daftar, hanya_aktif=True)
        if not ok:
            return
        sebelum = self.var_barang.get()
        self._peta_barang = {f"{b['kode_barang']} · {b['nama_barang']}": b for b in baris}
        self.pilih_barang.atur_nilai(list(self._peta_barang))
        if sebelum not in self._peta_barang:
            self.var_barang.set("")
        self._perbarui_info()

    def _muat_riwayat(self) -> None:
        try:
            dari, sampai = self.filter.rentang()
        except ValueError:
            return
        ok, baris = self.jalankan(self.ambil_riwayat, dari, sampai)
        if ok:
            self._baris_semua = baris
            self._tampilkan_riwayat()

    def _tampilkan_riwayat(self) -> None:
        kata = self._kata
        hasil = [b for b in self._baris_semua if not kata or kata in self.kata_pencarian(b).lower()]
        self.tabel.isi(hasil)
        total_unit = sum(int(b["jumlah"]) for b in hasil)
        self.label_ringkasan.configure(text=f"{len(hasil)} transaksi · total {format_angka(total_unit)} unit")

    def cari(self, kata_kunci: str) -> None:
        self._kata = kata_kunci.strip().lower()
        self._tampilkan_riwayat()

    # ---------- Aksi ----------
    def _perbarui_info(self) -> None:
        barang = self._peta_barang.get(self.var_barang.get())
        if barang is None:
            teks, warna = "Pilih barang untuk melihat stoknya.", WARNA["teks_samar"]
        else:
            teks = (f"Stok saat ini: {format_angka(barang['stok'])} {barang['satuan']} · "
                    f"minimum {format_angka(barang['minimum_stok'])}")
            warna = WARNA["perhatian"] if barang["stok"] <= barang["minimum_stok"] else WARNA["teks_redup"]
        peringatan = self.petunjuk_jumlah(barang, self.var_jumlah.get()) if barang else ""
        if peringatan:
            teks, warna = peringatan, WARNA["perhatian"]
        self.label_stok.configure(text=teks, fg=warna)

    def _tampilkan_hasil(self, teks: str, galat: bool) -> None:
        self.label_hasil.configure(text=teks, fg=WARNA["bahaya"] if galat else WARNA["hijau"])

    def _simpan(self) -> None:
        self._tampilkan_hasil("", False)
        barang = self._peta_barang.get(self.var_barang.get())
        try:
            if barang is None:
                raise ValueError("Pilih barang terlebih dahulu.")
            pesan = self.catat(barang, normalisasi_angka(self.var_jumlah.get()), self.var_ket.get())
        except (ValueError, PermissionError, RuntimeError) as err:
            self._tampilkan_hasil(str(err), True)
            return
        self._tampilkan_hasil(pesan, False)
        self.var_jumlah.set("")
        self.var_ket.set("")
        self._muat_barang()
        self._muat_riwayat()
