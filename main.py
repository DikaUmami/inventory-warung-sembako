"""Titik masuk aplikasi Inventory Management System Warung Sembako.

Jalankan dari folder utama proyek (venv aktif):
    python main.py
"""

import ctypes

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # Per-Monitor DPI Aware (paling tajam)
except Exception:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

from views.aplikasi import Aplikasi


def main() -> None:
    aplikasi = Aplikasi()
    if aplikasi.siap:  # False jika database tidak bisa dibuka
        aplikasi.mainloop()


if __name__ == "__main__":
    main()