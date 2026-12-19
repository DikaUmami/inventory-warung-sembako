"""Service pengelolaan pengguna (khusus Admin)."""

from models.user import User, buat_user
from services.auth_service import baris_ke_user
from services.base_service import BaseService, tangani_error_db
from utils import security
from utils.validators import validasi_pilihan

ROLE_VALID = ("admin", "petugas")


class UserService(BaseService):
    def _muat(self, id_user: int) -> User:
        row = self._db.fetch_one("SELECT * FROM users WHERE id_user = %s", (id_user,))
        if row is None:
            raise ValueError("Pengguna tidak ditemukan.")
        return baris_ke_user(row)

    def _id_sendiri(self):
        return self._auth.user_aktif.id_user

    @tangani_error_db
    def daftar(self, kata_kunci: str = "") -> list[dict]:
        """Daftar pengguna. Kolom password_hash sengaja TIDAK ikut diambil."""
        self._pastikan_akses("pengguna.kelola")
        pola = f"%{(kata_kunci or '').strip()}%"
        return self._db.fetch_all(
            "SELECT id_user, username, nama_lengkap, role, status FROM users "
            "WHERE username LIKE %s OR nama_lengkap LIKE %s ORDER BY username", (pola, pola))

    @tangani_error_db
    def tambah(self, username: str, password: str, nama_lengkap: str, role: str) -> int:
        self._pastikan_akses("pengguna.kelola")
        security.validasi_password_baru(password)
        # buat_user() memilih class Admin / Petugas dan memvalidasi semua isiannya
        user = buat_user(role, id_user=None, username=username, nama_lengkap=nama_lengkap,
                         password_hash=security.hash_password(password))
        return self._db.execute(
            "INSERT INTO users (username, password_hash, nama_lengkap, role) VALUES (%s, %s, %s, %s)",
            (user.username, user.password_hash, user.nama_lengkap, user.get_role()))

    @tangani_error_db
    def ubah(self, id_user: int, nama_lengkap: str, role: str) -> None:
        self._pastikan_akses("pengguna.kelola")
        user = self._muat(id_user)
        user.nama_lengkap = nama_lengkap
        role = validasi_pilihan(role, "Role", ROLE_VALID)
        if id_user == self._id_sendiri() and role != user.get_role():
            raise ValueError("Anda tidak dapat mengubah role akun Anda sendiri.")
        self._db.execute("UPDATE users SET nama_lengkap = %s, role = %s WHERE id_user = %s",
                         (user.nama_lengkap, role, id_user))

    @tangani_error_db
    def ubah_status(self, id_user: int, status: str) -> None:
        self._pastikan_akses("pengguna.kelola")
        user = self._muat(id_user)
        user.status = status
        if id_user == self._id_sendiri() and user.status == "nonaktif":
            raise ValueError("Anda tidak dapat menonaktifkan akun Anda sendiri.")
        self._db.execute("UPDATE users SET status = %s WHERE id_user = %s", (user.status, id_user))

    @tangani_error_db
    def reset_password(self, id_user: int, password_baru: str) -> None:
        self._pastikan_akses("pengguna.kelola")
        user = self._muat(id_user)
        user.ubah_password(password_baru)        # validasi + hash dilakukan oleh model
        self._db.execute("UPDATE users SET password_hash = %s WHERE id_user = %s",
                         (user.password_hash, id_user))

    @tangani_error_db
    def hapus(self, id_user: int) -> None:
        self._pastikan_akses("pengguna.kelola")
        self._muat(id_user)
        if id_user == self._id_sendiri():
            raise ValueError("Anda tidak dapat menghapus akun Anda sendiri.")
        riwayat = (self._hitung("SELECT COUNT(*) AS n FROM barang_masuk WHERE id_user = %s", (id_user,))
                   + self._hitung("SELECT COUNT(*) AS n FROM barang_keluar WHERE id_user = %s", (id_user,)))
        if riwayat:
            raise ValueError("Pengguna sudah punya riwayat transaksi. Nonaktifkan saja, jangan dihapus.")
        self._db.execute("DELETE FROM users WHERE id_user = %s", (id_user,))