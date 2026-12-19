"""Model transaksi: Transaksi (abstract) -> BarangMasuk dan BarangKeluar."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Callable

from models.barang import Barang
from utils.validators import validasi_bilangan_bulat, validasi_teks


class Transaksi(ABC):
    """Class dasar abstrak untuk semua transaksi stok."""

    JENIS = ""                  # diisi subclass: "masuk" / "keluar"
    KETERANGAN_WAJIB = False    # subclass boleh mengubah aturan ini

    def __init__(self, id_transaksi, id_barang, id_user, jumlah, keterangan="", tanggal=None):
        if id_barang is None:
            raise ValueError("Barang wajib dipilih.")
        if id_user is None:
            raise ValueError("Pengguna pencatat transaksi tidak boleh kosong.")
        self.__id_transaksi = id_transaksi          # None = belum disimpan
        self.__id_barang = id_barang
        self.__id_user = id_user
        self.__jumlah = validasi_bilangan_bulat(jumlah, "Jumlah", minimum=1)
        self.__keterangan = validasi_teks(
            keterangan, "Keterangan", 255, wajib=self.KETERANGAN_WAJIB
        )
        self.__tanggal = tanggal or datetime.now()

    # ---------- Property (hanya-baca: transaksi yang sudah dicatat tidak diubah) ----------
    @property
    def id_transaksi(self):
        return self.__id_transaksi

    @property
    def id_barang(self):
        return self.__id_barang

    @property
    def id_user(self):
        return self.__id_user

    @property
    def jumlah(self) -> int:
        return self.__jumlah

    @property
    def keterangan(self) -> str:
        return self.__keterangan

    @property
    def tanggal(self) -> datetime:
        return self.__tanggal

    @property
    def jenis(self) -> str:
        return self.JENIS

    # ---------- Method abstrak ----------
    @abstractmethod
    def proses_transaksi(self, db) -> bool:
        """Mencatat transaksi ke database DAN memperbarui stok secara konsisten."""

    # ---------- Alat bantu untuk subclass (protected: satu underscore) ----------
    def _tetapkan_id(self, id_baru) -> None:
        self.__id_transaksi = id_baru

    @staticmethod
    def _ambil_barang_terkunci(db, id_barang) -> Barang:
        """Membaca barang + MENGUNCI barisnya (FOR UPDATE) sampai commit/rollback.

        Pengunci mencegah dua transaksi memakai stok yang sama secara bersamaan.
        """
        row = db.fetch_one(
            "SELECT * FROM barang WHERE id_barang = %s FOR UPDATE", (id_barang,)
        )
        if row is None:
            raise ValueError("Barang tidak ditemukan.")
        return Barang.dari_row(row)

    def _jalankan_atomik(self, db, ubah_stok: Callable[[Barang], None],
                         sql_catat: str, params_catat: tuple) -> bool:
        """Kerangka transaksi database: semua langkah berhasil, atau tidak sama sekali.

        1. kunci & baca barang  2. ubah stok di objek (aturan bisnis ada di Barang)
        3. simpan catatan transaksi  4. simpan stok baru  5. COMMIT
        Jika ada langkah yang gagal -> ROLLBACK, lalu error diteruskan ke pemanggil.
        """
        db.mulai_transaksi()
        try:
            barang = self._ambil_barang_terkunci(db, self.id_barang)
            ubah_stok(barang)  # bisa melempar ValueError (stok kurang, barang nonaktif, ...)
            id_baru = db.execute(sql_catat, params_catat, commit=False)
            db.execute(
                "UPDATE barang SET stok = %s WHERE id_barang = %s",
                (barang.stok, self.id_barang),
                commit=False,
            )
            db.commit()
        except Exception:
            db.rollback()
            raise
        self._tetapkan_id(id_baru)
        return True

    def __str__(self) -> str:
        return f"{self.JENIS.capitalize()} #{self.id_transaksi}: barang {self.id_barang} x {self.jumlah}"


class BarangMasuk(Transaksi):
    """Barang datang dari supplier -> stok BERTAMBAH."""

    JENIS = "masuk"

    def __init__(self, id_transaksi, id_barang, id_supplier, id_user, jumlah,
                 keterangan="", tanggal=None):
        super().__init__(id_transaksi, id_barang, id_user, jumlah, keterangan, tanggal)
        if id_supplier is None:
            raise ValueError("Supplier wajib dipilih.")
        self.__id_supplier = id_supplier

    @property
    def id_supplier(self):
        return self.__id_supplier

    def proses_transaksi(self, db) -> bool:
        def tambah(barang: Barang) -> None:
            barang.tambah_stok(self.jumlah)

        sql = ("INSERT INTO barang_masuk "
               "(tanggal, id_barang, id_supplier, id_user, jumlah, keterangan) "
               "VALUES (%s, %s, %s, %s, %s, %s)")
        params = (self.tanggal, self.id_barang, self.__id_supplier,
                  self.id_user, self.jumlah, self.keterangan)
        return self._jalankan_atomik(db, tambah, sql, params)


class BarangKeluar(Transaksi):
    """Barang keluar (terjual/terpakai/rusak) -> stok BERKURANG; ditolak jika stok kurang."""

    JENIS = "keluar"
    KETERANGAN_WAJIB = True   # barang keluar harus ada alasannya

    def proses_transaksi(self, db) -> bool:
        def kurangi(barang: Barang) -> None:
            barang.kurangi_stok(self.jumlah)  # melempar ValueError jika stok tidak cukup

        sql = ("INSERT INTO barang_keluar "
               "(tanggal, id_barang, id_user, jumlah, keterangan) "
               "VALUES (%s, %s, %s, %s, %s)")
        params = (self.tanggal, self.id_barang, self.id_user, self.jumlah, self.keterangan)
        return self._jalankan_atomik(db, kurangi, sql, params)