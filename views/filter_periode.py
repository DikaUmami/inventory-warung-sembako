"""Filter periode tanggal (dari - sampai) dengan tombol pintas, dipakai riwayat dan laporan."""

import tkinter as tk
from datetime import date, datetime, timedelta

from views.tema import WARNA, font
from views.widget import IsianBulat, TombolBulat

FORMAT_TANGGAL = "%d-%m-%Y"


class FilterPeriode(tk.Frame):
    """Dua kolom tanggal (dd-mm-yyyy) + tombol pintas. `saat_berubah()` dipanggil bila filter berubah."""

    PINTAS = (("Hari ini", 0), ("7 hari", 6), ("30 hari", 29), ("Semua", None))

    def __init__(self, master, saat_berubah, latar: str = "#FFFFFF", awal: int = 29) -> None:
        super().__init__(master, bg=latar)
        self._saat_berubah = saat_berubah
        self.var_dari, self.var_sampai = tk.StringVar(), tk.StringVar()

        tk.Label(self, text="Periode", bg=latar, fg=WARNA["teks_redup"], font=font(9, True)
                 ).pack(side="left", padx=(0, 10))
        self.isian_dari = IsianBulat(self, self.var_dari, placeholder="dd-mm-yyyy", lebar=9,
                                     latar=latar, pad_y=6)
        self.isian_dari.pack(side="left")
        tk.Label(self, text="s/d", bg=latar, fg=WARNA["teks_redup"], font=font(9)).pack(side="left", padx=8)
        self.isian_sampai = IsianBulat(self, self.var_sampai, placeholder="dd-mm-yyyy", lebar=9,
                                       latar=latar, pad_y=6)
        self.isian_sampai.pack(side="left")
        TombolBulat(self, "Terapkan", self._terapkan, gaya="utama", latar=latar, tinggi=34,
                    ukuran_font=9, pad_x=28).pack(side="left", padx=(10, 12))
        for teks, hari in self.PINTAS:
            TombolBulat(self, teks, lambda h=hari: self._pintas(h), gaya="lembut", latar=latar, tinggi=34,
                        ukuran_font=9, pad_x=24).pack(side="left", padx=(0, 6))
        self.label_error = tk.Label(self, text="", bg=latar, fg=WARNA["bahaya"], font=font(9))
        self.label_error.pack(side="left", padx=(6, 0))
        self._isi_pintas(awal)

    def _isi_pintas(self, hari) -> None:
        if hari is None:
            self.var_dari.set("")
            self.var_sampai.set("")
        else:
            sekarang = date.today()
            self.var_dari.set((sekarang - timedelta(days=hari)).strftime(FORMAT_TANGGAL))
            self.var_sampai.set(sekarang.strftime(FORMAT_TANGGAL))
        self.label_error.configure(text="")

    def _pintas(self, hari) -> None:
        self._isi_pintas(hari)
        self._saat_berubah()

    def _baca(self, teks: str):
        teks = teks.strip()
        return datetime.strptime(teks, FORMAT_TANGGAL).date() if teks else None

    def rentang(self):
        """Mengembalikan (dari, sampai) sebagai objek date (atau None jika kosong)."""
        return self._baca(self.var_dari.get()), self._baca(self.var_sampai.get())

    def _terapkan(self) -> None:
        try:
            dari, sampai = self.rentang()
        except ValueError:
            self.label_error.configure(text="Format tanggal: dd-mm-yyyy")
            return
        if dari and sampai and dari > sampai:
            self.label_error.configure(text="Tanggal awal melewati tanggal akhir")
            return
        self.label_error.configure(text="")
        self._saat_berubah()
