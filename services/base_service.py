"""Kelas dasar semua service + penanganan error database yang terpusat."""

import functools

from mysql.connector import Error

# Kode error MySQL yang sering terjadi -> pesan yang ramah untuk pengguna
PESAN_ERROR_DB = {
    1062: "Data sudah ada (kode, nama, atau username tidak boleh kembar).",
    1451: "Data masih dipakai oleh data lain, sehingga tidak bisa dihapus.",
    1452: "Data yang dirujuk tidak ditemukan.",
    3819: "Data tidak memenuhi aturan database (misalnya jumlah atau stok tidak valid).",
    4025: "Data tidak memenuhi aturan database (misalnya jumlah atau stok tidak valid).",
}


def tangani_error_db(fungsi):
    """Dekorator: mengubah error teknis MySQL menjadi pesan yang mudah dipahami.

    - Error yang disebabkan input pengguna (data kembar, data masih dipakai, ...) -> ValueError
    - Error teknis lain (koneksi putus, dll.)                                    -> RuntimeError
    """
    @functools.wraps(fungsi)
    def pembungkus(*args, **kwargs):
        try:
            return fungsi(*args, **kwargs)
        except Error as err:
            pesan = PESAN_ERROR_DB.get(err.errno)
            if pesan:
                raise ValueError(pesan) from err
            raise RuntimeError(f"Terjadi kesalahan database: {err}") from err
        except ConnectionError as err:
            raise RuntimeError(str(err)) from err
    return pembungkus


class BaseService:
    """Induk semua service: menyimpan koneksi database dan sesi login."""

    def __init__(self, db, auth) -> None:
        self._db = db
        self._auth = auth

    def _pastikan_akses(self, izin: str) -> None:
        """Hak akses DITEGAKKAN di sini, bukan hanya dengan menyembunyikan menu."""
        self._auth.pastikan_akses(izin)

    def _hitung(self, sql: str, params: tuple = ()) -> int:
        """Menjalankan SELECT COUNT(*) AS n ... dan mengembalikan angkanya."""
        return int(self._db.fetch_one(sql, params)["n"])

    def _pastikan_ada(self, tabel: str, kolom: str, nilai, nama: str) -> None:
        """Memastikan sebuah baris ada (nama tabel/kolom hanya dari kode kita sendiri)."""
        if self._hitung(f"SELECT COUNT(*) AS n FROM {tabel} WHERE {kolom} = %s", (nilai,)) == 0:
            raise ValueError(f"{nama} tidak ditemukan.")