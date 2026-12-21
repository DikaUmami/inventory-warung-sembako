"""Grafik ringan yang digambar dengan Canvas: donat dan batang horizontal."""

import tkinter as tk
from tkinter import font as tkfont

from views.komponen import format_angka
from views.tema import WARNA, font
from views.widget import persegi_bulat


class DiagramDonat(tk.Canvas):
    """Donat sederhana. segmen: daftar (label, nilai, warna)."""

    def __init__(self, master, ukuran: int = 100, tebal: int = 14, latar: str = "#FFFFFF") -> None:
        super().__init__(master, width=ukuran, height=ukuran, bg=latar, highlightthickness=0, bd=0)
        self._u, self._t = ukuran, tebal

    def atur(self, segmen: list, teks_besar: str, teks_kecil: str = "") -> None:
        self.delete("all")
        pad = self._t / 2 + 2
        kotak = (pad, pad, self._u - pad, self._u - pad)
        self.create_oval(*kotak, outline=WARNA["jalur"], width=self._t)
        total = sum(nilai for _l, nilai, _w in segmen)
        if total > 0:
            mulai = 90                                   # mulai dari jam 12, searah jarum jam
            for _label, nilai, warna in segmen:
                if nilai <= 0:
                    continue
                sapuan = min(nilai / total * 360, 359.9)
                self.create_arc(*kotak, start=mulai, extent=-sapuan, style="arc", outline=warna, width=self._t)
                mulai -= sapuan
        tengah = self._u / 2
        self.create_text(tengah, tengah - (6 if teks_kecil else 0), text=teks_besar,
                         fill=WARNA["teks"], font=font(15, True))
        if teks_kecil:
            self.create_text(tengah, tengah + 13, text=teks_kecil, fill=WARNA["teks_redup"], font=font(8))


class DiagramBatang(tk.Canvas):
    """Batang horizontal berlabel. data: daftar (label, nilai)."""

    TINGGI_BARIS = 24

    def __init__(self, master, latar: str = "#FFFFFF", warna: str = None, lebar_label: int = 112) -> None:
        super().__init__(master, height=self.TINGGI_BARIS, bg=latar, highlightthickness=0, bd=0)
        self._warna = warna or WARNA["teal"]
        self._lebar_label = lebar_label
        self._data: list = []
        self._ukur = tkfont.Font(font=font(9))
        self.bind("<Configure>", lambda _e: self._gambar())

    def atur(self, data: list) -> None:
        self._data = list(data)
        self.configure(height=max(1, len(self._data)) * self.TINGGI_BARIS)
        self._gambar()

    def _potong(self, teks: str, maks: int) -> str:
        if self._ukur.measure(teks) <= maks:
            return teks
        while teks and self._ukur.measure(teks + "…") > maks:
            teks = teks[:-1]
        return teks + "…"

    def _gambar(self) -> None:
        self.delete("all")
        lebar = self.winfo_width()
        if lebar < 40:
            return
        if not self._data:
            self.create_text(0, self.TINGGI_BARIS / 2, text="Belum ada data.", anchor="w",
                             fill=WARNA["teks_redup"], font=font(9))
            return
        maks = max(nilai for _l, nilai in self._data) or 1
        x_batang = self._lebar_label + 8
        panjang = max(lebar - x_batang - 44, 20)
        for i, (label, nilai) in enumerate(self._data):
            y = i * self.TINGGI_BARIS + self.TINGGI_BARIS / 2
            self.create_text(0, y, text=self._potong(label, self._lebar_label), anchor="w",
                             fill=WARNA["teks_redup"], font=font(9))
            persegi_bulat(self, x_batang, y - 5, x_batang + panjang, y + 5, 5, fill=WARNA["jalur"], outline="")
            isi = max(10, panjang * nilai / maks)
            persegi_bulat(self, x_batang, y - 5, x_batang + isi, y + 5, 5, fill=self._warna, outline="")
            self.create_text(lebar, y, text=format_angka(nilai), anchor="e", fill=WARNA["teks"],
                             font=font(9, True))
