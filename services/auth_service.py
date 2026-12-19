"""Service autentikasi: login, logout, dan penyimpanan sesi pengguna aktif."""

from models.user import User, buat_user
from services.base_service import tangani_error_db


def baris_ke_user(row: dict) -> User:
    """Mengubah satu baris tabel users menjadi objek Admin / Petugas."""
    return buat_user(
        row["role"],
        id_user=row["id_user"],
        username=row["username"],
        nama_lengkap=row["nama_lengkap"],
        password_hash=row["password_hash"],
        status=row["status"],
    )


class AuthService:
    """Mengelola siapa yang sedang login (sesi) dan memeriksa hak aksesnya."""

    def __init__(self, db) -> None:
        self.__db = db
        self.__user_aktif = None

    @property
    def user_aktif(self):
        return self.__user_aktif

    @property
    def sudah_login(self) -> bool:
        return self.__user_aktif is not None

    @tangani_error_db
    def login(self, username: str, password: str) -> User:
        username = (username or "").strip().lower()
        if not username or not password:
            raise ValueError("Username dan password wajib diisi.")

        row = self.__db.fetch_one("SELECT * FROM users WHERE username = %s", (username,))
        user = baris_ke_user(row) if row else None
        # Pesan SAMA untuk "user tidak ada" dan "password salah" (tidak membocorkan info)
        if user is None or not user.verifikasi_password(password):
            raise ValueError("Username atau password salah.")
        if not user.is_aktif:
            raise ValueError("Akun Anda dinonaktifkan. Hubungi Admin.")

        self.__user_aktif = user
        return user

    def logout(self) -> None:
        self.__user_aktif = None

    def pastikan_login(self) -> None:
        if self.__user_aktif is None:
            raise PermissionError("Silakan login terlebih dahulu.")

    def pastikan_akses(self, izin: str) -> None:
        self.pastikan_login()
        if not self.__user_aktif.punya_akses(izin):   # polymorphism: Admin/Petugas berbeda
            raise PermissionError("Anda tidak memiliki hak akses untuk fitur ini.")

    @tangani_error_db
    def ganti_password(self, password_lama: str, password_baru: str) -> None:
        """Pengguna yang sedang login mengganti password-nya sendiri."""
        self.pastikan_login()
        user = self.__user_aktif
        if not user.verifikasi_password(password_lama):
            raise ValueError("Password lama salah.")
        user.ubah_password(password_baru)            # validasi + hash dilakukan oleh model
        try:
            self.__db.execute("UPDATE users SET password_hash = %s WHERE id_user = %s",
                              (user.password_hash, user.id_user))
        except Exception:
            # Database gagal -> muat ulang objek dari database agar tetap sinkron
            row = self.__db.fetch_one("SELECT * FROM users WHERE id_user = %s", (user.id_user,))
            self.__user_aktif = baris_ke_user(row)
            raise