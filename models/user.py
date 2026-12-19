"""Model pengguna: User (abstract) -> Admin dan Petugas."""

from abc import ABC, abstractmethod

from utils import security
from utils.validators import validasi_pilihan, validasi_teks, validasi_username

STATUS_VALID = ("aktif", "nonaktif")


class User(ABC):
    """Class dasar abstrak untuk semua pengguna aplikasi."""

    def __init__(self, id_user, username, nama_lengkap, password_hash, status="aktif"):
        # Semua atribut private (encapsulation); akses lewat property di bawah
        self.__id_user = id_user
        self.__username = validasi_username(username)
        self.__nama_lengkap = validasi_teks(nama_lengkap, "Nama lengkap", 100)
        self.__password_hash = password_hash
        self.__status = validasi_pilihan(status, "Status", STATUS_VALID)

    # ---------- Property (getter / setter) ----------
    @property
    def id_user(self):
        return self.__id_user

    @property
    def username(self) -> str:
        return self.__username

    @property
    def nama_lengkap(self) -> str:
        return self.__nama_lengkap

    @nama_lengkap.setter
    def nama_lengkap(self, nilai: str) -> None:
        self.__nama_lengkap = validasi_teks(nilai, "Nama lengkap", 100)

    @property
    def status(self) -> str:
        return self.__status

    @status.setter
    def status(self, nilai: str) -> None:
        self.__status = validasi_pilihan(nilai, "Status", STATUS_VALID)

    @property
    def is_aktif(self) -> bool:
        return self.__status == "aktif"

    @property
    def password_hash(self) -> str:
        """Hanya-baca: dipakai untuk disimpan ke database. Tidak ada setter."""
        return self.__password_hash

    # ---------- Perilaku ----------
    def verifikasi_password(self, password: str) -> bool:
        """Mencocokkan password yang diketik dengan hash tersimpan."""
        return security.verifikasi_password(password, self.__password_hash)

    def ubah_password(self, password_baru: str) -> None:
        """Satu-satunya cara mengganti password: divalidasi lalu di-hash."""
        security.validasi_password_baru(password_baru)
        self.__password_hash = security.hash_password(password_baru)

    def punya_akses(self, izin: str) -> bool:
        """Method konkret yang memanfaatkan get_hak_akses() milik tiap subclass."""
        return izin in self.get_hak_akses()

    # ---------- Method abstrak (WAJIB diimplementasikan subclass) ----------
    @abstractmethod
    def get_role(self) -> str:
        """Nama role sesuai kolom 'role' di database."""

    @abstractmethod
    def get_hak_akses(self) -> list[str]:
        """Daftar izin menu/fitur yang dimiliki role ini."""

    def __str__(self) -> str:
        return f"{self.__nama_lengkap} ({self.get_role().capitalize()})"


class Admin(User):
    """Pemilik warung: akses penuh, termasuk kelola data master dan pengguna."""

    def get_role(self) -> str:
        return "admin"

    def get_hak_akses(self) -> list[str]:
        return [
            "dashboard",
            "barang.lihat", "barang.kelola",
            "kategori.lihat", "kategori.kelola",
            "supplier.lihat", "supplier.kelola",
            "pengguna.kelola",
            "barang_masuk", "barang_keluar",
            "laporan",
        ]


class Petugas(User):
    """Penjaga warung: mencatat transaksi dan hanya melihat data master."""

    def get_role(self) -> str:
        return "petugas"

    def get_hak_akses(self) -> list[str]:
        return [
            "dashboard",
            "barang.lihat",
            "kategori.lihat",
            "supplier.lihat",
            "barang_masuk", "barang_keluar",
            "laporan",
        ]


# ---------- Factory sederhana ----------
_KELAS_ROLE = {"admin": Admin, "petugas": Petugas}


def buat_user(role: str, **data) -> User:
    """Membuat objek Admin / Petugas dari role (dipakai saat login & membaca data user)."""
    kelas = _KELAS_ROLE.get(role)
    if kelas is None:
        raise ValueError(f"Role tidak dikenal: {role!r}")
    return kelas(**data)