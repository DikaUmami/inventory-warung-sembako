"""Halaman Dashboard: panel ringkasan, tabel stok menipis, donat kondisi stok, dan batang stok terbanyak."""

import tkinter as tk

from views.grafik import DiagramBatang, DiagramDonat
from views.komponen import BaseView, KartuStat, TabelRingan
from views.tema import WARNA, font
from views.widget import KartuBulat, PilStatus

PUTIH = WARNA["kartu"]
JARAK = 14                      # jarak standar antar kartu
MAKS_BARIS_TABEL = 5


class DashboardView(BaseView):
    JUDUL = "Dashboard"
    MENDUKUNG_PENCARIAN = True

    def __init__(self, master, layanan) -> None:
        super().__init__(master, layanan)
        self._baris_menipis: list = []
        self._kata_kunci = ""
        self._bangun_panel_ringkasan()
        self._bangun_baris_bawah()

    # ---------- Header (dipanggil MainWindow) ----------
    def judul_header(self, user) -> str:
        return f"Selamat datang, {user.nama_lengkap.split()[0]}!"

    def subjudul_header(self, user) -> str:
        return "Berikut ringkasan stok dan transaksi warung Anda."

    # ---------- Pembangunan tampilan ----------
    def _bangun_panel_ringkasan(self) -> None:
        panel = KartuBulat(self, padding=(20, 14))
        panel.pack(fill="x")
        tk.Label(panel.isi, text="Ringkasan", bg=PUTIH, fg=WARNA["teks"], font=font(12, True)
                 ).pack(anchor="w", pady=(0, 10))
        baris = tk.Frame(panel.isi, bg=PUTIH)
        baris.pack(fill="x")
        for kolom in range(5):
            baris.columnconfigure(kolom, weight=1, uniform="stat")
        spesifikasi = (("kartu_jenis", "barang", "Jenis Barang"),
                       ("kartu_stok", "kategori", "Total Stok"),
                       ("kartu_menipis", "peringatan", "Stok Menipis"),
                       ("kartu_masuk", "masuk", "Masuk · 30 hari"),
                       ("kartu_keluar", "keluar", "Keluar · 30 hari"))
        for i, (nama, ikon_nama, label) in enumerate(spesifikasi):
            kartu = KartuStat(baris, ikon_nama, label, latar=PUTIH)
            kartu.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            setattr(self, nama, kartu)

    def _bangun_baris_bawah(self) -> None:
        bawah = tk.Frame(self, bg=WARNA["latar"])
        bawah.pack(fill="both", expand=True, pady=(JARAK, 0))
        bawah.columnconfigure(0, weight=3, uniform="bawah")
        bawah.columnconfigure(1, weight=2, uniform="bawah")
        bawah.rowconfigure(0, weight=1)

        # Kiri: tabel stok menipis
        kartu_tabel = KartuBulat(bawah, padding=(22, 16))
        kartu_tabel.grid(row=0, column=0, sticky="nsew", padx=(0, JARAK))
        isi = kartu_tabel.isi
        tk.Label(isi, text="Barang dengan stok menipis", bg=PUTIH, fg=WARNA["teks"],
                 font=font(12, True)).pack(anchor="w")
        self.label_sub_tabel = tk.Label(isi, text="", bg=PUTIH, fg=WARNA["teks_redup"], font=font(9))
        self.label_sub_tabel.pack(anchor="w", pady=(2, 12))
        self.tabel = TabelRingan(
            isi, teks_kosong="Semua stok dalam kondisi aman.", sel_khusus={"status_stok": self._buat_pil_status},
            warna_sel=lambda data, kunci: WARNA["perhatian"] if kunci == "stok" else None,
            kolom=[("kode_barang", "Kode", 2, "w"), ("nama_barang", "Nama Barang", 5, "w"),
                   ("stok", "Stok", 1, "e"), ("minimum_stok", "Min", 1, "e"),
                   ("status_stok", "Status", 2, "center")])
        self.tabel.pack(fill="x")
        self.label_kaki_tabel = tk.Label(isi, text="", bg=PUTIH, fg=WARNA["teks_samar"], font=font(9))
        self.label_kaki_tabel.pack(anchor="w", pady=(10, 0))

        # Kanan: donat kondisi stok + batang stok terbanyak
        kanan = tk.Frame(bawah, bg=WARNA["latar"])
        kanan.grid(row=0, column=1, sticky="nsew")
        kanan.columnconfigure(0, weight=1)
        kanan.rowconfigure(1, weight=1)

        kartu_donat = KartuBulat(kanan, padding=(22, 12))
        kartu_donat.grid(row=0, column=0, sticky="nsew", pady=(0, JARAK))
        tk.Label(kartu_donat.isi, text="Kondisi stok", bg=PUTIH, fg=WARNA["teks"], font=font(12, True)
                 ).pack(anchor="w", pady=(0, 6))
        baris_donat = tk.Frame(kartu_donat.isi, bg=PUTIH)
        baris_donat.pack(fill="x")
        self.donat = DiagramDonat(baris_donat, ukuran=92, tebal=13, latar=PUTIH)
        self.donat.pack(side="left")
        legenda = tk.Frame(baris_donat, bg=PUTIH)
        legenda.pack(side="left", padx=(22, 0))
        self.legenda_aman = self._buat_legenda(legenda, WARNA["donut_aman"], "Aman")
        self.legenda_menipis = self._buat_legenda(legenda, WARNA["donut_menipis"], "Menipis")

        kartu_batang = KartuBulat(kanan, padding=(22, 12))
        kartu_batang.grid(row=1, column=0, sticky="nsew")
        tk.Label(kartu_batang.isi, text="Stok terbanyak", bg=PUTIH, fg=WARNA["teks"], font=font(12, True)
                 ).pack(anchor="w", pady=(0, 4))
        self.batang = DiagramBatang(kartu_batang.isi, latar=PUTIH)
        self.batang.pack(fill="x")

    @staticmethod
    def _buat_legenda(induk, warna: str, nama: str):
        """Satu baris legenda: titik warna + nama + jumlah. Mengembalikan label jumlahnya."""
        baris = tk.Frame(induk, bg=PUTIH)
        baris.pack(anchor="w", pady=4)
        titik = tk.Canvas(baris, width=12, height=12, bg=PUTIH, highlightthickness=0, bd=0)
        titik.create_oval(1, 1, 11, 11, fill=warna, outline="")
        titik.pack(side="left", padx=(0, 8))
        tk.Label(baris, text=nama, bg=PUTIH, fg=WARNA["teks_redup"], font=font(10)).pack(side="left")
        jumlah = tk.Label(baris, text="0", bg=PUTIH, fg=WARNA["teks"], font=font(10, True))
        jumlah.pack(side="left", padx=(8, 0))
        return jumlah

    @staticmethod
    def _buat_pil_status(induk, data):
        """Lencana status: 'Menipis' (terracotta lembut) atau 'Habis' (terracotta penuh)."""
        if data["stok"] == 0:
            return PilStatus(induk, "Habis", "#FFFFFF", WARNA["perhatian"], latar=PUTIH)
        return PilStatus(induk, "Menipis", WARNA["perhatian"], WARNA["perhatian_latar"], latar=PUTIH)

    # ---------- Data ----------
    def muat_ulang(self) -> None:
        ok, ringkasan = self.jalankan(self.layanan.laporan.ringkasan_dashboard)
        if ok:
            menipis = ringkasan["stok_menipis"]
            self.kartu_jenis.atur(ringkasan["total_jenis_barang"], "barang aktif")
            self.kartu_stok.atur(ringkasan["total_stok"], "unit tersedia")
            self.kartu_menipis.atur(menipis, "perlu restock" if menipis else "semua aman",
                                    perhatian=menipis > 0)
            self.kartu_masuk.atur(ringkasan["masuk"]["transaksi"], f"{ringkasan['masuk']['unit']} unit")
            self.kartu_keluar.atur(ringkasan["keluar"]["transaksi"], f"{ringkasan['keluar']['unit']} unit")

        ok, semua = self.jalankan(self.layanan.laporan.laporan_stok)
        if ok:
            self._baris_menipis = sorted((r for r in semua if r["status_stok"] == "Menipis"),
                                         key=lambda r: (r["stok"], r["nama_barang"]))
            jumlah_menipis = len(self._baris_menipis)
            jumlah_aman = len(semua) - jumlah_menipis
            persen = round(jumlah_aman / len(semua) * 100) if semua else 0
            self.donat.atur([("Aman", jumlah_aman, WARNA["donut_aman"]),
                             ("Menipis", jumlah_menipis, WARNA["donut_menipis"])], f"{persen}%")
            self.legenda_aman.configure(text=str(jumlah_aman))
            self.legenda_menipis.configure(text=str(jumlah_menipis))
            terbanyak = sorted(semua, key=lambda r: r["stok"], reverse=True)[:5]
            self.batang.atur([(r["nama_barang"], r["stok"]) for r in terbanyak])
            self._tampilkan_tabel()

    def cari(self, kata_kunci: str) -> None:
        """Dipanggil dari kotak pencarian header: menyaring tabel stok menipis."""
        self._kata_kunci = kata_kunci.strip().lower()
        self._tampilkan_tabel()

    def _tampilkan_tabel(self) -> None:
        kata = self._kata_kunci
        hasil = [r for r in self._baris_menipis
                 if not kata or kata in f"{r['kode_barang']} {r['nama_barang']} {r['nama_kategori']}".lower()]
        total = len(self._baris_menipis)
        self.label_sub_tabel.configure(
            text=f"{total} barang perlu segera di-restock" if total else "Tidak ada barang yang perlu di-restock")
        pesan = (f"Tidak ada barang menipis yang cocok dengan “{self._kata_kunci}”."
                 if kata and total else None)
        self.tabel.isi(hasil, maks=MAKS_BARIS_TABEL, pesan_kosong=pesan)
        self.label_kaki_tabel.configure(
            text=(f"Menampilkan {MAKS_BARIS_TABEL} dari {len(hasil)} barang · selengkapnya di menu Laporan"
                  if len(hasil) > MAKS_BARIS_TABEL else ""))
