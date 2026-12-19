"""Uji unit FASE 4B: Transaksi, BarangMasuk, BarangKeluar (memakai database palsu)."""

import unittest

from models.transaksi import BarangKeluar, BarangMasuk, Transaksi


class DbPalsu:
    """Database tiruan di memori: meniru perilaku commit/rollback tanpa MySQL."""

    def __init__(self, stok=10, status="aktif", gagal_saat=None):
        self.barang = {
            "id_barang": 1, "kode_barang": "BRS-01", "nama_barang": "Beras 5kg",
            "id_kategori": 1, "satuan": "karung", "harga_beli": 65000,
            "minimum_stok": 5, "stok": stok, "status": status,
        }
        self.catatan = []            # catatan transaksi yang sudah di-COMMIT
        self.__tunggu_catatan = []   # catatan yang belum di-commit
        self.__tunggu_stok = None
        self.gagal_saat = gagal_saat  # "INSERT" / "UPDATE" -> simulasi database error
        self.jumlah_commit = 0
        self.jumlah_rollback = 0

    def mulai_transaksi(self):
        pass

    def fetch_one(self, query, params=()):
        assert "FOR UPDATE" in query
        return dict(self.barang) if params[0] == self.barang["id_barang"] else None

    def execute(self, query, params=(), commit=True):
        if self.gagal_saat and query.startswith(self.gagal_saat):
            raise RuntimeError("database error (simulasi)")
        if query.startswith("INSERT"):
            self.__tunggu_catatan.append(params)
            return 100 + len(self.catatan) + len(self.__tunggu_catatan)
        if query.startswith("UPDATE"):
            self.__tunggu_stok = params[0]
            return 0
        raise AssertionError(f"query tidak dikenal: {query}")

    def commit(self):
        self.jumlah_commit += 1
        self.catatan.extend(self.__tunggu_catatan)
        if self.__tunggu_stok is not None:
            self.barang["stok"] = self.__tunggu_stok
        self.__tunggu_catatan, self.__tunggu_stok = [], None

    def rollback(self):
        self.jumlah_rollback += 1
        self.__tunggu_catatan, self.__tunggu_stok = [], None


def masuk(jumlah=5, **ubah) -> BarangMasuk:
    data = dict(id_transaksi=None, id_barang=1, id_supplier=1, id_user=1, jumlah=jumlah)
    data.update(ubah)
    return BarangMasuk(**data)


def keluar(jumlah=3, **ubah) -> BarangKeluar:
    data = dict(id_transaksi=None, id_barang=1, id_user=1, jumlah=jumlah, keterangan="Terjual")
    data.update(ubah)
    return BarangKeluar(**data)


class TestStruktur(unittest.TestCase):
    def test_abstraction_dan_inheritance(self):
        with self.assertRaises(TypeError):
            Transaksi(None, 1, 1, 5)
        self.assertIsInstance(masuk(), Transaksi)
        self.assertIsInstance(keluar(), Transaksi)

    def test_validasi_input(self):
        for jumlah in (0, -1, 2.5, "abc"):
            with self.assertRaises(ValueError):
                masuk(jumlah)
        with self.assertRaises(ValueError):
            masuk(id_supplier=None)
        with self.assertRaises(ValueError):
            masuk(id_barang=None)

    def test_keterangan_wajib_hanya_untuk_barang_keluar(self):
        self.assertEqual(masuk().keterangan, "")              # opsional
        with self.assertRaises(ValueError):
            keluar(keterangan="  ")                           # wajib

    def test_transaksi_tidak_bisa_diubah(self):
        with self.assertRaises(AttributeError):
            masuk().jumlah = 999


class TestPolimorfisme(unittest.TestCase):
    def test_satu_perintah_dua_perilaku(self):
        db = DbPalsu(stok=10)
        daftar = [masuk(5), keluar(3)]        # +5 lalu -3
        for transaksi in daftar:
            self.assertTrue(transaksi.proses_transaksi(db))   # perintah SAMA
        self.assertEqual(db.barang["stok"], 12)
        self.assertEqual(len(db.catatan), 2)
        self.assertTrue(all(t.id_transaksi is not None for t in daftar))


class TestBarangMasuk(unittest.TestCase):
    def test_stok_bertambah_dan_commit(self):
        db = DbPalsu(stok=10)
        masuk(5).proses_transaksi(db)
        self.assertEqual(db.barang["stok"], 15)
        self.assertEqual(db.jumlah_commit, 1)

    def test_barang_nonaktif_ditolak(self):
        db = DbPalsu(stok=10, status="nonaktif")
        with self.assertRaises(ValueError):
            masuk(5).proses_transaksi(db)
        self.assertEqual(db.barang["stok"], 10)
        self.assertEqual(db.catatan, [])


class TestBarangKeluar(unittest.TestCase):
    def test_stok_berkurang(self):
        db = DbPalsu(stok=10)
        keluar(4).proses_transaksi(db)
        self.assertEqual(db.barang["stok"], 6)

    def test_stok_tidak_mencukupi_ditolak(self):
        db = DbPalsu(stok=2)
        with self.assertRaises(ValueError) as ctx:
            keluar(5).proses_transaksi(db)
        self.assertIn("Stok tidak mencukupi", str(ctx.exception))
        self.assertEqual(db.barang["stok"], 2)
        self.assertEqual(db.catatan, [])
        self.assertEqual(db.jumlah_rollback, 1)

    def test_barang_tidak_ditemukan(self):
        db = DbPalsu()
        with self.assertRaises(ValueError):
            keluar(1, id_barang=999).proses_transaksi(db)


class TestRollback(unittest.TestCase):
    def test_database_error_saat_simpan_catatan(self):
        db = DbPalsu(stok=10, gagal_saat="INSERT")
        with self.assertRaises(RuntimeError):
            keluar(3).proses_transaksi(db)
        self.assertEqual(db.barang["stok"], 10)    # stok TIDAK berubah
        self.assertEqual(db.catatan, [])
        self.assertEqual(db.jumlah_rollback, 1)

    def test_database_error_saat_update_stok(self):
        db = DbPalsu(stok=10, gagal_saat="UPDATE")
        transaksi = masuk(5)
        with self.assertRaises(RuntimeError):
            transaksi.proses_transaksi(db)
        self.assertEqual(db.barang["stok"], 10)
        self.assertEqual(db.catatan, [])           # catatan ikut dibatalkan
        self.assertIsNone(transaksi.id_transaksi)  # belum punya ID


if __name__ == "__main__":
    unittest.main()