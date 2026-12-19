"""Model Kategori barang."""

from utils.validators import validasi_teks


class Kategori:
    def __init__(self, id_kategori, nama_kategori):
        self.__id_kategori = id_kategori
        self.nama_kategori = nama_kategori

    @property
    def id_kategori(self):
        return self.__id_kategori

    @property
    def nama_kategori(self) -> str:
        return self.__nama_kategori

    @nama_kategori.setter
    def nama_kategori(self, nilai: str) -> None:
        self.__nama_kategori = validasi_teks(nilai, "Nama kategori", 50)

    @classmethod
    def dari_row(cls, row: dict) -> "Kategori":
        return cls(row["id_kategori"], row["nama_kategori"])

    def __str__(self) -> str:
        return self.__nama_kategori