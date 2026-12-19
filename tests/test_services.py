"""Uji integrasi FASE 5B: service + MySQL sungguhan.

Syarat: MySQL menyala dan `python -m database.setup_database` sudah dijalankan.
Setiap tes membuat data uji sendiri (awalan UJI / uji_) lalu MEMBERSIHKANNYA,
sehingga data contoh milik aplikasi tidak terganggu.
"""

import unittest
from datetime import date, timedelta

from config import DB_CONFIG
from database.connection import Database
from models.transaksi import BarangKeluar, BarangMasuk
from models.user import Admin, Petugas
from services.auth_service import AuthService
from services.barang_service import BarangService, KategoriService, SupplierService
from services.transaksi_service import TransaksiService
from services.user_service import UserService


class DasarUji(unittest.TestCase):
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

    def setUp(self):
        self.bersihkan()
        self.auth = AuthService(self.db)                       # sesi Admin
        self.auth.login("admin", "admin123")
        self.kategori = KategoriService(self.db, self.auth)
        self.supplier = SupplierService(self.db, self.auth)
        self.barang = BarangService(self.db, self.auth)
        self.users = UserService(self.db, self.auth)
        self.transaksi = TransaksiService(self.db, self.auth)

    def tearDown(self):
        self.bersihkan()

    def bersihkan(self):
        """Menghapus semua data uji (urutan: tabel anak dulu, baru tabel induk)."""
        db = self.db
        db.mulai_transaksi()
        for tabel in ("barang_masuk", "barang_keluar"):
            db.execute(
                f"DELETE FROM {tabel} WHERE id_barang IN "
                "(SELECT id_barang FROM barang WHERE kode_barang LIKE %s) "
                "OR id_user IN (SELECT id_user FROM users WHERE username LIKE %s)",
                ("UJI-%", "uji_%"), commit=False)
        db.execute("DELETE FROM barang WHERE kode_barang LIKE %s", ("UJI-%",), commit=False)
        db.execute("DELETE FROM supplier WHERE nama_supplier LIKE %s", ("UJI %",), commit=False)
        db.execute("DELETE FROM kategori WHERE nama_kategori LIKE %s", ("UJI %",), commit=False)
        db.execute("DELETE FROM users WHERE username LIKE %s", ("uji_%",), commit=False)
        db.commit()

    # ---------- alat bantu ----------
    def siapkan(self, kode="UJI-001", minimum=5):
        """Membuat satu kategori, supplier, dan barang uji. Mengembalikan ID-nya."""
        id_kategori = self.kategori.tambah("UJI Kategori")
        id_supplier = self.supplier.tambah("UJI Supplier", "0812-3456-7890", "Bontang")
        id_barang = self.barang.tambah(kode, "Barang Uji", id_kategori, "pcs", 1000, minimum)
        return id_kategori, id_supplier, id_barang

    def stok(self, id_barang):
        return self.barang.ambil(id_barang).stok

    def login_sebagai(self, username, password):
        auth = AuthService(self.db)
        auth.login(username, password)
        return auth


class TestAuth(DasarUji):
    def test_login_admin_dan_petugas_menghasilkan_class_berbeda(self):
        self.assertIsInstance(self.auth.user_aktif, Admin)
        petugas = self.login_sebagai("petugas", "petugas123")
        self.assertIsInstance(petugas.user_aktif, Petugas)
        self.assertEqual(str(petugas.user_aktif), "Petugas Warung (Petugas)")

    def test_login_gagal_memakai_pesan_yang_sama(self):
        auth = AuthService(self.db)
        with self.assertRaises(ValueError) as salah_password:
            auth.login("admin", "salah")
        with self.assertRaises(ValueError) as tidak_ada:
            auth.login("tidak_ada", "apa_saja")
        self.assertEqual(str(salah_password.exception), str(tidak_ada.exception))
        self.assertFalse(auth.sudah_login)
        with self.assertRaises(ValueError):
            auth.login("", "")

    def test_akun_nonaktif_ditolak(self):
        id_user = self.users.tambah("uji_off", "rahasia123", "Uji Off", "petugas")
        self.users.ubah_status(id_user, "nonaktif")
        with self.assertRaises(ValueError) as ctx:
            AuthService(self.db).login("uji_off", "rahasia123")
        self.assertIn("dinonaktifkan", str(ctx.exception))

    def test_logout_menutup_akses(self):
        self.barang.daftar()                       # sebelum logout: boleh
        self.auth.logout()
        self.assertIsNone(self.auth.user_aktif)
        with self.assertRaises(PermissionError):
            self.barang.daftar()

    def test_ganti_password(self):
        self.users.tambah("uji_pw", "lama1234", "Uji Password", "petugas")
        auth = self.login_sebagai("uji_pw", "lama1234")
        with self.assertRaises(ValueError):
            auth.ganti_password("salah", "baru1234")
        with self.assertRaises(ValueError):
            auth.ganti_password("lama1234", "123")              # terlalu pendek
        auth.ganti_password("lama1234", "baru1234")
        self.login_sebagai("uji_pw", "baru1234")                # password baru bisa
        with self.assertRaises(ValueError):
            AuthService(self.db).login("uji_pw", "lama1234")   # password lama tidak


class TestHakAkses(DasarUji):
    def test_petugas_hanya_melihat_data_master(self):
        petugas = self.login_sebagai("petugas", "petugas123")
        barang = BarangService(self.db, petugas)
        self.assertGreater(len(barang.daftar()), 0)                       # boleh lihat
        with self.assertRaises(PermissionError):
            barang.tambah("UJI-009", "X", 1, "pcs", 1, 1)                 # tidak boleh kelola
        with self.assertRaises(PermissionError):
            KategoriService(self.db, petugas).tambah("UJI Kategori")
        with self.assertRaises(PermissionError):
            UserService(self.db, petugas).daftar()                        # menu pengguna: Admin saja

    def test_tanpa_login_semua_ditolak(self):
        auth = AuthService(self.db)
        with self.assertRaises(PermissionError):
            BarangService(self.db, auth).daftar()
        with self.assertRaises(PermissionError):
            TransaksiService(self.db, auth).riwayat_masuk()


class TestDataMaster(DasarUji):
    def test_kategori_crud_dan_aturan_hapus(self):
        id_kategori = self.kategori.tambah("UJI Kategori")
        with self.assertRaises(ValueError):
            self.kategori.tambah("UJI Kategori")                          # kembar
        with self.assertRaises(ValueError):
            self.kategori.tambah("   ")                                   # kosong
        self.kategori.ubah(id_kategori, "UJI Kategori Baru")
        self.assertEqual(self.kategori.daftar("UJI Kategori Baru")[0]["nama_kategori"], "UJI Kategori Baru")
        self.barang.tambah("UJI-001", "Barang Uji", id_kategori, "pcs", 1000, 5)
        with self.assertRaises(ValueError) as ctx:
            self.kategori.hapus(id_kategori)                              # masih dipakai
        self.assertIn("masih dipakai", str(ctx.exception))
        self.barang.hapus(self.barang.daftar("UJI-001")[0]["id_barang"])
        self.kategori.hapus(id_kategori)                                  # sekarang boleh
        self.assertEqual(self.kategori.daftar("UJI Kategori"), [])

    def test_supplier_crud_dan_nonaktif(self):
        id_supplier = self.supplier.tambah("UJI Supplier", "0812-3456-7890")
        with self.assertRaises(ValueError):
            self.supplier.tambah("UJI Lain", "abc")                       # telepon tidak valid
        self.supplier.ubah(id_supplier, "UJI Supplier Baru", "", "Samarinda")
        self.supplier.ubah_status(id_supplier, "nonaktif")
        self.assertEqual(self.supplier.daftar("UJI Supplier Baru", hanya_aktif=True), [])
        self.assertEqual(len(self.supplier.daftar("UJI Supplier Baru")), 1)
        self.supplier.hapus(id_supplier)                                  # belum ada riwayat

    def test_barang_stok_awal_nol_dan_ubah_tidak_menyentuh_stok(self):
        id_kategori, id_supplier, id_barang = self.siapkan()
        self.assertEqual(self.stok(id_barang), 0)
        self.transaksi.catat_barang_masuk(id_barang, id_supplier, 10, "uji")
        self.barang.ubah(id_barang, "uji-001", "Nama Baru", id_kategori, "dus", 2500, 3)
        barang = self.barang.ambil(id_barang)
        self.assertEqual((barang.kode_barang, barang.nama_barang, barang.satuan), ("UJI-001", "Nama Baru", "dus"))
        self.assertEqual(barang.stok, 10)                                 # stok tidak berubah

    def test_barang_validasi_dan_duplikat(self):
        id_kategori, _, _ = self.siapkan()
        with self.assertRaises(ValueError):
            self.barang.tambah("UJI-002", "Murah", id_kategori, "pcs", -5, 1)   # harga negatif
        with self.assertRaises(ValueError):
            self.barang.tambah("UJI-001", "Kembar", id_kategori, "pcs", 100, 1)  # kode kembar
        with self.assertRaises(ValueError):
            self.barang.tambah("UJI-003", "Tanpa Kategori", 999999, "pcs", 100, 1)  # FK tidak ada

    def test_barang_dengan_riwayat_tidak_bisa_dihapus(self):
        _, id_supplier, id_barang = self.siapkan()
        self.transaksi.catat_barang_masuk(id_barang, id_supplier, 5)
        with self.assertRaises(ValueError) as ctx:
            self.barang.hapus(id_barang)
        self.assertIn("Nonaktifkan", str(ctx.exception))
        self.barang.ubah_status(id_barang, "nonaktif")
        self.assertEqual(self.barang.daftar("UJI-001", hanya_aktif=True), [])

    def test_filter_stok_menipis(self):
        self.siapkan(minimum=5)                                           # stok 0 <= 5
        kode = [b["kode_barang"] for b in self.barang.daftar(hanya_menipis=True)]
        self.assertIn("UJI-001", kode)


class TestPengguna(DasarUji):
    def test_tambah_user_password_ter_hash_dan_tidak_bocor(self):
        self.users.tambah("uji_baru", "rahasia123", "Uji Baru", "admin")
        row = self.db.fetch_one("SELECT * FROM users WHERE username = %s", ("uji_baru",))
        self.assertNotEqual(row["password_hash"], "rahasia123")
        self.assertEqual(row["role"], "admin")
        for baris in self.users.daftar("uji_baru"):
            self.assertNotIn("password_hash", baris)
        with self.assertRaises(ValueError):
            self.users.tambah("uji_baru", "rahasia123", "Kembar", "petugas")   # username kembar
        with self.assertRaises(ValueError):
            self.users.tambah("uji_x", "123", "Pendek", "petugas")             # password pendek
        with self.assertRaises(ValueError):
            self.users.tambah("uji_y", "rahasia123", "Role Salah", "bos")      # role tidak dikenal

    def test_admin_tidak_bisa_merusak_akunnya_sendiri(self):
        id_admin = self.auth.user_aktif.id_user
        with self.assertRaises(ValueError):
            self.users.hapus(id_admin)
        with self.assertRaises(ValueError):
            self.users.ubah_status(id_admin, "nonaktif")
        with self.assertRaises(ValueError):
            self.users.ubah(id_admin, "Administrator", "petugas")

    def test_reset_password(self):
        id_user = self.users.tambah("uji_reset", "lama1234", "Uji Reset", "petugas")
        self.users.reset_password(id_user, "baru1234")
        self.login_sebagai("uji_reset", "baru1234")
        with self.assertRaises(ValueError):
            self.users.reset_password(id_user, "123")

    def test_user_dengan_riwayat_tidak_bisa_dihapus(self):
        _, id_supplier, id_barang = self.siapkan()
        self.transaksi.catat_barang_masuk(id_barang, id_supplier, 5)
        id_user = self.users.tambah("uji_kasir", "kasir1234", "Uji Kasir", "petugas")
        kasir = TransaksiService(self.db, self.login_sebagai("uji_kasir", "kasir1234"))
        kasir.catat_barang_keluar(id_barang, 2, "Terjual")
        with self.assertRaises(ValueError) as ctx:
            self.users.hapus(id_user)
        self.assertIn("Nonaktifkan", str(ctx.exception))


class TestTransaksi(DasarUji):
    def test_barang_masuk_menambah_stok_dan_pencatat_dari_sesi(self):
        _, id_supplier, id_barang = self.siapkan()
        transaksi = self.transaksi.catat_barang_masuk(id_barang, id_supplier, 10, "Restock")
        self.assertIsNotNone(transaksi.id_transaksi)
        self.assertEqual(self.stok(id_barang), 10)
        baris = [r for r in self.transaksi.riwayat_masuk() if r["kode_barang"] == "UJI-001"]
        self.assertEqual(len(baris), 1)
        self.assertEqual((baris[0]["pencatat"], baris[0]["jumlah"], baris[0]["nama_supplier"]),
                         ("admin", 10, "UJI Supplier"))

    def test_barang_keluar_mengurangi_stok(self):
        _, id_supplier, id_barang = self.siapkan()
        self.transaksi.catat_barang_masuk(id_barang, id_supplier, 10)
        self.transaksi.catat_barang_keluar(id_barang, 4, "Terjual")
        self.assertEqual(self.stok(id_barang), 6)
        baris = [r for r in self.transaksi.riwayat_keluar() if r["kode_barang"] == "UJI-001"]
        self.assertEqual((len(baris), baris[0]["jumlah"], baris[0]["keterangan"]), (1, 4, "Terjual"))

    def test_stok_tidak_mencukupi_ditolak_dan_tidak_ada_jejak(self):
        _, id_supplier, id_barang = self.siapkan()
        self.transaksi.catat_barang_masuk(id_barang, id_supplier, 3)
        with self.assertRaises(ValueError) as ctx:
            self.transaksi.catat_barang_keluar(id_barang, 5, "Terjual")
        self.assertIn("Stok tidak mencukupi", str(ctx.exception))
        self.assertEqual(self.stok(id_barang), 3)
        self.assertEqual([r for r in self.transaksi.riwayat_keluar() if r["kode_barang"] == "UJI-001"], [])

    def test_input_tidak_valid_ditolak(self):
        _, id_supplier, id_barang = self.siapkan()
        for jumlah in (0, -2, 1.5, "abc"):
            with self.assertRaises(ValueError):
                self.transaksi.catat_barang_masuk(id_barang, id_supplier, jumlah)
        with self.assertRaises(ValueError):
            self.transaksi.catat_barang_keluar(id_barang, 1, "   ")           # keterangan wajib
        with self.assertRaises(ValueError):
            self.transaksi.catat_barang_masuk(999999, id_supplier, 1)         # barang tidak ada

    def test_supplier_nonaktif_ditolak(self):
        _, id_supplier, id_barang = self.siapkan()
        self.supplier.ubah_status(id_supplier, "nonaktif")
        with self.assertRaises(ValueError):
            self.transaksi.catat_barang_masuk(id_barang, id_supplier, 5)
        self.assertEqual(self.stok(id_barang), 0)

    def test_polymorphism_catat_menerima_jenis_transaksi_apa_pun(self):
        _, id_supplier, id_barang = self.siapkan()
        id_admin = self.auth.user_aktif.id_user
        daftar = [BarangMasuk(None, id_barang, id_supplier, id_admin, 20, "Restock"),
                  BarangKeluar(None, id_barang, id_admin, 7, "Terjual")]
        for transaksi in daftar:
            self.assertTrue(self.transaksi.catat(transaksi))                  # perintah SAMA
        self.assertEqual(self.stok(id_barang), 13)

    def test_petugas_boleh_mencatat_transaksi(self):
        _, id_supplier, id_barang = self.siapkan()
        petugas = TransaksiService(self.db, self.login_sebagai("petugas", "petugas123"))
        petugas.catat_barang_masuk(id_barang, id_supplier, 8)
        petugas.catat_barang_keluar(id_barang, 3, "Terjual")
        self.assertEqual(self.stok(id_barang), 5)
        baris = [r for r in petugas.riwayat_keluar() if r["kode_barang"] == "UJI-001"]
        self.assertEqual(baris[0]["pencatat"], "petugas")

    def test_filter_periode(self):
        _, id_supplier, id_barang = self.siapkan()
        self.transaksi.catat_barang_masuk(id_barang, id_supplier, 5)
        hari_ini, besok = date.today(), date.today() + timedelta(days=1)
        def jumlah(**filter_):
            return len([r for r in self.transaksi.riwayat_masuk(**filter_) if r["kode_barang"] == "UJI-001"])
        self.assertEqual(jumlah(dari=hari_ini, sampai=hari_ini), 1)
        self.assertEqual(jumlah(dari=besok), 0)
        self.assertEqual(jumlah(sampai=hari_ini - timedelta(days=1)), 0)


if __name__ == "__main__":
    unittest.main()