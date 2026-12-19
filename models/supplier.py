"""Model Supplier."""

from utils.validators import validasi_pilihan, validasi_teks, validasi_telepon

STATUS_VALID = ("aktif", "nonaktif")


class Supplier:
    def __init__(self, id_supplier, nama_supplier, telepon="", alamat="", status="aktif"):
        self.__id_supplier = id_supplier
        self.nama_supplier = nama_supplier
        self.telepon = telepon
        self.alamat = alamat
        self.status = status

    @property
    def id_supplier(self):
        return self.__id_supplier

    @property
    def nama_supplier(self) -> str:
        return self.__nama_supplier

    @nama_supplier.setter
    def nama_supplier(self, nilai: str) -> None:
        self.__nama_supplier = validasi_teks(nilai, "Nama supplier", 100)

    @property
    def telepon(self) -> str:
        return self.__telepon

    @telepon.setter
    def telepon(self, nilai: str) -> None:
        self.__telepon = validasi_telepon(nilai)

    @property
    def alamat(self) -> str:
        return self.__alamat

    @alamat.setter
    def alamat(self, nilai: str) -> None:
        self.__alamat = validasi_teks(nilai, "Alamat", 255, wajib=False)

    @property
    def status(self) -> str:
        return self.__status

    @status.setter
    def status(self, nilai: str) -> None:
        self.__status = validasi_pilihan(nilai, "Status", STATUS_VALID)

    @property
    def is_aktif(self) -> bool:
        return self.__status == "aktif"

    @classmethod
    def dari_row(cls, row: dict) -> "Supplier":
        return cls(
            row["id_supplier"], row["nama_supplier"],
            row["telepon"] or "", row["alamat"] or "", row["status"],
        )

    def __str__(self) -> str:
        return self.__nama_supplier