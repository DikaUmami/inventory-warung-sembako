"""Tema visual aplikasi: palet 'calm & airy' (teal-slate + biru-abu yang lembut)."""

from datetime import date
from tkinter import font as tkfont
from tkinter import ttk

WARNA = {
    # Latar dan permukaan
    "latar": "#DCEBF0",            # latar halaman: biru-abu sangat lembut
    "kartu": "#FFFFFF",            # permukaan kartu
    "kartu_lembut": "#F6FAFB",     # kartu kecil di dalam panel putih
    "garis": "#CFE2E8",            # garis tipis
    "garis_halus": "#E3EEF2",      # pemisah baris tabel
    "jalur": "#E8F1F4",            # jalur kosong pada grafik
    # Sidebar
    "sidebar": "#2B4C5E",
    "sidebar_hover": "#365B6F",
    "sidebar_teks": "#E8F1F5",
    "sidebar_redup": "#8FB0BF",
    "pil_aktif": "#E3F1F5",        # kapsul menu aktif
    # Teks
    "teks": "#1E3A46",
    "teks_redup": "#647D88",
    "teks_samar": "#97AAB3",
    # Aksen normal (teal-hijau lembut)
    "aksen": "#2B4C5E",
    "aksen_hover": "#223E4D",
    "hijau": "#2F6F65",
    "teal": "#3B6978",
    "mint": "#E6F4F1",
    # Aksen perhatian (terracotta, bukan merah menyala)
    "perhatian": "#C86D51",
    "perhatian_gelap": "#B45D43",
    "perhatian_latar": "#FDF0EC",
    "bahaya": "#B5483A",
    # Grafik
    "donut_aman": "#2B4C5E",
    "donut_menipis": "#B0C9D4",
    # Tabel (ttk.Treeview)
    "baris_selang": "#F6FAFB",
    "terpilih": "#E3F1F5",
}

_keluarga = "TkDefaultFont"
_HARI = ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu")
_BULAN = ("Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
          "Agustus", "September", "Oktober", "November", "Desember")


def font(ukuran: int = 10, tebal: bool = False) -> tuple:
    """Membuat tuple font sesuai keluarga font yang tersedia di komputer ini."""
    return (_keluarga, ukuran, "bold") if tebal else (_keluarga, ukuran)


def tanggal_indonesia(hari_ini: date) -> str:
    return f"{_HARI[hari_ini.weekday()]}, {hari_ini.day} {_BULAN[hari_ini.month - 1]} {hari_ini.year}"


def tanggal_singkat(hari_ini: date) -> str:
    """Contoh: 'Minggu, 20 Des 2026' (untuk chip di header)."""
    return f"{_HARI[hari_ini.weekday()]}, {hari_ini.day} {_BULAN[hari_ini.month - 1][:3]} {hari_ini.year}"


def terapkan(root) -> None:
    """Memilih font dan mengatur gaya widget ttk. Dipanggil sekali saat aplikasi mulai."""
    global _keluarga
    tersedia = set(tkfont.families(root))
    pilihan = ("Segoe UI", "SF Pro Text", "Helvetica Neue", "Inter", "Roboto", "Noto Sans",
               "DejaVu Sans", "Arial")
    _keluarga = next((nama for nama in pilihan if nama in tersedia),
                     tkfont.nametofont("TkDefaultFont").actual("family"))

    w = WARNA
    root.configure(bg=w["latar"])
    gaya = ttk.Style(root)
    gaya.theme_use("clam")          # tema dasar yang paling patuh pada pengaturan warna

    gaya.configure(".", background=w["latar"], foreground=w["teks"], font=font(10),
                   borderwidth=0, focuscolor=w["latar"])
    gaya.configure("TFrame", background=w["latar"])
    gaya.configure("Kartu.TFrame", background=w["kartu"])
    gaya.configure("TLabel", background=w["latar"], foreground=w["teks"])
    gaya.configure("Kartu.TLabel", background=w["kartu"])
    gaya.configure("KartuRedup.TLabel", background=w["kartu"], foreground=w["teks_redup"])
    gaya.configure("Judul.TLabel", font=font(22, True))
    gaya.configure("Redup.TLabel", foreground=w["teks_redup"])
    gaya.configure("Error.TLabel", background=w["kartu"], foreground=w["bahaya"])

    # Tombol ttk (untuk halaman formulir di tahap berikutnya)
    gaya.configure("TButton", padding=(14, 8), background=w["kartu"], foreground=w["teks"],
                   bordercolor=w["garis"], lightcolor=w["garis"], darkcolor=w["garis"],
                   borderwidth=1, relief="flat")
    gaya.map("TButton", background=[("active", w["kartu_lembut"]), ("disabled", w["latar"])],
             foreground=[("disabled", w["teks_redup"])])
    gaya.configure("Aksen.TButton", padding=(14, 9), background=w["aksen"], foreground="white",
                   borderwidth=0, font=font(10, True))
    gaya.map("Aksen.TButton", background=[("active", w["aksen_hover"]), ("disabled", "#9DB4C0")],
             foreground=[("disabled", "white")])
    gaya.configure("Bahaya.TButton", padding=(14, 9), background=w["perhatian"], foreground="white",
                   borderwidth=0, font=font(10, True))
    gaya.map("Bahaya.TButton", background=[("active", w["perhatian_gelap"]), ("disabled", "#E6B9AA")],
             foreground=[("disabled", "white")])

    # Isian
    for nama in ("TEntry", "TCombobox", "TSpinbox"):
        gaya.configure(nama, fieldbackground=w["kartu"], bordercolor=w["garis"], lightcolor=w["garis"],
                       darkcolor=w["garis"], borderwidth=1, padding=7)
        gaya.map(nama, bordercolor=[("focus", w["teal"])], lightcolor=[("focus", w["teal"])],
                 darkcolor=[("focus", w["teal"])])
    gaya.configure("TCombobox", arrowcolor=w["teks_redup"])
    # Kotak pilihan polos: dipasang di dalam IsianBulat/PilihanBulat (bingkainya digambar Canvas)
    gaya.configure("Polos.TCombobox", fieldbackground=w["kartu_lembut"], background=w["kartu_lembut"],
                   foreground=w["teks"], arrowcolor=w["teal"], bordercolor=w["kartu_lembut"],
                   lightcolor=w["kartu_lembut"], darkcolor=w["kartu_lembut"], borderwidth=0, padding=0,
                   arrowsize=15, selectbackground=w["kartu_lembut"], selectforeground=w["teks"])
    gaya.map("Polos.TCombobox",
             fieldbackground=[("readonly", w["kartu_lembut"])], background=[("active", w["kartu_lembut"])],
             selectbackground=[("readonly", w["kartu_lembut"])], selectforeground=[("readonly", w["teks"])],
             bordercolor=[("focus", w["kartu_lembut"])], lightcolor=[("focus", w["kartu_lembut"])],
             darkcolor=[("focus", w["kartu_lembut"])])
    # Daftar pilihan yang terbuka (dropdown)
    root.option_add("*TCombobox*Listbox.background", w["kartu"])
    root.option_add("*TCombobox*Listbox.foreground", w["teks"])
    root.option_add("*TCombobox*Listbox.selectBackground", w["terpilih"])
    root.option_add("*TCombobox*Listbox.selectForeground", w["teks"])
    root.option_add("*TCombobox*Listbox.font", "{%s} 10" % _keluarga)
    gaya.configure("Kartu.TCheckbutton", background=w["kartu"], foreground=w["teks_redup"])
    gaya.map("Kartu.TCheckbutton", background=[("active", w["kartu"])])

    # Tabel (dipakai halaman data master)
    gaya.configure("Treeview", background=w["kartu"], fieldbackground=w["kartu"], foreground=w["teks"],
                   rowheight=34, borderwidth=1, bordercolor=w["garis"], lightcolor=w["garis"],
                   darkcolor=w["garis"])
    gaya.map("Treeview", background=[("selected", w["terpilih"])],
             foreground=[("selected", w["teks"])])
    gaya.configure("Treeview.Heading", background=w["kartu_lembut"], foreground=w["teks_redup"],
                   font=font(9, True), padding=(8, 10), relief="flat")
    gaya.map("Treeview.Heading", background=[("active", w["garis_halus"])])

    # Scrollbar ramping tanpa tombol panah
    gaya.layout("Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {
        "sticky": "ns", "children": [("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
    gaya.configure("Vertical.TScrollbar", background="#BFD3DB", troughcolor=w["kartu_lembut"],
                   bordercolor=w["kartu_lembut"], lightcolor="#BFD3DB", darkcolor="#BFD3DB",
                   width=10, relief="flat")
    gaya.map("Vertical.TScrollbar", background=[("active", "#9DB8C3")])
