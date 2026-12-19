"""Uji unit FASE 4A: utils, User/Admin/Petugas, Barang, Kategori, Supplier."""

import unittest

from models.barang import Barang
from models.kategori import Kategori
from models.supplier import Supplier
from models.user import Admin, Petugas, User, buat_user
from utils.security import hash_password, verifikasi_password


def buat_barang(**ubah) -> Barang:
    data = dict(id_barang=1, kode_barang="brs-01", nama_barang="Beras 5kg",
                id_kategori=1, satuan="karung", harga_beli=65000, minimum_stok=5)
    data.update(ubah)
    return Barang(**data)


def data_user(**ubah) -> dict:
    data = dict(id_user=1, username="Budi_01", nama_lengkap="Budi",
                password_hash=hash_password("rahasia123"))
    data.update(ubah)
    return data


class TestSecurity(unittest.TestCase):
    def test_hash_bukan_plaintext_dan_unik(self):
        h1, h2 = hash_password("rahasia123"), hash_password("rahasia123")
        self.assertNotIn("rahasia123", h1)
        self.assertNotEqual(h1, h2)  # salt berbeda

    def test_verifikasi(self):
        h = hash_password("rahasia123")
        self.assertTrue(verifikasi_password("rahasia123", h))
        self.assertFalse(verifikasi_password("salah", h))
        self.assertFalse(verifikasi_password("x", "format-rusak"))


class TestUser(unittest.TestCase):
    def test_user_abstract_tidak_bisa_dibuat(self):
        with self.assertRaises(TypeError):
            User(**data_user())

    def test_inheritance_dan_role(self):
        self.assertIsInstance(Admin(**data_user()), User)
        self.assertEqual(Petugas(**data_user()).get_role(), "petugas")

    def test_polimorfisme_hak_akses(self):
        for user in (Admin(**data_user()), Petugas(**data_user())):
            self.assertIn("dashboard", user.get_hak_akses())
        self.assertTrue(Admin(**data_user()).punya_akses("pengguna.kelola"))
        self.assertFalse(Petugas(**data_user()).punya_akses("pengguna.kelola"))
        self.assertFalse(Petugas(**data_user()).punya_akses("barang.kelola"))
        self.assertTrue(Petugas(**data_user()).punya_akses("barang_keluar"))

    def test_username_divalidasi_dan_huruf_kecil(self):
        self.assertEqual(Admin(**data_user()).username, "budi_01")
        with self.assertRaises(ValueError):
            Admin(**data_user(username="a b"))

    def test_password(self):
        user = Admin(**data_user())
        self.assertTrue(user.verifikasi_password("rahasia123"))
        with self.assertRaises(ValueError):
            user.ubah_password("123")
        user.ubah_password("baru12345")
        self.assertTrue(user.verifikasi_password("baru12345"))
        self.assertFalse(user.verifikasi_password("rahasia123"))

    def test_atribut_private(self):
        user = Admin(**data_user())
        with self.assertRaises(AttributeError):
            user.password_hash = "hack"  # tidak ada setter

    def test_factory(self):
        self.assertIsInstance(buat_user("admin", **data_user()), Admin)
        self.assertIsInstance(buat_user("petugas", **data_user()), Petugas)
        with self.assertRaises(ValueError):
            buat_user("bos", **data_user())


class TestBarang(unittest.TestCase):
    def test_kode_menjadi_huruf_besar_dan_stok_awal_nol(self):
        barang = buat_barang()
        self.assertEqual(barang.kode_barang, "BRS-01")
        self.assertEqual(barang.stok, 0)

    def test_stok_tidak_bisa_diubah_langsung(self):
        barang = buat_barang()
        with self.assertRaises(AttributeError):
            barang.stok = 100

    def test_tambah_dan_kurangi_stok(self):
        barang = buat_barang()
        barang.tambah_stok(10)
        barang.kurangi_stok(4)
        self.assertEqual(barang.stok, 6)

    def test_stok_tidak_mencukupi(self):
        barang = buat_barang(stok=3)
        with self.assertRaises(ValueError):
            barang.kurangi_stok(5)
        self.assertEqual(barang.stok, 3)  # stok tidak berubah

    def test_jumlah_tidak_valid(self):
        barang = buat_barang(stok=3)
        for jumlah in (0, -1, 2.5, "abc", True, None):
            with self.assertRaises(ValueError):
                barang.tambah_stok(jumlah)

    def test_stok_menipis(self):
        self.assertTrue(buat_barang(stok=5, minimum_stok=5).is_stok_menipis())
        self.assertFalse(buat_barang(stok=6, minimum_stok=5).is_stok_menipis())

    def test_barang_nonaktif_tidak_bisa_transaksi(self):
        barang = buat_barang(stok=5, status="nonaktif")
        with self.assertRaises(ValueError):
            barang.tambah_stok(1)

    def test_validasi_harga_dan_dari_row(self):
        with self.assertRaises(ValueError):
            buat_barang(harga_beli=-1)
        barang = Barang.dari_row(dict(
            id_barang=2, kode_barang="MG-01", nama_barang="Minyak 1L", id_kategori=2,
            satuan="botol", harga_beli=17500, minimum_stok=10, stok=20, status="aktif"))
        self.assertEqual(barang.stok, 20)


class TestKategoriSupplier(unittest.TestCase):
    def test_kategori(self):
        self.assertEqual(Kategori(1, "  Beras ").nama_kategori, "Beras")
        with self.assertRaises(ValueError):
            Kategori(1, "   ")

    def test_supplier(self):
        sup = Supplier(1, "UD Makmur", "0812-3456-7890", "Bontang")
        self.assertTrue(sup.is_aktif)
        with self.assertRaises(ValueError):
            Supplier(1, "UD Makmur", "abc")
        self.assertEqual(Supplier(1, "UD Makmur").telepon, "")  # opsional


if __name__ == "__main__":
    unittest.main()