"""Utilitas keamanan: hashing dan verifikasi password (tanpa library tambahan)."""

import hashlib
import hmac
import os

JUMLAH_ITERASI = 200_000
PANJANG_PASSWORD_MIN = 6


def validasi_password_baru(password: str) -> str:
    """Memastikan password baru memenuhi syarat minimal."""
    if not isinstance(password, str) or len(password) < PANJANG_PASSWORD_MIN:
        raise ValueError(f"Password minimal {PANJANG_PASSWORD_MIN} karakter.")
    return password


def hash_password(password: str) -> str:
    """Mengubah password menjadi hash. Format hasil: iterasi$salt$hash (hex)."""
    salt = os.urandom(16)  # salt acak -> password sama tetap menghasilkan hash berbeda
    hasil = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, JUMLAH_ITERASI)
    return f"{JUMLAH_ITERASI}${salt.hex()}${hasil.hex()}"


def verifikasi_password(password: str, hash_tersimpan: str) -> bool:
    """Mengecek apakah password cocok dengan hash yang tersimpan di database."""
    try:
        iterasi, salt_hex, hash_hex = hash_tersimpan.split("$")
        hasil = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterasi)
        )
    except (ValueError, AttributeError):
        return False
    return hmac.compare_digest(hasil.hex(), hash_hex)  # perbandingan aman