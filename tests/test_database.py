"""Uji integrasi FASE 5A: struktur tabel, data awal, dan aturan (constraint) database.

Syarat: MySQL menyala dan `python -m database.setup_database` sudah dijalankan.
Tes ini tidak mengubah data (semua operasi yang diuji memang harus DITOLAK database).
"""

import unittest

from mysql.connector import Error

from config import DB_CONFIG
from database.connection import Database
from utils.security import verifikasi_password


class TestDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = Database(DB_CONFIG)
        try:
            cls.db.connect()
        except ConnectionError as err:
            raise unittest.SkipTest(f"MySQL tidak dapat dihubungi: {err}")

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def id_pertama(self, tabel, kolom):
        return self.db.fetch_one(f"SELECT {kolom} AS id FROM {tabel} ORDER BY {kolom} LIMIT 1")["id"]

    # ---------- Struktur ----------
    def test_enam_tabel_ada(self):
        tabel = {list(baris.values())[0] for baris in self.db.fetch_all("SHOW TABLES")}
        self.assertTrue({"users", "kategori", "supplier", "barang",
                         "barang_masuk", "barang_keluar"} <= tabel)

    # ---------- Data awal ----------
    def test_pengguna_awal_dan_password_ter_hash(self):
        baris = {r["username"]: r for r in self.db.fetch_all("SELECT * FROM users")}
        self.assertEqual(baris["admin"]["role"], "admin")
        self.assertEqual(baris["petugas"]["role"], "petugas")
        for username, password in (("admin", "admin123"), ("petugas", "petugas123")):
            hash_tersimpan = baris[username]["password_hash"]
            self.assertNotEqual(hash_tersimpan, password)               # bukan plaintext
            self.assertTrue(verifikasi_password(password, hash_tersimpan))

    def test_stok_selalu_sama_dengan_masuk_dikurangi_keluar(self):
        hasil = self.db.fetch_all(
            "SELECT b.kode_barang, b.stok, "
            "COALESCE((SELECT SUM(jumlah) FROM barang_masuk  WHERE id_barang = b.id_barang), 0) - "
            "COALESCE((SELECT SUM(jumlah) FROM barang_keluar WHERE id_barang = b.id_barang), 0) AS hitung "
            "FROM barang b")
        self.assertGreater(len(hasil), 0)
        for baris in hasil:
            self.assertEqual(baris["stok"], int(baris["hitung"]), baris["kode_barang"])

    def test_ada_barang_stok_menipis(self):
        n = self.db.fetch_one("SELECT COUNT(*) AS n FROM barang WHERE stok <= minimum_stok")["n"]
        self.assertGreaterEqual(n, 1)

    # ---------- Aturan database (harus MENOLAK data tidak valid) ----------
    def test_stok_negatif_ditolak(self):
        with self.assertRaises(Error):
            self.db.execute("UPDATE barang SET stok = -1 WHERE id_barang = %s",
                            (self.id_pertama("barang", "id_barang"),))

    def test_jumlah_transaksi_nol_ditolak(self):
        with self.assertRaises(Error):
            self.db.execute(
                "INSERT INTO barang_keluar (tanggal, id_barang, id_user, jumlah, keterangan) "
                "VALUES (NOW(), %s, %s, 0, 'uji')",
                (self.id_pertama("barang", "id_barang"), self.id_pertama("users", "id_user")))

    def test_username_harus_unik(self):
        with self.assertRaises(Error):
            self.db.execute(
                "INSERT INTO users (username, password_hash, nama_lengkap, role) "
                "VALUES ('admin', 'x', 'Duplikat', 'admin')")

    def test_kategori_yang_dipakai_tidak_bisa_dihapus(self):
        id_kategori = self.db.fetch_one("SELECT id_kategori AS id FROM barang LIMIT 1")["id"]
        with self.assertRaises(Error):
            self.db.execute("DELETE FROM kategori WHERE id_kategori = %s", (id_kategori,))

    def test_transaksi_tidak_boleh_merujuk_barang_yang_tidak_ada(self):
        with self.assertRaises(Error):
            self.db.execute(
                "INSERT INTO barang_keluar (tanggal, id_barang, id_user, jumlah, keterangan) "
                "VALUES (NOW(), 999999, %s, 1, 'uji')", (self.id_pertama("users", "id_user"),))


if __name__ == "__main__":
    unittest.main()