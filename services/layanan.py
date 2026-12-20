"""Wadah semua service, agar GUI cukup menerima SATU objek."""

from services.auth_service import AuthService
from services.barang_service import BarangService, KategoriService, SupplierService
from services.laporan_service import LaporanService
from services.transaksi_service import TransaksiService
from services.user_service import UserService


class Layanan:
    """Membuat dan menyimpan seluruh service yang berbagi satu database dan satu sesi login."""

    def __init__(self, db) -> None:
        self.auth = AuthService(db)
        self.kategori = KategoriService(db, self.auth)
        self.supplier = SupplierService(db, self.auth)
        self.barang = BarangService(db, self.auth)
        self.users = UserService(db, self.auth)
        self.transaksi = TransaksiService(db, self.auth)
        self.laporan = LaporanService(db, self.auth)