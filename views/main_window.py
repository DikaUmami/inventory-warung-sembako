"""Jendela utama setelah login: sidebar navigasi + header + area halaman."""

import tkinter as tk
from datetime import date
from tkinter import messagebox

from views import ikon
from views.barang_view import BarangView
from views.dashboard_view import DashboardView
from views.dialog_password import DialogGantiPassword
from views.kategori_view import KategoriView
from views.keluar_view import BarangKeluarView
from views.komponen import ViewSegeraHadir
from views.laporan_view import LaporanView
from views.masuk_view import BarangMasukView
from views.supplier_view import SupplierView
from views.user_view import PenggunaView
from views.tema import WARNA, font, tanggal_singkat
from views.widget import IsianBulat, PilStatus, persegi_bulat

# Struktur menu: (judul grup, [(izin yang dibutuhkan, teks menu, kunci halaman, nama ikon), ...])
MENU = [
    ("MENU UTAMA", [("dashboard", "Dashboard", "dashboard", "dashboard")]),
    ("DATA MASTER", [("barang.lihat", "Data Barang", "barang", "barang"),
                     ("kategori.lihat", "Kategori", "kategori", "kategori"),
                     ("supplier.lihat", "Supplier", "supplier", "supplier"),
                     ("pengguna.kelola", "Pengguna", "pengguna", "pengguna")]),
    ("TRANSAKSI", [("barang_masuk", "Barang Masuk", "masuk", "masuk"),
                   ("barang_keluar", "Barang Keluar", "keluar", "keluar")]),
    ("LAPORAN", [("laporan", "Laporan", "laporan", "laporan")]),
]

# Peta "kunci menu -> class halaman". Menu yang belum terdaftar memakai ViewSegeraHadir.
PETA_VIEW = {
    "dashboard": DashboardView,
    "barang": BarangView,
    "kategori": KategoriView,
    "supplier": SupplierView,
    "pengguna": PenggunaView,
    "masuk": BarangMasukView,
    "keluar": BarangKeluarView,
    "laporan": LaporanView,
}


class ItemMenu(tk.Canvas):
    """Satu baris menu di sidebar: ikon + teks. Halaman aktif tampil sebagai kapsul terang."""

    TINGGI = 34

    def __init__(self, master, teks: str, nama_ikon: str, perintah) -> None:
        super().__init__(master, height=self.TINGGI, bg=WARNA["sidebar"], highlightthickness=0, bd=0,
                         cursor="hand2")
        self._teks, self._ikon = teks, nama_ikon
        self._aktif = False
        self._hover = False
        self.bind("<Configure>", lambda _e: self._gambar())
        self.bind("<Button-1>", lambda _e: perintah())
        self.bind("<Enter>", lambda _e: self._atur_hover(True))
        self.bind("<Leave>", lambda _e: self._atur_hover(False))

    def _atur_hover(self, nilai: bool) -> None:
        self._hover = nilai
        self._gambar()

    def atur_aktif(self, aktif: bool) -> None:
        self._aktif = aktif
        self._gambar()

    def _gambar(self) -> None:
        lebar = self.winfo_width()
        if lebar < 4:
            return
        self.delete("all")
        if self._aktif:
            persegi_bulat(self, 14, 2, lebar - 14, self.TINGGI - 2, 15, fill=WARNA["pil_aktif"], outline="")
        elif self._hover:
            persegi_bulat(self, 14, 2, lebar - 14, self.TINGGI - 2, 15, fill=WARNA["sidebar_hover"], outline="")
        warna = WARNA["aksen"] if self._aktif else WARNA["sidebar_teks"]
        ikon.gambar(self, self._ikon, 40, self.TINGGI / 2, 16, warna, tebal=1.8)
        self.create_text(62, self.TINGGI / 2, text=self._teks, anchor="w", fill=warna,
                         font=font(10, self._aktif))


class MainWindow(tk.Frame):
    def __init__(self, master, layanan, saat_logout) -> None:
        super().__init__(master, bg=WARNA["latar"])
        self.layanan = layanan
        self._saat_logout = saat_logout
        self._views: dict = {}
        self._menu: dict = {}
        self._kunci_aktif = None

        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._bangun_sidebar()
        self._bangun_area_konten()
        self.tampilkan("dashboard")

    # ---------- Sidebar ----------
    def _bangun_sidebar(self) -> None:
        user = self.layanan.auth.user_aktif
        sidebar = tk.Frame(self, bg=WARNA["sidebar"], width=244)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.pack_propagate(False)

        # Bagian bawah dipasang lebih dulu agar selalu terlihat
        bawah = tk.Frame(sidebar, bg=WARNA["sidebar"])
        bawah.pack(side="bottom", fill="x", pady=(0, 14))
        ItemMenu(bawah, "Ganti Password", "password", self._ganti_password).pack(fill="x", pady=1)
        ItemMenu(bawah, "Keluar", "keluar_app", self._keluar).pack(fill="x", pady=1)

        # Merek
        merek = tk.Frame(sidebar, bg=WARNA["sidebar"])
        merek.pack(fill="x", padx=22, pady=(20, 0))
        logo = tk.Canvas(merek, width=38, height=38, bg=WARNA["sidebar"], highlightthickness=0, bd=0)
        persegi_bulat(logo, 0, 0, 37, 37, 11, fill=WARNA["pil_aktif"], outline="")
        ikon.gambar(logo, "barang", 19, 19, 18, WARNA["aksen"], tebal=1.8)
        logo.pack(side="left", padx=(0, 11))
        teks = tk.Frame(merek, bg=WARNA["sidebar"])
        teks.pack(side="left")
        tk.Label(teks, text="Warung Sembako", bg=WARNA["sidebar"], fg="white", font=font(12, True)
                 ).pack(anchor="w")
        tk.Label(teks, text="Inventory System", bg=WARNA["sidebar"], fg=WARNA["sidebar_redup"],
                 font=font(9)).pack(anchor="w")

        # Identitas pengguna yang sedang login
        profil = tk.Frame(sidebar, bg=WARNA["sidebar"])
        profil.pack(fill="x", padx=22, pady=(16, 4))
        avatar = tk.Canvas(profil, width=40, height=40, bg=WARNA["sidebar"], highlightthickness=0, bd=0)
        avatar.create_oval(1, 1, 39, 39, fill=WARNA["sidebar_hover"], outline=WARNA["sidebar_redup"])
        avatar.create_text(20, 20, text=user.nama_lengkap[:1].upper(), fill="white", font=font(13, True))
        avatar.pack(side="left", padx=(0, 11))
        identitas = tk.Frame(profil, bg=WARNA["sidebar"])
        identitas.pack(side="left")
        tk.Label(identitas, text=user.nama_lengkap, bg=WARNA["sidebar"], fg="white", font=font(10, True)
                 ).pack(anchor="w")
        tk.Label(identitas, text=user.get_role().capitalize(), bg=WARNA["sidebar"],
                 fg=WARNA["sidebar_redup"], font=font(9)).pack(anchor="w")

        # Menu: hanya yang boleh diakses role ini (POLYMORPHISM: user.punya_akses)
        for judul_grup, daftar in MENU:
            boleh = [item for item in daftar if user.punya_akses(item[0])]
            if not boleh:
                continue
            tk.Label(sidebar, text=judul_grup, bg=WARNA["sidebar"], fg=WARNA["sidebar_redup"],
                     font=font(8, True), anchor="w", padx=26).pack(fill="x", pady=(10, 2))
            for _izin, teks_menu, kunci, nama_ikon in boleh:
                item = ItemMenu(sidebar, teks_menu, nama_ikon, lambda k=kunci: self.tampilkan(k))
                item.pack(fill="x", pady=1)
                self._menu[kunci] = item

    # ---------- Area konten ----------
    def _bangun_area_konten(self) -> None:
        area = tk.Frame(self, bg=WARNA["latar"])
        area.grid(row=0, column=1, sticky="nsew", padx=30, pady=(22, 18))

        kepala = tk.Frame(area, bg=WARNA["latar"])
        kepala.pack(fill="x", pady=(0, 16))
        kiri = tk.Frame(kepala, bg=WARNA["latar"])
        kiri.pack(side="left")
        self.var_judul, self.var_sub = tk.StringVar(), tk.StringVar()
        tk.Label(kiri, textvariable=self.var_judul, bg=WARNA["latar"], fg=WARNA["teks"],
                 font=font(20, True)).pack(anchor="w")
        tk.Label(kiri, textvariable=self.var_sub, bg=WARNA["latar"], fg=WARNA["teks_redup"],
                 font=font(10)).pack(anchor="w", pady=(2, 0))

        kanan = tk.Frame(kepala, bg=WARNA["latar"])
        kanan.pack(side="right")
        self.chip_tanggal = PilStatus(kanan, tanggal_singkat(date.today()), WARNA["teks_redup"],
                                      WARNA["kartu"], latar=WARNA["latar"], ukuran=10, tebal=False,
                                      pad_x=16, tinggi=40)
        self.chip_tanggal.pack(side="right")
        self.var_cari = tk.StringVar()
        self.kotak_cari = IsianBulat(kanan, self.var_cari, placeholder="Cari barang...", ikon_nama="cari",
                                     lebar=18, latar=WARNA["latar"], kapsul=True, isi=WARNA["kartu"], pad_y=9)
        self.var_cari.trace_add("write", self._saat_cari)

        self.wadah = tk.Frame(area, bg=WARNA["latar"])
        self.wadah.pack(fill="both", expand=True)

    def _saat_cari(self, *_args) -> None:
        view = self._views.get(self._kunci_aktif)
        if view is not None and view.MENDUKUNG_PENCARIAN:
            view.cari(self.var_cari.get())

    def tampilkan(self, kunci: str) -> None:
        user = self.layanan.auth.user_aktif
        self.var_cari.set("")                   # pencarian dikosongkan saat berpindah halaman
        if self._kunci_aktif and self._kunci_aktif in self._views:
            self._views[self._kunci_aktif].pack_forget()
            self._menu[self._kunci_aktif].atur_aktif(False)
        if kunci not in self._views:
            kelas = PETA_VIEW.get(kunci)
            if kelas:
                self._views[kunci] = kelas(self.wadah, self.layanan)
            else:
                judul = next(t for _g, d in MENU for _i, t, k, _ik in d if k == kunci)
                self._views[kunci] = ViewSegeraHadir(self.wadah, self.layanan, judul)
        view = self._views[kunci]
        view.pack(fill="both", expand=True)
        view.muat_ulang()                       # POLYMORPHISM: tiap halaman punya isi berbeda
        self.var_judul.set(view.judul_header(user))
        self.var_sub.set(view.subjudul_header(user))
        if view.MENDUKUNG_PENCARIAN:
            self.kotak_cari.atur_placeholder(view.PLACEHOLDER_CARI)
            self.kotak_cari.pack(side="right", padx=(0, 12), after=self.chip_tanggal)
        else:
            self.kotak_cari.pack_forget()
        self._menu[kunci].atur_aktif(True)
        self._kunci_aktif = kunci

    # ---------- Aksi ----------
    def _ganti_password(self) -> None:
        DialogGantiPassword(self.winfo_toplevel(), self.layanan)

    def _keluar(self) -> None:
        if messagebox.askyesno("Keluar", "Yakin ingin keluar dari aplikasi?", parent=self.winfo_toplevel()):
            self._saat_logout()
