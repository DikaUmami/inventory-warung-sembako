"""Widget kustom bersudut membulat (digambar dengan Canvas)."""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

from views import ikon
from views.tema import WARNA, font


def persegi_bulat(kanvas, x1, y1, x2, y2, radius, **opsi):
    """Menggambar persegi panjang bersudut membulat (radius besar = bentuk kapsul)."""
    r = max(0, min(radius, (x2 - x1) / 2, (y2 - y1) / 2))
    titik = [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1,
             x2, y1, x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r,
             x2, y2, x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2,
             x1, y2, x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1]
    return kanvas.create_polygon(titik, smooth=True, splinesteps=16, **opsi)


class KartuBulat(tk.Frame):
    """Panel bersudut membulat. Letakkan widget lain di dalam `self.isi`.

    `latar` = warna di belakang kartu (agar sudutnya menyatu dengan halaman).
    """

    def __init__(self, master, latar=None, warna=None, garis=None, radius=16, padding=18) -> None:
        latar = latar or WARNA["latar"]
        super().__init__(master, bg=latar)
        self._warna = warna or WARNA["kartu"]
        self._garis = garis or WARNA["garis"]
        self._radius = radius
        px, py = (padding, padding) if isinstance(padding, int) else padding
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self._kanvas = tk.Canvas(self, width=1, height=1, bg=latar, highlightthickness=0, bd=0)
        self._kanvas.grid(row=0, column=0, sticky="nsew")
        self.isi = tk.Frame(self, bg=self._warna)
        self.isi.grid(row=0, column=0, sticky="nsew", padx=px, pady=py)
        self._kanvas.bind("<Configure>", self._gambar)

    def _gambar(self, event) -> None:
        self._kanvas.delete("bentuk")
        persegi_bulat(self._kanvas, 1, 1, event.width - 2, event.height - 2, self._radius,
                      fill=self._warna, outline=self._garis, width=1, tags="bentuk")


class TombolBulat(tk.Canvas):
    """Tombol kapsul dengan efek hover. gaya: 'utama', 'lembut', 'garis', 'perhatian'."""

    GAYA = {   # (warna latar, warna saat hover, warna teks, warna garis)
        "utama": (WARNA["aksen"], WARNA["aksen_hover"], "#FFFFFF", None),
        "lembut": (WARNA["pil_aktif"], "#D2E7EE", WARNA["aksen"], None),
        "garis": ("#FFFFFF", WARNA["kartu_lembut"], WARNA["teks"], "#BFD3DB"),
        "perhatian": (WARNA["perhatian"], WARNA["perhatian_gelap"], "#FFFFFF", None),
    }

    def __init__(self, master, teks, perintah, gaya="utama", latar="#FFFFFF", tinggi=42,
                 lebar=None, ikon_nama=None, ukuran_font=10, pad_x=40) -> None:
        self._ukuran_font = ukuran_font
        ukur = tkfont.Font(font=font(ukuran_font, True))
        lebar_isi = ukur.measure(teks) + (24 if ikon_nama else 0) + pad_x
        super().__init__(master, width=lebar or lebar_isi, height=tinggi, bg=latar,
                         highlightthickness=0, bd=0, cursor="hand2")
        self._teks, self._perintah, self._gaya, self._ikon = teks, perintah, gaya, ikon_nama
        self._ukur = ukur
        self._hover = False
        self._nonaktif = False
        self.bind("<Configure>", lambda _e: self._gambar())
        self.bind("<Enter>", lambda _e: self._atur_hover(True))
        self.bind("<Leave>", lambda _e: self._atur_hover(False))
        self.bind("<ButtonRelease-1>", self._klik)

    def _atur_hover(self, nilai: bool) -> None:
        self._hover = nilai
        self._gambar()

    def atur_teks(self, teks: str) -> None:
        self._teks = teks
        self._gambar()

    def atur_gaya(self, gaya: str) -> None:
        self._gaya = gaya
        self._gambar()

    def nonaktifkan(self, nilai: bool = True) -> None:
        self._nonaktif = nilai
        self.configure(cursor="arrow" if nilai else "hand2")
        self._gambar()

    def _klik(self, event) -> None:
        if self._nonaktif:
            return
        if 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height():
            self._perintah()

    def _gambar(self) -> None:
        lebar, tinggi = self.winfo_width(), self.winfo_height()
        if lebar < 4:
            return
        self.delete("all")
        latar, hover, teks, garis = self.GAYA[self._gaya]
        warna = "#E3ECF0" if self._nonaktif else (hover if self._hover else latar)
        warna_teks = "#9DB0B9" if self._nonaktif else teks
        persegi_bulat(self, 1, 1, lebar - 1, tinggi - 1, tinggi / 2, fill=warna,
                      outline=("#D5E1E6" if self._nonaktif and garis else garis) or warna, tags="bentuk")
        panjang_teks = self._ukur.measure(self._teks)
        total = panjang_teks + (24 if self._ikon else 0)
        x = (lebar - total) / 2
        if self._ikon:
            ikon.gambar(self, self._ikon, x + 7, tinggi / 2, 14 if self._ukuran_font < 10 else 16,
                        warna_teks, tebal=2)
            x += 24
        self.create_text(x, tinggi / 2, text=self._teks, anchor="w", fill=warna_teks,
                         font=font(self._ukuran_font, True))


class IsianBulat(tk.Frame):
    """Kotak isian bersudut membulat (ikon opsional, placeholder, tombol tampilkan password)."""

    def __init__(self, master, variabel, placeholder="", sembunyi=False, ikon_nama=None,
                 lebar=30, latar="#FFFFFF", kapsul=False, isi=None, pad_y=10, readonly=False) -> None:
        super().__init__(master, bg=latar)
        self._isi_warna = isi or WARNA["kartu_lembut"]
        self._fokus = False
        self._ikon = ikon_nama
        self._kapsul = kapsul
        self._ph = None
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self._kanvas = tk.Canvas(self, width=1, height=1, bg=latar, highlightthickness=0, bd=0)
        self._kanvas.grid(row=0, column=0, sticky="nsew")
        dalam = tk.Frame(self, bg=self._isi_warna)
        dalam.grid(row=0, column=0, sticky="nsew", padx=(44 if ikon_nama else 16, 14), pady=pad_y)

        self.entry = tk.Entry(dalam, textvariable=variabel, bd=0, relief="flat", highlightthickness=0,
                              bg=self._isi_warna, fg=WARNA["teks_redup"] if readonly else WARNA["teks"],
                              insertbackground=WARNA["teks"], font=font(11), width=lebar,
                              show="•" if sembunyi else "", readonlybackground=self._isi_warna,
                              state="readonly" if readonly else "normal")
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<FocusIn>", lambda _e: self._atur_fokus(True))
        self.entry.bind("<FocusOut>", lambda _e: self._atur_fokus(False))

        if placeholder:
            self._ph = tk.Label(self.entry, text=placeholder, bg=self._isi_warna,
                                fg=WARNA["teks_samar"], font=font(11), cursor="xterm")
            self._ph.bind("<Button-1>", lambda _e: self.entry.focus_set())
            variabel.trace_add("write", lambda *_: self._perbarui_placeholder(variabel))
            self._perbarui_placeholder(variabel)
        self._variabel = variabel

        if sembunyi:
            self._sembunyi = True
            self._tombol_lihat = tk.Label(dalam, text="Tampilkan", bg=self._isi_warna, fg=WARNA["teal"],
                                          font=font(9, True), cursor="hand2")
            self._tombol_lihat.pack(side="right", padx=(8, 0))
            self._tombol_lihat.bind("<Button-1>", lambda _e: self._ganti_tampilan())

        self._kanvas.bind("<Configure>", self._gambar)

    def atur_placeholder(self, teks: str) -> None:
        if self._ph is not None:
            self._ph.configure(text=teks)

    def _perbarui_placeholder(self, variabel) -> None:
        if variabel.get():
            self._ph.place_forget()
        else:
            self._ph.place(x=2, rely=0.5, anchor="w")

    def _ganti_tampilan(self) -> None:
        self._sembunyi = not self._sembunyi
        self.entry.configure(show="•" if self._sembunyi else "")
        self._tombol_lihat.configure(text="Tampilkan" if self._sembunyi else "Sembunyikan")

    def _atur_fokus(self, nilai: bool) -> None:
        self._fokus = nilai
        self._gambar()

    def _gambar(self, _event=None) -> None:
        lebar, tinggi = self._kanvas.winfo_width(), self._kanvas.winfo_height()
        if lebar < 4:
            return
        self._kanvas.delete("all")
        persegi_bulat(self._kanvas, 1, 1, lebar - 2, tinggi - 2, tinggi / 2 if self._kapsul else 12,
                      fill=self._isi_warna, outline=WARNA["teal"] if self._fokus else WARNA["garis"],
                      width=2 if self._fokus else 1)
        if self._ikon:
            ikon.gambar(self._kanvas, self._ikon, 22, tinggi / 2, 16, WARNA["teks_redup"], tebal=1.6)


class PilihanBulat(tk.Frame):
    """Kotak pilihan (dropdown) bersudut membulat. `nilai` = daftar teks pilihan."""

    def __init__(self, master, variabel, nilai, lebar=24, latar="#FFFFFF", pad_y=9, saat_pilih=None) -> None:
        super().__init__(master, bg=latar)
        self._fokus = False
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self._kanvas = tk.Canvas(self, width=1, height=1, bg=latar, highlightthickness=0, bd=0)
        self._kanvas.grid(row=0, column=0, sticky="nsew")
        dalam = tk.Frame(self, bg=WARNA["kartu_lembut"])
        dalam.grid(row=0, column=0, sticky="nsew", padx=(14, 8), pady=pad_y)
        self.combo = ttk.Combobox(dalam, textvariable=variabel, values=list(nilai), state="readonly",
                                  style="Polos.TCombobox", width=lebar, font=font(11))
        self.combo.pack(fill="x", expand=True)
        self.combo.bind("<FocusIn>", lambda _e: self._atur_fokus(True))
        self.combo.bind("<FocusOut>", lambda _e: self._atur_fokus(False))
        self.combo.bind("<<ComboboxSelected>>", lambda _e: self._dipilih(saat_pilih))
        self._kanvas.bind("<Configure>", self._gambar)

    def _dipilih(self, saat_pilih) -> None:
        self.combo.selection_clear()
        if saat_pilih:
            saat_pilih()

    def atur_nilai(self, daftar) -> None:
        self.combo.configure(values=list(daftar))

    def _atur_fokus(self, nilai: bool) -> None:
        self._fokus = nilai
        self._gambar()

    def _gambar(self, _event=None) -> None:
        lebar, tinggi = self._kanvas.winfo_width(), self._kanvas.winfo_height()
        if lebar < 4:
            return
        self._kanvas.delete("all")
        persegi_bulat(self._kanvas, 1, 1, lebar - 2, tinggi - 2, 12, fill=WARNA["kartu_lembut"],
                      outline=WARNA["teal"] if self._fokus else WARNA["garis"],
                      width=2 if self._fokus else 1)


class PilStatus(tk.Canvas):
    """Lencana kecil berbentuk kapsul (mis. status 'Menipis')."""

    def __init__(self, master, teks, warna_teks, warna_latar, latar="#FFFFFF",
                 ukuran=9, tebal=True, pad_x=12, tinggi=24) -> None:
        ukur = tkfont.Font(font=font(ukuran, tebal))
        lebar = ukur.measure(teks) + 2 * pad_x
        super().__init__(master, width=lebar, height=tinggi, bg=latar, highlightthickness=0, bd=0)
        persegi_bulat(self, 0, 0, lebar - 1, tinggi - 1, tinggi / 2, fill=warna_latar, outline="")
        self.create_text(lebar / 2, tinggi / 2, text=teks, fill=warna_teks, font=font(ukuran, tebal))


class IkonKotak(tk.Canvas):
    """Kotak kecil bersudut membulat berisi satu ikon (dipakai di kartu statistik)."""

    def __init__(self, master, nama, warna_ikon, warna_latar, latar, ukuran=44) -> None:
        super().__init__(master, width=ukuran, height=ukuran, bg=latar, highlightthickness=0, bd=0)
        self._u = ukuran
        self.atur(nama, warna_ikon, warna_latar)

    def atur(self, nama, warna_ikon, warna_latar) -> None:
        self.delete("all")
        persegi_bulat(self, 0, 0, self._u - 1, self._u - 1, 13, fill=warna_latar, outline="")
        ikon.gambar(self, nama, self._u / 2, self._u / 2, self._u * 0.44, warna_ikon, tebal=2)
