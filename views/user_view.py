"""Halaman Pengguna (khusus Admin): akun, role, reset password, dan status."""

from views.halaman_daftar import HalamanDaftar

OPSI_ROLE = [("Petugas", "petugas"), ("Admin", "admin")]


class PenggunaView(HalamanDaftar):
    JUDUL = "Pengguna"
    IZIN_KELOLA = "pengguna.kelola"
    PLACEHOLDER_CARI = "Cari pengguna..."
    SATUAN_DATA = "pengguna"
    TEKS_KOSONG = "Belum ada pengguna."
    KOLOM = [("username", "Username", 150, "w"), ("nama_lengkap", "Nama Lengkap", 250, "w"),
             ("role_teks", "Role", 100, "center"), ("status_teks", "Status", 90, "center")]

    def subjudul_header(self, user) -> str:
        return "Kelola akun yang dapat masuk ke aplikasi."

    def ambil_data(self, kata_kunci: str) -> list:
        baris = self.layanan.users.daftar(kata_kunci)
        for b in baris:
            b["role_teks"] = b["role"].capitalize()
            b["status_teks"] = b["status"].capitalize()
        return baris

    def warna_baris(self, baris: dict):
        return "redup" if baris["status"] == "nonaktif" else None

    def daftar_aksi(self) -> list:
        return [
            {"teks": "Tambah", "ikon": "tambah", "gaya": "utama", "perintah": self._tambah},
            {"teks": "Ubah", "ikon": "ubah", "perlu_pilihan": True, "ganda": True, "perintah": self._ubah},
            {"teks": "Reset Password", "ikon": "password", "perlu_pilihan": True, "lebar": 160,
             "perintah": self._reset_password},
            {"teks": "Nonaktifkan", "ikon": "status", "perlu_pilihan": True, "lebar": 140,
             "teks_dinamis": lambda b: "Nonaktifkan" if b["status"] == "aktif" else "Aktifkan",
             "perintah": self._ubah_status},
            {"teks": "Hapus", "ikon": "hapus", "gaya": "garis", "perlu_pilihan": True, "perintah": self._hapus},
        ]

    def _tambah(self, _baris) -> None:
        bidang = [
            {"kunci": "username", "label": "Username", "placeholder": "mis. kasir02"},
            {"kunci": "nama_lengkap", "label": "Nama lengkap", "placeholder": "mis. Siti Aminah"},
            {"kunci": "password", "label": "Password (minimal 6 karakter)", "jenis": "sandi"},
            {"kunci": "role", "label": "Role", "jenis": "pilihan", "opsi": OPSI_ROLE},
        ]

        def simpan(n):
            self.layanan.users.tambah(n["username"], n["password"], n["nama_lengkap"], n["role"] or "")
            self.muat_ulang()
        self.buka_form("Tambah Pengguna", bidang, {"role": "petugas"}, simpan, "Buat akun baru untuk warung.")

    def _ubah(self, baris) -> None:
        bidang = [
            {"kunci": "username", "label": "Username (tidak dapat diubah)", "readonly": True},
            {"kunci": "nama_lengkap", "label": "Nama lengkap"},
            {"kunci": "role", "label": "Role", "jenis": "pilihan", "opsi": OPSI_ROLE, "lebar": 2},
        ]

        def simpan(n):
            self.layanan.users.ubah(baris["id_user"], n["nama_lengkap"], n["role"] or "")
            self.muat_ulang()
        self.buka_form("Ubah Pengguna", bidang, baris, simpan, "Perbarui nama dan role.")

    def _reset_password(self, baris) -> None:
        bidang = [
            {"kunci": "baru", "label": "Password baru (minimal 6 karakter)", "jenis": "sandi", "lebar": 2},
            {"kunci": "ulang", "label": "Ulangi password baru", "jenis": "sandi", "lebar": 2},
        ]

        def simpan(n):
            if n["baru"] != n["ulang"]:
                raise ValueError("Konfirmasi password tidak sama.")
            self.layanan.users.reset_password(baris["id_user"], n["baru"])
        self.buka_form("Reset Password", bidang, {}, simpan, f"Akun: {baris['username']}")

    def _ubah_status(self, baris) -> None:
        baru = "nonaktif" if baris["status"] == "aktif" else "aktif"
        if baru == "nonaktif" and not self.konfirmasi(
                "Nonaktifkan pengguna", f"Nonaktifkan akun “{baris['username']}”?\nAkun ini tidak akan bisa login."):
            return
        self.jalankan_dan_muat(self.layanan.users.ubah_status, baris["id_user"], baru)

    def _hapus(self, baris) -> None:
        if self.konfirmasi("Hapus pengguna", f"Hapus akun “{baris['username']}”?\n"
                           "Tindakan ini tidak dapat dibatalkan."):
            self.jalankan_dan_muat(self.layanan.users.hapus, baris["id_user"])
