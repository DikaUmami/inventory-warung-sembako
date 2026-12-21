"""Jendela utama aplikasi: mengatur perpindahan antara halaman login dan jendela utama."""

import tkinter as tk
from tkinter import messagebox

from config import DB_CONFIG
from database.connection import Database
from services.layanan import Layanan
from views import tema
from views.login_view import LoginView
from views.main_window import MainWindow


class Aplikasi(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Warung Sembako - Inventory Management System")
        self.minsize(1180, 640)
        tema.terapkan(self)
        self.siap = False
        self._halaman = None

        self.db = Database(DB_CONFIG)
        try:
            self.db.connect()
        except ConnectionError as err:
            messagebox.showerror(
                "Database tidak dapat dihubungi",
                f"{err}\n\nPastikan MySQL menyala dan pengaturan di config.py sudah benar.")
            self.destroy()
            return
        self.layanan = Layanan(self.db)
        self.protocol("WM_DELETE_WINDOW", self.tutup)
        self._pusatkan_jendela()
        self.siap = True
        self.tampilkan_login()

    def _pusatkan_jendela(self) -> None:
        """Ukuran jendela mengikuti layar (maksimal 1280x780) lalu diletakkan di tengah."""
        self.update_idletasks()
        layar_w, layar_h = self.winfo_screenwidth(), self.winfo_screenheight()
        lebar, tinggi = min(1280, layar_w - 60), min(780, layar_h - 110)
        x, y = (layar_w - lebar) // 2, max((layar_h - tinggi) // 2 - 20, 0)
        self.geometry(f"{lebar}x{tinggi}+{x}+{y}")

    def _ganti_halaman(self, halaman) -> None:
        if self._halaman is not None:
            self._halaman.destroy()           # halaman lama dihancurkan total (tidak ada sisa data)
        self._halaman = halaman
        halaman.pack(fill="both", expand=True)

    def tampilkan_login(self) -> None:
        self._ganti_halaman(LoginView(self, self.layanan, self.tampilkan_utama))

    def tampilkan_utama(self) -> None:
        self._ganti_halaman(MainWindow(self, self.layanan, self.logout))

    def logout(self) -> None:
        self.layanan.auth.logout()            # sesi dihapus, service menolak semua permintaan
        self.tampilkan_login()

    def tutup(self) -> None:
        self.layanan.auth.logout()
        self.db.close()
        self.destroy()
