"""Lapisan database: koneksi dan eksekusi query ke MySQL."""

from typing import Any, Optional

import mysql.connector
from mysql.connector import Error


class Database:
    """Mengelola koneksi MySQL dan eksekusi query yang aman."""

    def __init__(self, config: dict) -> None:
        # Atribut private (encapsulation): tidak diakses langsung dari luar class
        self.__config = config
        self.__connection = None

    # ---------- Koneksi ----------
    def connect(self) -> None:
        """Membuka koneksi ke MySQL (jika belum terbuka)."""
        if self.is_connected():
            return
        try:
            self.__connection = mysql.connector.connect(**self.__config)
            # autocommit dimatikan agar kita bisa mengatur commit/rollback sendiri
            self.__connection.autocommit = False
        except Error as err:
            self.__connection = None
            raise ConnectionError(f"Gagal terhubung ke database: {err}") from err

    def is_connected(self) -> bool:
        return self.__connection is not None and self.__connection.is_connected()

    def close(self) -> None:
        """Menutup koneksi."""
        if self.is_connected():
            self.__connection.close()
        self.__connection = None

    # ---------- Query ----------
    def fetch_all(self, query: str, params: tuple = ()) -> list[dict[str, Any]]:
        """Menjalankan SELECT dan mengembalikan semua baris (list of dict)."""
        self.connect()
        cursor = self.__connection.cursor(dictionary=True)
        try:
            cursor.execute(query, params)   # params = parameterized query (anti SQL injection)
            return cursor.fetchall()
        finally:
            cursor.close()

    def fetch_one(self, query: str, params: tuple = ()) -> Optional[dict[str, Any]]:
        """Menjalankan SELECT dan mengembalikan satu baris (atau None)."""
        self.connect()
        cursor = self.__connection.cursor(dictionary=True)
        try:
            cursor.execute(query, params)
            return cursor.fetchone()
        finally:
            cursor.close()

    def execute(self, query: str, params: tuple = (), commit: bool = True) -> int:
        """Menjalankan INSERT/UPDATE/DELETE.

        commit=True  -> langsung disimpan (untuk operasi tunggal / CRUD biasa).
        commit=False -> ditahan dulu; panggil commit() atau rollback() sendiri
                        (dipakai untuk transaksi yang butuh konsistensi).
        Mengembalikan ID baris terakhir yang di-insert.
        """
        self.connect()
        cursor = self.__connection.cursor()
        try:
            cursor.execute(query, params)
            if commit:
                self.__connection.commit()
            return cursor.lastrowid
        except Error:
            self.__connection.rollback()
            raise
        finally:
            cursor.close()

    # ---------- Transaksi ----------
    def mulai_transaksi(self) -> None:
        """Menyiapkan koneksi untuk transaksi baru.

        Membuang transaksi lama yang mungkin menggantung (mis. bekas SELECT biasa),
        supaya data yang dibaca selanjutnya adalah data terbaru.
        """
        self.connect()
        self.__connection.rollback()
        
    def commit(self) -> None:
        if self.is_connected():
            self.__connection.commit()

    def rollback(self) -> None:
        if self.is_connected():
            self.__connection.rollback()