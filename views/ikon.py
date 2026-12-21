"""Ikon garis sederhana yang digambar langsung di Canvas (tanpa file gambar)."""


class _Kuas:
    """Alat gambar kecil: koordinat ditulis 0..1, lalu diskalakan ke ukuran ikon."""

    def __init__(self, kanvas, cx, cy, ukuran, warna, tebal, tag) -> None:
        self.k, self.s, self.warna, self.tebal, self.tag = kanvas, ukuran, warna, tebal, tag
        self.x0, self.y0 = cx - ukuran / 2, cy - ukuran / 2

    def _p(self, x, y):
        return self.x0 + x * self.s, self.y0 + y * self.s

    def garis(self, *titik):
        koordinat = [v for t in titik for v in self._p(*t)]
        self.k.create_line(*koordinat, fill=self.warna, width=self.tebal, capstyle="round",
                           joinstyle="round", tags=self.tag)

    def poligon(self, *titik):
        koordinat = [v for t in titik for v in self._p(*t)]
        self.k.create_polygon(*koordinat, outline=self.warna, fill="", width=self.tebal,
                              joinstyle="round", tags=self.tag)

    def kotak(self, x1, y1, x2, y2):
        self.k.create_rectangle(*self._p(x1, y1), *self._p(x2, y2), outline=self.warna,
                                width=self.tebal, tags=self.tag)

    def lingkaran(self, x, y, r, isi=False):
        self.k.create_oval(*self._p(x - r, y - r), *self._p(x + r, y + r), outline=self.warna,
                           fill=self.warna if isi else "", width=self.tebal, tags=self.tag)

    def busur(self, x1, y1, x2, y2, mulai, luas):
        self.k.create_arc(*self._p(x1, y1), *self._p(x2, y2), start=mulai, extent=luas,
                          style="arc", outline=self.warna, width=self.tebal, tags=self.tag)


def _dashboard(k):
    for x, y in ((0.08, 0.08), (0.56, 0.08), (0.08, 0.56), (0.56, 0.56)):
        k.kotak(x, y, x + 0.36, y + 0.36)


def _barang(k):
    k.poligon((0.5, 0.06), (0.92, 0.28), (0.92, 0.72), (0.5, 0.94), (0.08, 0.72), (0.08, 0.28))
    k.garis((0.08, 0.28), (0.5, 0.5), (0.92, 0.28))
    k.garis((0.5, 0.5), (0.5, 0.94))


def _kategori(k):
    k.poligon((0.5, 0.08), (0.92, 0.3), (0.5, 0.52), (0.08, 0.3))
    k.garis((0.08, 0.5), (0.5, 0.72), (0.92, 0.5))
    k.garis((0.08, 0.7), (0.5, 0.92), (0.92, 0.7))


def _supplier(k):
    k.kotak(0.04, 0.28, 0.58, 0.7)
    k.poligon((0.58, 0.4), (0.8, 0.4), (0.96, 0.56), (0.96, 0.7), (0.58, 0.7))
    k.lingkaran(0.24, 0.76, 0.09)
    k.lingkaran(0.78, 0.76, 0.09)


def _pengguna(k):
    k.lingkaran(0.5, 0.3, 0.19)
    k.busur(0.14, 0.58, 0.86, 1.3, 0, 180)


def _masuk(k):
    k.garis((0.1, 0.62), (0.1, 0.9), (0.9, 0.9), (0.9, 0.62))
    k.garis((0.5, 0.08), (0.5, 0.68))
    k.garis((0.28, 0.48), (0.5, 0.7), (0.72, 0.48))


def _keluar(k):
    k.garis((0.1, 0.62), (0.1, 0.9), (0.9, 0.9), (0.9, 0.62))
    k.garis((0.5, 0.7), (0.5, 0.1))
    k.garis((0.28, 0.32), (0.5, 0.1), (0.72, 0.32))


def _laporan(k):
    k.kotak(0.1, 0.5, 0.28, 0.9)
    k.kotak(0.41, 0.28, 0.59, 0.9)
    k.kotak(0.72, 0.1, 0.9, 0.9)


def _password(k):
    k.kotak(0.18, 0.46, 0.82, 0.92)
    k.busur(0.3, 0.08, 0.7, 0.8, 0, 180)
    k.garis((0.5, 0.62), (0.5, 0.76))


def _keluar_app(k):
    k.garis((0.42, 0.12), (0.14, 0.12), (0.14, 0.88), (0.42, 0.88))
    k.garis((0.36, 0.5), (0.9, 0.5))
    k.garis((0.7, 0.3), (0.9, 0.5), (0.7, 0.7))


def _peringatan(k):
    k.poligon((0.5, 0.1), (0.94, 0.88), (0.06, 0.88))
    k.garis((0.5, 0.4), (0.5, 0.62))
    k.lingkaran(0.5, 0.76, 0.015, isi=True)


def _cari(k):
    k.lingkaran(0.42, 0.42, 0.3)
    k.garis((0.64, 0.64), (0.92, 0.92))


def _tambah(k):
    k.garis((0.5, 0.12), (0.5, 0.88))
    k.garis((0.12, 0.5), (0.88, 0.5))


def _ubah(k):
    k.poligon((0.14, 0.86), (0.2, 0.62), (0.66, 0.16), (0.84, 0.34), (0.38, 0.8))
    k.garis((0.56, 0.26), (0.74, 0.44))


def _hapus(k):
    k.garis((0.12, 0.24), (0.88, 0.24))
    k.garis((0.38, 0.24), (0.38, 0.12), (0.62, 0.12), (0.62, 0.24))
    k.poligon((0.2, 0.24), (0.28, 0.9), (0.72, 0.9), (0.8, 0.24))
    k.garis((0.42, 0.42), (0.42, 0.74))
    k.garis((0.58, 0.42), (0.58, 0.74))


def _status(k):
    k.busur(0.16, 0.2, 0.84, 0.88, 125, 290)
    k.garis((0.5, 0.06), (0.5, 0.5))


def _unduh(k):
    k.garis((0.5, 0.1), (0.5, 0.66))
    k.garis((0.28, 0.46), (0.5, 0.68), (0.72, 0.46))
    k.garis((0.14, 0.9), (0.86, 0.9))


def _centang(k):
    k.garis((0.14, 0.54), (0.4, 0.8), (0.88, 0.22))


_IKON = {
    "dashboard": _dashboard, "barang": _barang, "kategori": _kategori, "supplier": _supplier,
    "pengguna": _pengguna, "masuk": _masuk, "keluar": _keluar, "laporan": _laporan,
    "password": _password, "keluar_app": _keluar_app, "peringatan": _peringatan, "cari": _cari,
    "tambah": _tambah, "ubah": _ubah, "hapus": _hapus, "status": _status, "unduh": _unduh,
    "centang": _centang,
}


def gambar(kanvas, nama: str, cx: float, cy: float, ukuran: float, warna: str,
           tebal: float = 2, tag: str = "ikon") -> None:
    """Menggambar ikon bernama `nama` dengan titik pusat (cx, cy) di sebuah Canvas."""
    _IKON[nama](_Kuas(kanvas, cx, cy, ukuran, warna, tebal, tag))
