"""Service data master: Kategori, Supplier, dan Barang (CRUD)."""

from models.barang import Barang
from models.kategori import Kategori
from models.supplier import Supplier
from services.base_service import BaseService, tangani_error_db
from utils.validators import validasi_pilihan


def _pola_cari(kata_kunci: str) -> str:
    return f"%{(kata_kunci or '').strip()}%"


class KategoriService(BaseService):
    @tangani_error_db
    def daftar(self, kata_kunci: str = "") -> list[dict]:
        self._pastikan_akses("kategori.lihat")
        return self._db.fetch_all(
            "SELECT id_kategori, nama_kategori FROM kategori "
            "WHERE nama_kategori LIKE %s ORDER BY nama_kategori", (_pola_cari(kata_kunci),))

    @tangani_error_db
    def tambah(self, nama_kategori: str) -> int:
        self._pastikan_akses("kategori.kelola")
        kategori = Kategori(None, nama_kategori)          # validasi lewat model
        return self._db.execute("INSERT INTO kategori (nama_kategori) VALUES (%s)",
                                (kategori.nama_kategori,))

    @tangani_error_db
    def ubah(self, id_kategori: int, nama_kategori: str) -> None:
        self._pastikan_akses("kategori.kelola")
        self._pastikan_ada("kategori", "id_kategori", id_kategori, "Kategori")
        kategori = Kategori(id_kategori, nama_kategori)
        self._db.execute("UPDATE kategori SET nama_kategori = %s WHERE id_kategori = %s",
                         (kategori.nama_kategori, id_kategori))

    @tangani_error_db
    def hapus(self, id_kategori: int) -> None:
        self._pastikan_akses("kategori.kelola")
        self._pastikan_ada("kategori", "id_kategori", id_kategori, "Kategori")
        dipakai = self._hitung("SELECT COUNT(*) AS n FROM barang WHERE id_kategori = %s", (id_kategori,))
        if dipakai:
            raise ValueError(f"Kategori masih dipakai oleh {dipakai} barang, jadi tidak bisa dihapus.")
        self._db.execute("DELETE FROM kategori WHERE id_kategori = %s", (id_kategori,))


class SupplierService(BaseService):
    @tangani_error_db
    def daftar(self, kata_kunci: str = "", hanya_aktif: bool = False) -> list[dict]:
        self._pastikan_akses("supplier.lihat")
        sql = ("SELECT id_supplier, nama_supplier, telepon, alamat, status "
               "FROM supplier WHERE nama_supplier LIKE %s")
        if hanya_aktif:
            sql += " AND status = 'aktif'"
        return self._db.fetch_all(sql + " ORDER BY nama_supplier", (_pola_cari(kata_kunci),))

    @tangani_error_db
    def tambah(self, nama_supplier: str, telepon: str = "", alamat: str = "") -> int:
        self._pastikan_akses("supplier.kelola")
        supplier = Supplier(None, nama_supplier, telepon, alamat)
        return self._db.execute(
            "INSERT INTO supplier (nama_supplier, telepon, alamat) VALUES (%s, %s, %s)",
            (supplier.nama_supplier, supplier.telepon or None, supplier.alamat or None))

    @tangani_error_db
    def ubah(self, id_supplier: int, nama_supplier: str, telepon: str = "", alamat: str = "") -> None:
        self._pastikan_akses("supplier.kelola")
        self._pastikan_ada("supplier", "id_supplier", id_supplier, "Supplier")
        supplier = Supplier(id_supplier, nama_supplier, telepon, alamat)
        self._db.execute(
            "UPDATE supplier SET nama_supplier = %s, telepon = %s, alamat = %s WHERE id_supplier = %s",
            (supplier.nama_supplier, supplier.telepon or None, supplier.alamat or None, id_supplier))

    @tangani_error_db
    def ubah_status(self, id_supplier: int, status: str) -> None:
        self._pastikan_akses("supplier.kelola")
        self._pastikan_ada("supplier", "id_supplier", id_supplier, "Supplier")
        status = validasi_pilihan(status, "Status", ("aktif", "nonaktif"))
        self._db.execute("UPDATE supplier SET status = %s WHERE id_supplier = %s", (status, id_supplier))

    @tangani_error_db
    def hapus(self, id_supplier: int) -> None:
        self._pastikan_akses("supplier.kelola")
        self._pastikan_ada("supplier", "id_supplier", id_supplier, "Supplier")
        riwayat = self._hitung("SELECT COUNT(*) AS n FROM barang_masuk WHERE id_supplier = %s", (id_supplier,))
        if riwayat:
            raise ValueError("Supplier sudah punya riwayat transaksi. Nonaktifkan saja, jangan dihapus.")
        self._db.execute("DELETE FROM supplier WHERE id_supplier = %s", (id_supplier,))


class BarangService(BaseService):
    @tangani_error_db
    def daftar(self, kata_kunci: str = "", id_kategori=None,
               hanya_aktif: bool = False, hanya_menipis: bool = False) -> list[dict]:
        """Daftar barang (beserta nama kategori) untuk ditampilkan di tabel."""
        self._pastikan_akses("barang.lihat")
        sql = ("SELECT b.id_barang, b.kode_barang, b.nama_barang, b.id_kategori, k.nama_kategori, "
               "b.satuan, b.harga_beli, b.stok, b.minimum_stok, b.status "
               "FROM barang b JOIN kategori k ON k.id_kategori = b.id_kategori "
               "WHERE (b.kode_barang LIKE %s OR b.nama_barang LIKE %s)")
        params = [_pola_cari(kata_kunci)] * 2
        if id_kategori is not None:
            sql += " AND b.id_kategori = %s"
            params.append(id_kategori)
        if hanya_aktif:
            sql += " AND b.status = 'aktif'"
        if hanya_menipis:
            sql += " AND b.stok <= b.minimum_stok"
        return self._db.fetch_all(sql + " ORDER BY b.nama_barang", tuple(params))

    @tangani_error_db
    def ambil(self, id_barang: int) -> Barang:
        """Mengambil satu barang sebagai OBJEK Barang."""
        self._pastikan_akses("barang.lihat")
        row = self._db.fetch_one("SELECT * FROM barang WHERE id_barang = %s", (id_barang,))
        if row is None:
            raise ValueError("Barang tidak ditemukan.")
        return Barang.dari_row(row)

    @tangani_error_db
    def tambah(self, kode_barang, nama_barang, id_kategori, satuan, harga_beli, minimum_stok) -> int:
        """Menambah barang baru. Stok awal selalu 0, diisi lewat transaksi barang masuk."""
        self._pastikan_akses("barang.kelola")
        barang = Barang(None, kode_barang, nama_barang, id_kategori, satuan, harga_beli, minimum_stok)
        return self._db.execute(
            "INSERT INTO barang (kode_barang, nama_barang, id_kategori, satuan, harga_beli, minimum_stok) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (barang.kode_barang, barang.nama_barang, barang.id_kategori, barang.satuan,
             barang.harga_beli, barang.minimum_stok))

    @tangani_error_db
    def ubah(self, id_barang, kode_barang, nama_barang, id_kategori, satuan, harga_beli, minimum_stok) -> None:
        """Mengubah data barang. Kolom stok SENGAJA tidak ikut diubah."""
        self._pastikan_akses("barang.kelola")
        barang = self.ambil(id_barang)
        barang.kode_barang = kode_barang        # setiap setter memvalidasi nilainya
        barang.nama_barang = nama_barang
        barang.id_kategori = id_kategori
        barang.satuan = satuan
        barang.harga_beli = harga_beli
        barang.minimum_stok = minimum_stok
        self._db.execute(
            "UPDATE barang SET kode_barang = %s, nama_barang = %s, id_kategori = %s, satuan = %s, "
            "harga_beli = %s, minimum_stok = %s WHERE id_barang = %s",
            (barang.kode_barang, barang.nama_barang, barang.id_kategori, barang.satuan,
             barang.harga_beli, barang.minimum_stok, id_barang))

    @tangani_error_db
    def ubah_status(self, id_barang: int, status: str) -> None:
        self._pastikan_akses("barang.kelola")
        barang = self.ambil(id_barang)
        barang.status = status                  # divalidasi oleh model
        self._db.execute("UPDATE barang SET status = %s WHERE id_barang = %s",
                         (barang.status, id_barang))

    @tangani_error_db
    def hapus(self, id_barang: int) -> None:
        self._pastikan_akses("barang.kelola")
        self.ambil(id_barang)
        riwayat = (self._hitung("SELECT COUNT(*) AS n FROM barang_masuk WHERE id_barang = %s", (id_barang,))
                   + self._hitung("SELECT COUNT(*) AS n FROM barang_keluar WHERE id_barang = %s", (id_barang,)))
        if riwayat:
            raise ValueError("Barang sudah punya riwayat transaksi. Nonaktifkan saja, jangan dihapus.")
        self._db.execute("DELETE FROM barang WHERE id_barang = %s", (id_barang,))