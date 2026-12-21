"""Komponen GUI yang dipakai ulang di banyak halaman."""

import re
import tkinter as tk
from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal
from tkinter import messagebox, ttk

from views.tema import WARNA, font
from views.widget import IkonKotak, KartuBulat


# ---------- Format tampilan ----------
def format_angka(nilai) -> str:
    """12500 -> '12.500' ; 2.5 -> '2,5' (gaya penulisan Indonesia)."""
    if isinstance(nilai, Decimal):
        nilai = float(nilai)
    if isinstance(nilai, float):
        nilai = int(nilai) if nilai.is_integer() else round(nilai, 2)
    if isinstance(nilai, int):
        return f"{nilai:,}".replace(",", ".")
    return str(nilai).replace(".", ",")


def format_sel(nilai) -> str:
    if nilai is None:
        return ""
    if isinstance(nilai, datetime):
        return nilai.strftime("%d-%m-%Y %H:%M")
    if isinstance(nilai, (int, float, Decimal)) and not isinstance(nilai, bool):
        return format_angka(nilai)
    return str(nilai)


def normalisasi_angka(teks) -> str:
    """Mengubah ketikan gaya Indonesia menjadi angka biasa: '68.000' -> '68000', '2,5' -> '2.5'.

    Penting: tanpa ini, '68.000' akan terbaca sebagai 68 (titik dianggap desimal).
    """
    t = str(teks or "").strip().replace(" ", "")
    if t.lower().startswith("rp"):
        t = t[2:]
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        t = t.replace(".", "")
    return t


def buat_kolom(spesifikasi: list, lebar: dict = None, rata_kanan=("jumlah", "stok", "minimum_stok", "harga_beli")) -> list:
    """Mengubah daftar (kunci, judul) menjadi spesifikasi kolom tabel (kunci, judul, lebar, rata)."""
    lebar = lebar or {}
    return [(kunci, judul, lebar.get(kunci, 100), "e" if kunci in rata_kanan else "w")
            for kunci, judul in spesifikasi]


def tampilkan_error(parent, err: Exception) -> None:
    """Menampilkan error dari service dalam kotak pesan yang sesuai jenisnya."""
    if isinstance(err, PermissionError):
        messagebox.showwarning("Akses ditolak", str(err), parent=parent)
    elif isinstance(err, ValueError):
        messagebox.showwarning("Periksa kembali", str(err), parent=parent)
    else:
        messagebox.showerror("Terjadi kesalahan", str(err), parent=parent)


# ---------- Kelas dasar halaman ----------
class BaseView(ttk.Frame, ABC):
    """Induk semua halaman. Setiap halaman WAJIB punya JUDUL dan muat_ulang()."""

    JUDUL = ""
    MENDUKUNG_PENCARIAN = False     # True -> kotak pencarian di header ditampilkan
    PLACEHOLDER_CARI = "Cari..."    # teks petunjuk di kotak pencarian header

    def __init__(self, master, layanan) -> None:
        super().__init__(master)
        self.layanan = layanan

    @abstractmethod
    def muat_ulang(self) -> None:
        """Dipanggil setiap kali halaman ditampilkan. Isi ulang data dari service."""

    def judul_header(self, user) -> str:
        """Teks besar di header. Halaman boleh menggantinya (mis. sapaan di dashboard)."""
        return self.JUDUL

    def subjudul_header(self, user) -> str:
        return ""

    def cari(self, kata_kunci: str) -> None:
        """Dipanggil saat pengguna mengetik di kotak pencarian header."""

    def jalankan(self, fungsi, *args, **kwargs):
        """Menjalankan fungsi service. Jika gagal: tampilkan pesan, kembalikan (False, None)."""
        try:
            return True, fungsi(*args, **kwargs)
        except (ValueError, PermissionError, RuntimeError) as err:
            tampilkan_error(self.winfo_toplevel(), err)
            return False, None


class ViewSegeraHadir(BaseView):
    """Halaman sementara untuk menu yang belum dibuat."""

    def __init__(self, master, layanan, judul: str) -> None:
        super().__init__(master, layanan)
        self.JUDUL = judul
        kartu = KartuBulat(self, padding=(36, 32))
        kartu.pack(fill="x")
        tk.Label(kartu.isi, text=judul, bg=WARNA["kartu"], fg=WARNA["teks"],
                 font=font(15, True)).pack(anchor="w")
        tk.Label(kartu.isi, text="Halaman ini sedang disiapkan dan akan hadir pada tahap berikutnya.",
                 bg=WARNA["kartu"], fg=WARNA["teks_redup"], font=font(10)).pack(anchor="w", pady=(6, 0))

    def subjudul_header(self, user) -> str:
        return "Halaman sedang disiapkan."

    def muat_ulang(self) -> None:
        pass


# ---------- Widget ----------
class KartuStat(KartuBulat):
    """Kartu kecil di panel ringkasan: kotak ikon di kiri, angka besar + label di kanan."""

    def __init__(self, master, ikon_nama: str, label: str, latar: str = "#FFFFFF") -> None:
        super().__init__(master, latar=latar, warna=WARNA["kartu_lembut"], radius=14, padding=(12, 12))
        isi = self.isi
        self._ikon_nama = ikon_nama
        self._ikon = IkonKotak(isi, ikon_nama, WARNA["hijau"], WARNA["mint"], WARNA["kartu_lembut"], 44)
        self._ikon.pack(side="left", padx=(0, 10))
        teks = tk.Frame(isi, bg=WARNA["kartu_lembut"])
        teks.pack(side="left", fill="x", expand=True)
        self._angka = tk.Label(teks, text="-", bg=WARNA["kartu_lembut"], fg=WARNA["teks"],
                               font=font(20, True), anchor="w")
        self._angka.pack(fill="x")
        tk.Label(teks, text=label, bg=WARNA["kartu_lembut"], fg=WARNA["teks_redup"],
                 font=font(9), anchor="w").pack(fill="x")
        self._ket = tk.Label(teks, text="", bg=WARNA["kartu_lembut"], fg=WARNA["teks_samar"],
                             font=font(8), anchor="w")
        self._ket.pack(fill="x")

    def atur(self, angka, keterangan: str = "", perhatian: bool = False) -> None:
        """perhatian=True -> ikon dan angka berwarna terracotta (mis. stok menipis)."""
        warna_ikon = WARNA["perhatian"] if perhatian else WARNA["hijau"]
        warna_latar = WARNA["perhatian_latar"] if perhatian else WARNA["mint"]
        self._ikon.atur(self._ikon_nama, warna_ikon, warna_latar)
        self._angka.configure(text=format_angka(angka), fg=WARNA["perhatian"] if perhatian else WARNA["teks"])
        self._ket.configure(text=keterangan)


class TabelRingan(tk.Frame):
    """Tabel ringkas dari Label (untuk beberapa baris). Setiap sel bisa diberi warna/widget sendiri.

    kolom: daftar (kunci, judul, bobot, rata).  sel_khusus: {kunci: fungsi(parent, data) -> widget}.
    warna_sel: fungsi opsional (data, kunci) -> warna teks atau None.
    """

    def __init__(self, master, kolom: list, sel_khusus=None, warna_sel=None,
                 latar: str = "#FFFFFF", teks_kosong: str = "Tidak ada data.") -> None:
        super().__init__(master, bg=latar)
        self._kolom = kolom
        self._sel_khusus = sel_khusus or {}
        self._warna_sel = warna_sel
        self._latar = latar
        self._teks_kosong = teks_kosong
        for i, (_k, _j, bobot, _r) in enumerate(kolom):
            self.columnconfigure(i, weight=bobot)

    def isi(self, baris: list, maks: int = 5, pesan_kosong: str = None) -> None:
        for widget in self.winfo_children():
            widget.destroy()
        for i, (_k, judul, _b, rata) in enumerate(self._kolom):
            tk.Label(self, text=judul.upper(), bg=self._latar, fg=WARNA["teks_samar"], font=font(8, True),
                     anchor="w" if rata == "w" else rata).grid(row=0, column=i, sticky="ew", padx=5, pady=(0, 8))
        tk.Frame(self, bg=WARNA["garis_halus"], height=1).grid(row=1, column=0, columnspan=len(self._kolom),
                                                               sticky="ew")
        if not baris:
            tk.Label(self, text=pesan_kosong or self._teks_kosong, bg=self._latar, fg=WARNA["teks_redup"],
                     font=font(10)).grid(row=2, column=0, columnspan=len(self._kolom), pady=28)
            return
        for n, data in enumerate(baris[:maks]):
            baris_grid = 2 + n * 2
            for i, (kunci, _j, _b, rata) in enumerate(self._kolom):
                if kunci in self._sel_khusus:
                    widget = self._sel_khusus[kunci](self, data)
                    widget.grid(row=baris_grid, column=i, padx=5, pady=7,
                                sticky={"w": "w", "e": "e"}.get(rata, ""))
                else:
                    warna = (self._warna_sel(data, kunci) if self._warna_sel else None) or WARNA["teks"]
                    tebal = warna != WARNA["teks"]
                    tk.Label(self, text=format_sel(data.get(kunci)), bg=self._latar, fg=warna,
                             font=font(10, tebal), anchor="w" if rata == "w" else rata
                             ).grid(row=baris_grid, column=i, sticky="ew", padx=5, pady=7)
            if n < min(len(baris), maks) - 1:
                tk.Frame(self, bg=WARNA["garis_halus"], height=1).grid(
                    row=baris_grid + 1, column=0, columnspan=len(self._kolom), sticky="ew")


class TabelData(ttk.Frame):
    """Tabel (Treeview) untuk halaman data master: scrollbar, baris selang-seling, pesan kosong.

    kolom: daftar (kunci, judul, lebar, rata) dengan rata: 'w' (kiri), 'e' (kanan), 'center'.
    warna_baris: fungsi opsional (baris -> nama tag atau None).
    """

    def __init__(self, master, kolom: list, tinggi: int = 10, warna_baris=None,
                 teks_kosong: str = "Tidak ada data.", saat_pilih=None, saat_klik_ganda=None) -> None:
        super().__init__(master, style="Kartu.TFrame")
        self._kolom = kolom
        self._baris: list = []
        self._warna_baris = warna_baris

        self.tree = ttk.Treeview(self, columns=[k[0] for k in kolom], show="headings",
                                 height=tinggi, selectmode="browse")
        for kunci, judul, lebar, rata in kolom:
            self.tree.heading(kunci, text=judul, anchor="w" if rata == "w" else rata)
            self.tree.column(kunci, width=lebar, minwidth=40, anchor=rata, stretch=True)
        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.tree.tag_configure("ganjil", background=WARNA["baris_selang"])
        self.tree.tag_configure("bahaya", foreground=WARNA["bahaya"])
        self.tree.tag_configure("peringatan", foreground=WARNA["perhatian"])
        self.tree.tag_configure("redup", foreground=WARNA["teks_samar"])
        self._kosong = ttk.Label(self.tree, text=teks_kosong, style="KartuRedup.TLabel")
        if saat_pilih:
            self.tree.bind("<<TreeviewSelect>>", lambda _e: saat_pilih())
        if saat_klik_ganda:
            self.tree.bind("<Double-1>", lambda _e: saat_klik_ganda())

    def isi(self, baris: list) -> None:
        self.tree.delete(*self.tree.get_children())
        self._baris = list(baris)
        for i, data in enumerate(self._baris):
            tag = ("ganjil",) if i % 2 else ()
            if self._warna_baris and (khusus := self._warna_baris(data)):
                tag = tag + (khusus,)
            self.tree.insert("", "end", iid=str(i), tags=tag,
                             values=[format_sel(data.get(k[0])) for k in self._kolom])
        if self._baris:
            self._kosong.place_forget()
        else:
            self._kosong.place(relx=0.5, rely=0.45, anchor="center")

    def terpilih(self):
        """Mengembalikan data (dict) baris yang dipilih, atau None."""
        pilihan = self.tree.selection()
        return self._baris[int(pilihan[0])] if pilihan else None
