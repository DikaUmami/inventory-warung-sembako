"""Halaman Supplier."""

from views.halaman_daftar import HalamanDaftar


class SupplierView(HalamanDaftar):
    JUDUL = "Supplier"
    IZIN_KELOLA = "supplier.kelola"
    PLACEHOLDER_CARI = "Cari supplier..."
    SATUAN_DATA = "supplier"
    TEKS_KOSONG = "Belum ada supplier."
    KOLOM = [("nama_supplier", "Nama Supplier", 210, "w"), ("telepon", "Telepon", 130, "w"),
             ("alamat", "Alamat", 310, "w"), ("status_teks", "Status", 80, "center")]

    BIDANG = [
        {"kunci": "nama_supplier", "label": "Nama supplier", "placeholder": "mis. UD Sumber Makmur", "lebar": 2},
        {"kunci": "telepon", "label": "Nomor telepon (opsional)", "placeholder": "mis. 0812-3456-7890"},
        {"kunci": "alamat", "label": "Alamat (opsional)", "placeholder": "mis. Jl. Pasar Lama No. 12"},
    ]

    def subjudul_header(self, user) -> str:
        return "Daftar pemasok barang warung."

    def ambil_data(self, kata_kunci: str) -> list:
        baris = self.layanan.supplier.daftar(kata_kunci)
        for b in baris:
            b["status_teks"] = b["status"].capitalize()
            b["telepon"] = b["telepon"] or "-"
            b["alamat"] = b["alamat"] or "-"
        return baris

    def warna_baris(self, baris: dict):
        return "redup" if baris["status"] == "nonaktif" else None

    def daftar_aksi(self) -> list:
        return [
            {"teks": "Tambah", "ikon": "tambah", "gaya": "utama", "perintah": self._tambah},
            {"teks": "Ubah", "ikon": "ubah", "perlu_pilihan": True, "ganda": True, "perintah": self._ubah},
            {"teks": "Nonaktifkan", "ikon": "status", "perlu_pilihan": True, "lebar": 140,
             "teks_dinamis": lambda b: "Nonaktifkan" if b["status"] == "aktif" else "Aktifkan",
             "perintah": self._ubah_status},
            {"teks": "Hapus", "ikon": "hapus", "gaya": "garis", "perlu_pilihan": True, "perintah": self._hapus},
        ]

    def _tambah(self, _baris) -> None:
        def simpan(n):
            self.layanan.supplier.tambah(n["nama_supplier"], n["telepon"], n["alamat"])
            self.muat_ulang()
        self.buka_form("Tambah Supplier", self.BIDANG, {}, simpan, "Isi data pemasok baru.")

    def _ubah(self, baris) -> None:
        awal = dict(baris, telepon="" if baris["telepon"] == "-" else baris["telepon"],
                    alamat="" if baris["alamat"] == "-" else baris["alamat"])

        def simpan(n):
            self.layanan.supplier.ubah(baris["id_supplier"], n["nama_supplier"], n["telepon"], n["alamat"])
            self.muat_ulang()
        self.buka_form("Ubah Supplier", self.BIDANG, awal, simpan, "Perbarui data pemasok.")

    def _ubah_status(self, baris) -> None:
        baru = "nonaktif" if baris["status"] == "aktif" else "aktif"
        if baru == "nonaktif" and not self.konfirmasi(
                "Nonaktifkan supplier", f"Nonaktifkan “{baris['nama_supplier']}”?\n"
                                        "Supplier nonaktif tidak bisa dipilih pada barang masuk."):
            return
        self.jalankan_dan_muat(self.layanan.supplier.ubah_status, baris["id_supplier"], baru)

    def _hapus(self, baris) -> None:
        if self.konfirmasi("Hapus supplier", f"Hapus supplier “{baris['nama_supplier']}”?\n"
                           "Tindakan ini tidak dapat dibatalkan."):
            self.jalankan_dan_muat(self.layanan.supplier.hapus, baris["id_supplier"])
