"""Halaman Kategori barang."""

from views.halaman_daftar import HalamanDaftar


class KategoriView(HalamanDaftar):
    JUDUL = "Kategori"
    IZIN_KELOLA = "kategori.kelola"
    PLACEHOLDER_CARI = "Cari kategori..."
    SATUAN_DATA = "kategori"
    TEKS_KOSONG = "Belum ada kategori."
    KOLOM = [("id_kategori", "ID", 80, "w"), ("nama_kategori", "Nama Kategori", 500, "w")]

    def subjudul_header(self, user) -> str:
        return "Kelompokkan barang agar mudah dicari dan dilaporkan."

    def ambil_data(self, kata_kunci: str) -> list:
        return self.layanan.kategori.daftar(kata_kunci)

    def daftar_aksi(self) -> list:
        return [
            {"teks": "Tambah", "ikon": "tambah", "gaya": "utama", "perintah": self._tambah},
            {"teks": "Ubah", "ikon": "ubah", "perlu_pilihan": True, "ganda": True, "perintah": self._ubah},
            {"teks": "Hapus", "ikon": "hapus", "gaya": "garis", "perlu_pilihan": True, "perintah": self._hapus},
        ]

    BIDANG = [{"kunci": "nama_kategori", "label": "Nama kategori", "placeholder": "mis. Beras", "lebar": 2}]

    def _tambah(self, _baris) -> None:
        def simpan(nilai):
            self.layanan.kategori.tambah(nilai["nama_kategori"])
            self.muat_ulang()
        self.buka_form("Tambah Kategori", self.BIDANG, {}, simpan, "Isi nama kategori baru.")

    def _ubah(self, baris) -> None:
        def simpan(nilai):
            self.layanan.kategori.ubah(baris["id_kategori"], nilai["nama_kategori"])
            self.muat_ulang()
        self.buka_form("Ubah Kategori", self.BIDANG, baris, simpan, "Perbarui nama kategori.")

    def _hapus(self, baris) -> None:
        if self.konfirmasi("Hapus kategori", f"Hapus kategori “{baris['nama_kategori']}”?\n"
                           "Tindakan ini tidak dapat dibatalkan."):
            self.jalankan_dan_muat(self.layanan.kategori.hapus, baris["id_kategori"])
