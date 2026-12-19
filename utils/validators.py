"""Fungsi validasi input yang dipakai bersama oleh semua model."""

import math
import re
from typing import Iterable


def validasi_teks(nilai, nama_field: str, maks: int = 100, wajib: bool = True) -> str:
    """Membersihkan spasi berlebih dan memastikan teks tidak kosong / tidak terlalu panjang."""
    teks = "" if nilai is None else str(nilai).strip()
    if not teks:
        if wajib:
            raise ValueError(f"{nama_field} wajib diisi.")
        return ""
    if len(teks) > maks:
        raise ValueError(f"{nama_field} maksimal {maks} karakter.")
    return teks


def validasi_bilangan_bulat(nilai, nama_field: str, minimum: int = 0) -> int:
    """Memastikan nilai adalah bilangan bulat >= minimum."""
    try:
        if isinstance(nilai, bool):
            raise ValueError
        if isinstance(nilai, float) and not nilai.is_integer():
            raise ValueError
        angka = int(nilai)
    except (TypeError, ValueError):
        raise ValueError(f"{nama_field} harus berupa bilangan bulat.") from None
    if angka < minimum:
        raise ValueError(f"{nama_field} tidak boleh kurang dari {minimum}.")
    return angka


def validasi_harga(nilai, nama_field: str = "Harga", minimum: float = 0.0) -> float:
    """Memastikan nilai adalah angka valid >= minimum (dibulatkan 2 desimal)."""
    try:
        angka = float(nilai)
    except (TypeError, ValueError):
        raise ValueError(f"{nama_field} harus berupa angka.") from None
    if not math.isfinite(angka):
        raise ValueError(f"{nama_field} harus berupa angka.")
    if angka < minimum:
        raise ValueError(f"{nama_field} tidak boleh kurang dari {minimum:g}.")
    return round(angka, 2)


def validasi_pilihan(nilai, nama_field: str, pilihan: Iterable[str]) -> str:
    """Memastikan nilai termasuk dalam daftar pilihan yang diizinkan."""
    pilihan = tuple(pilihan)
    if nilai not in pilihan:
        raise ValueError(f"{nama_field} harus salah satu dari: {', '.join(pilihan)}.")
    return nilai


def validasi_username(nilai) -> str:
    """Username: 4-50 karakter, hanya huruf/angka/underscore, disimpan huruf kecil."""
    teks = validasi_teks(nilai, "Username", 50)
    if not re.fullmatch(r"[A-Za-z0-9_]{4,50}", teks):
        raise ValueError("Username 4-50 karakter, hanya huruf, angka, dan underscore.")
    return teks.lower()


def validasi_kode_barang(nilai) -> str:
    """Kode barang: huruf/angka/strip, maks 20 karakter, disimpan huruf besar."""
    teks = validasi_teks(nilai, "Kode barang", 20).upper()
    if not re.fullmatch(r"[A-Z0-9\-]+", teks):
        raise ValueError("Kode barang hanya boleh berisi huruf, angka, dan tanda strip (-).")
    return teks


def validasi_telepon(nilai, nama_field: str = "Nomor telepon") -> str:
    """Nomor telepon (opsional): angka, boleh diawali + serta mengandung spasi/strip."""
    teks = validasi_teks(nilai, nama_field, 20, wajib=False)
    if teks and not re.fullmatch(r"\+?[0-9][0-9\- ]{6,18}", teks):
        raise ValueError(f"{nama_field} tidak valid (contoh: 0812-3456-7890).")
    return teks