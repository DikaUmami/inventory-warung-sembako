"""Halaman login: kartu putih membulat di atas latar biru-abu yang lembut."""

import tkinter as tk

from views.tema import WARNA, font
from views.widget import IkonKotak, IsianBulat, KartuBulat, TombolBulat

PUTIH = WARNA["kartu"]


class LoginView(tk.Frame):
    def __init__(self, master, layanan, saat_berhasil) -> None:
        super().__init__(master, bg=WARNA["latar"])
        self.layanan = layanan
        self._saat_berhasil = saat_berhasil

        self._kanvas = tk.Canvas(self, bg=WARNA["latar"], highlightthickness=0, bd=0)
        self._kanvas.pack(fill="both", expand=True)
        self._kanvas.bind("<Configure>", self._gambar_hiasan)
        self._bangun_kartu()
        self.entry_user.focus_set()

    def _gambar_hiasan(self, event) -> None:
        """Lingkaran-lingkaran lembut di sudut agar latar tidak terasa datar."""
        k, w, h = self._kanvas, event.width, event.height
        k.delete("hias")
        k.create_oval(-0.10 * w, -0.32 * h, 0.27 * w, 0.40 * h, fill="#D4E7ED", outline="", tags="hias")
        k.create_oval(0.78 * w, 0.64 * h, 1.12 * w, 1.30 * h, fill="#D1E4EB", outline="", tags="hias")
        k.create_oval(0.82 * w, -0.16 * h, 0.96 * w, 0.10 * h, fill="#E6F1F5", outline="", tags="hias")
        k.create_oval(0.04 * w, 0.82 * h, 0.14 * w, 0.98 * h, fill="#E6F1F5", outline="", tags="hias")
        k.tag_lower("hias")

    def _bangun_kartu(self) -> None:
        self.kartu = KartuBulat(self._kanvas, latar=WARNA["latar"], radius=26, padding=(46, 40))
        self.kartu.place(relx=0.5, rely=0.5, anchor="center")
        isi = self.kartu.isi

        # Merek
        merek = tk.Frame(isi, bg=PUTIH)
        merek.pack(anchor="w")
        IkonKotak(merek, "barang", WARNA["pil_aktif"], WARNA["aksen"], PUTIH, 52).pack(side="left", padx=(0, 14))
        teks = tk.Frame(merek, bg=PUTIH)
        teks.pack(side="left")
        tk.Label(teks, text="Warung Sembako", bg=PUTIH, fg=WARNA["teks"], font=font(17, True)).pack(anchor="w")
        tk.Label(teks, text="Inventory Management System", bg=PUTIH, fg=WARNA["teks_redup"],
                 font=font(9)).pack(anchor="w")

        tk.Label(isi, text="Selamat datang kembali", bg=PUTIH, fg=WARNA["teks"],
                 font=font(15, True)).pack(anchor="w", pady=(30, 0))
        tk.Label(isi, text="Masuk untuk melanjutkan ke aplikasi", bg=PUTIH, fg=WARNA["teks_redup"],
                 font=font(10)).pack(anchor="w", pady=(2, 20))

        # Isian
        self.var_user, self.var_pass = tk.StringVar(), tk.StringVar()
        tk.Label(isi, text="Username", bg=PUTIH, fg=WARNA["teks_redup"], font=font(9, True)).pack(anchor="w")
        self.isian_user = IsianBulat(isi, self.var_user, placeholder="Masukkan username",
                                     ikon_nama="pengguna", lebar=32, latar=PUTIH)
        self.isian_user.pack(fill="x", pady=(5, 14))
        tk.Label(isi, text="Password", bg=PUTIH, fg=WARNA["teks_redup"], font=font(9, True)).pack(anchor="w")
        self.isian_pass = IsianBulat(isi, self.var_pass, placeholder="Masukkan password",
                                     ikon_nama="password", sembunyi=True, lebar=26, latar=PUTIH)
        self.isian_pass.pack(fill="x", pady=(5, 0))
        self.entry_user, self.entry_pass = self.isian_user.entry, self.isian_pass.entry

        # Pesan gagal login (ruangnya selalu disediakan agar tata letak tidak bergeser)
        self.label_error = tk.Label(isi, text="", bg=PUTIH, fg=WARNA["bahaya"], font=font(9),
                                    wraplength=340, justify="left", anchor="nw", height=2)
        self.label_error.pack(fill="x", pady=(8, 4))

        self.tombol = TombolBulat(isi, "Masuk", self._masuk, gaya="utama", latar=PUTIH, tinggi=46)
        self.tombol.pack(fill="x")
        tk.Label(isi, text="Lupa password? Hubungi Admin warung.", bg=PUTIH, fg=WARNA["teks_samar"],
                 font=font(9)).pack(pady=(16, 0))

        for entry in (self.entry_user, self.entry_pass):
            entry.bind("<Return>", self._masuk)
            entry.bind("<Key>", lambda _e: self.label_error.configure(text=""))

    def _masuk(self, _event=None) -> None:
        try:
            self.layanan.auth.login(self.var_user.get(), self.var_pass.get())
        except (ValueError, RuntimeError) as err:
            self.label_error.configure(text=str(err))     # pesan gagal login tampil di formulir
            self.var_pass.set("")
            self.entry_pass.focus_set()
            return
        self.var_pass.set("")
        self._saat_berhasil()
