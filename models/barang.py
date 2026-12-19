"""Model Barang dengan stok yang dilindungi (encapsulation)."""

from utils.validators import (
    validasi_bilangan_bulat,
    validasi_harga,
    validasi_kode_barang,
    validasi_pilihan,
    validasi_teks,
)

STATUS_VALID = ("aktif", "nonaktif")


class Barang:
    """Representasi satu jenis barang di warung."""

    def __init__(self, id_barang, kode_barang, nama_barang, id_kategori, satuan,
                 harga_beli, minimum_stok, stok=0, status="aktif"):
        self.__id_barang = id_barang
        self.__stok = validasi_bilangan_bulat(stok, "Stok", 0)  # tidak punya setter!
        # Memakai setter agar validasi ikut berjalan saat objek dibuat
        self.kode_barang = kode_barang
        self.nama_barang = nama_barang
        self.id_kategori = id_kategori
        self.satuan = satuan
        self.harga_beli = harga_beli
        self.minimum_stok = minimum_stok
        self.status = status

    # ---------- Property ----------
    @property
    def id_barang(self):
        return self.__id_barang

    @property
    def kode_barang(self) -> str:
        return self.__kode_barang

    @kode_barang.setter
    def kode_barang(self, nilai: str) -> None:
        self.__kode_barang = validasi_kode_barang(nilai)

    @property
    def nama_barang(self) -> str:
        return self.__nama_barang

    @nama_barang.setter
    def nama_barang(self, nilai: str) -> None:
        self.__nama_barang = validasi_teks(nilai, "Nama barang", 100)

    @property
    def id_kategori(self):
        return self.__id_kategori

    @id_kategori.setter
    def id_kategori(self, nilai) -> None:
        if nilai is None:
            raise ValueError("Kategori wajib dipilih.")
        self.__id_kategori = nilai

    @property
    def satuan(self) -> str:
        return self.__satuan

    @satuan.setter
    def satuan(self, nilai: str) -> None:
        self.__satuan = validasi_teks(nilai, "Satuan", 20)

    @property
    def harga_beli(self) -> float:
        return self.__harga_beli

    @harga_beli.setter
    def harga_beli(self, nilai) -> None:
        self.__harga_beli = validasi_harga(nilai, "Harga beli")

    @property
    def minimum_stok(self) -> int:
        return self.__minimum_stok

    @minimum_stok.setter
    def minimum_stok(self, nilai) -> None:
        self.__minimum_stok = validasi_bilangan_bulat(nilai, "Minimum stok", 0)

    @property
    def status(self) -> str:
        return self.__status

    @status.setter
    def status(self, nilai: str) -> None:
        self.__status = validasi_pilihan(nilai, "Status", STATUS_VALID)

    @property
    def stok(self) -> int:
        """Hanya-baca. Stok HANYA berubah lewat tambah_stok() / kurangi_stok()."""
        return self.__stok

    @property
    def is_aktif(self) -> bool:
        return self.__status == "aktif"

    # ---------- Perilaku ----------
    def tambah_stok(self, jumlah) -> None:
        """Dipakai oleh transaksi Barang Masuk."""
        jumlah = validasi_bilangan_bulat(jumlah, "Jumlah", minimum=1)
        self.__pastikan_aktif()
        self.__stok += jumlah

    def kurangi_stok(self, jumlah) -> None:
        """Dipakai oleh transaksi Barang Keluar. Menolak jika stok kurang."""
        jumlah = validasi_bilangan_bulat(jumlah, "Jumlah", minimum=1)
        self.__pastikan_aktif()
        if jumlah > self.__stok:
            raise ValueError(
                f"Stok tidak mencukupi. Tersedia: {self.__stok}, diminta: {jumlah}."
            )
        self.__stok -= jumlah

    def is_stok_menipis(self) -> bool:
        return self.__stok <= self.__minimum_stok

    def __pastikan_aktif(self) -> None:
        if not self.is_aktif:
            raise ValueError("Barang nonaktif tidak dapat ditransaksikan.")

    @classmethod
    def dari_row(cls, row: dict) -> "Barang":
        """Membuat objek Barang dari satu baris hasil query database."""
        return cls(
            id_barang=row["id_barang"],
            kode_barang=row["kode_barang"],
            nama_barang=row["nama_barang"],
            id_kategori=row["id_kategori"],
            satuan=row["satuan"],
            harga_beli=row["harga_beli"],
            minimum_stok=row["minimum_stok"],
            stok=row["stok"],
            status=row["status"],
        )

    def __str__(self) -> str:
        return f"{self.__kode_barang} - {self.__nama_barang} (stok: {self.__stok} {self.__satuan})"