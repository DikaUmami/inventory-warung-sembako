"""Dialog untuk mengganti password pengguna yang sedang login."""

import tkinter as tk
from tkinter import messagebox

from views.tema import WARNA, font
from views.widget import IsianBulat, KartuBulat, TombolBulat

PUTIH = WARNA["kartu"]


class DialogGantiPassword(tk.Toplevel):
    def __init__(self, master, layanan) -> None:
        super().__init__(master)
        self.layanan = layanan
        self.title("Ganti Password")
        self.resizable(False, False)
        self.transient(master)
        self.configure(bg=WARNA["latar"])

        kartu = KartuBulat(self, latar=WARNA["latar"], radius=22, padding=(34, 30))
        kartu.pack(padx=18, pady=18)
        isi = kartu.isi
        tk.Label(isi, text="Ganti Password", bg=PUTIH, fg=WARNA["teks"], font=font(16, True)).pack(anchor="w")
        tk.Label(isi, text="Gunakan password baru yang sulit ditebak.", bg=PUTIH, fg=WARNA["teks_redup"],
                 font=font(10)).pack(anchor="w", pady=(2, 18))

        self.var_lama, self.var_baru, self.var_ulang = tk.StringVar(), tk.StringVar(), tk.StringVar()
        daftar = (("Password lama", self.var_lama), ("Password baru (minimal 6 karakter)", self.var_baru),
                  ("Ulangi password baru", self.var_ulang))
        self._entries = []
        for label, var in daftar:
            tk.Label(isi, text=label, bg=PUTIH, fg=WARNA["teks_redup"], font=font(9, True)).pack(anchor="w")
            isian = IsianBulat(isi, var, sembunyi=True, ikon_nama="password", lebar=26, latar=PUTIH)
            isian.pack(fill="x", pady=(5, 12))
            isian.entry.bind("<Return>", lambda _e: self._simpan())
            self._entries.append(isian.entry)
        self._entries[0].focus_set()

        self.label_error = tk.Label(isi, text="", bg=PUTIH, fg=WARNA["bahaya"], font=font(9),
                                    wraplength=320, justify="left", anchor="nw", height=2)
        self.label_error.pack(fill="x")
        tombol = tk.Frame(isi, bg=PUTIH)
        tombol.pack(fill="x", pady=(6, 0))
        TombolBulat(tombol, "Simpan", self._simpan, gaya="utama", latar=PUTIH).pack(side="right")
        TombolBulat(tombol, "Batal", self.destroy, gaya="garis", latar=PUTIH).pack(side="right", padx=(0, 10))

        self.bind("<Escape>", lambda _e: self.destroy())
        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - self.winfo_width()) // 2
        y = master.winfo_rooty() + (master.winfo_height() - self.winfo_height()) // 3
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        self.grab_set()

    def _simpan(self) -> None:
        if self.var_baru.get() != self.var_ulang.get():
            self.label_error.configure(text="Konfirmasi password baru tidak sama.")
            return
        try:
            self.layanan.auth.ganti_password(self.var_lama.get(), self.var_baru.get())
        except (ValueError, PermissionError, RuntimeError) as err:
            self.label_error.configure(text=str(err))
            return
        messagebox.showinfo("Berhasil", "Password berhasil diganti.", parent=self)
        self.destroy()
