"""Membuat tabel dan mengisi data awal database inventory_warung.

Cara pakai (dari folder utama proyek, venv aktif):
    python -m database.setup_database            # buat tabel + data awal (aman diulang)
    python -m database.setup_database --reset    # HAPUS semua tabel lalu buat ulang
"""

import argparse
from datetime import datetime, timedelta
from pathlib import Path

from mysql.connector import Error

from config import DB_CONFIG
from database.connection import Database
from utils.security import hash_password

FOLDER = Path(__file__).parent

# Urutan hapus: tabel "anak" (yang punya foreign key) dulu, baru tabel "induk"
URUTAN_HAPUS = ("barang_keluar", "barang_masuk", "barang", "supplier", "kategori", "users")

# ---------- Data awal ----------
PENGGUNA_AWAL = [
    # (username, password, nama lengkap, role)
    ("admin", "admin123", "Administrator", "admin"),
    ("petugas", "petugas123", "Petugas Warung", "petugas"),
]
KATEGORI_AWAL = ("Beras", "Minyak Goreng", "Gula & Tepung", "Telur", "Mi Instan", "Minuman")
SUPPLIER_AWAL = [
    # (nama, telepon, alamat)
    ("UD Sumber Makmur", "0812-3456-7890", "Jl. Pasar Lama No. 12, Bontang"),
    ("CV Tani Jaya", "0821-1111-2222", "Jl. Gudang Raya No. 5, Samarinda"),
    ("Toko Grosir Berkah", "0852-9876-5432", "Jl. Ahmad Yani No. 88, Bontang"),
]
BARANG_AWAL = [
    # (kode, nama, kategori, satuan, harga_beli, minimum_stok, jumlah_masuk, jumlah_keluar)
    ("BRS-001", "Beras Premium 5 kg", "Beras", "karung", 68000, 5, 30, 6),
    ("BRS-002", "Beras Medium 25 kg", "Beras", "karung", 285000, 3, 10, 2),
    ("MYK-001", "Minyak Goreng 1 L", "Minyak Goreng", "botol", 17500, 12, 48, 20),
    ("MYK-002", "Minyak Goreng 2 L", "Minyak Goreng", "botol", 34000, 6, 24, 18),
    ("GLA-001", "Gula Pasir 1 kg", "Gula & Tepung", "kg", 15500, 10, 40, 12),
    ("TLR-001", "Telur Ayam 1 kg", "Telur", "kg", 28000, 10, 25, 17),
    ("MIE-001", "Mi Instan Goreng", "Mi Instan", "bungkus", 2800, 40, 200, 90),
    ("MNM-001", "Air Mineral 600 ml", "Minuman", "botol", 2500, 24, 120, 40),
]


def baca_perintah_sql(path: Path) -> list[str]:
    """Membaca file .sql dan memecahnya menjadi perintah-perintah terpisah."""
    teks = path.read_text(encoding="utf-8")
    baris = [b for b in teks.splitlines() if not b.strip().startswith("--")]
    return [perintah.strip() for perintah in "\n".join(baris).split(";") if perintah.strip()]


def buat_tabel(db: Database) -> None:
    for perintah in baca_perintah_sql(FOLDER / "schema.sql"):
        db.execute(perintah)


def hapus_semua_tabel(db: Database) -> None:
    for tabel in URUTAN_HAPUS:
        db.execute(f"DROP TABLE IF EXISTS {tabel}")


def isi_data_awal(db: Database) -> None:
    """Mengisi data contoh. Dilewati jika tabel users sudah berisi."""
    if db.fetch_one("SELECT COUNT(*) AS n FROM users")["n"] > 0:
        print("ℹ️  Data awal dilewati (database sudah berisi data).")
        return

    sekarang = datetime.now()
    db.mulai_transaksi()
    try:
        # 1. Pengguna (password disimpan dalam bentuk HASH)
        id_user = {}
        for username, password, nama, role in PENGGUNA_AWAL:
            id_user[username] = db.execute(
                "INSERT INTO users (username, password_hash, nama_lengkap, role) "
                "VALUES (%s, %s, %s, %s)",
                (username, hash_password(password), nama, role), commit=False)

        # 2. Kategori
        id_kategori = {
            nama: db.execute("INSERT INTO kategori (nama_kategori) VALUES (%s)", (nama,), commit=False)
            for nama in KATEGORI_AWAL
        }

        # 3. Supplier
        id_supplier = [
            db.execute("INSERT INTO supplier (nama_supplier, telepon, alamat) VALUES (%s, %s, %s)",
                       data, commit=False)
            for data in SUPPLIER_AWAL
        ]

        # 4. Barang + riwayat. Stok awal = total masuk - total keluar,
        #    sehingga data awal juga konsisten dengan aturan "stok hanya berubah lewat transaksi".
        for i, (kode, nama, kategori, satuan, harga, minimum, masuk, keluar) in enumerate(BARANG_AWAL):
            id_barang = db.execute(
                "INSERT INTO barang (kode_barang, nama_barang, id_kategori, satuan, "
                "harga_beli, stok, minimum_stok) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (kode, nama, id_kategori[kategori], satuan, harga, masuk - keluar, minimum),
                commit=False)
            db.execute(
                "INSERT INTO barang_masuk (tanggal, id_barang, id_supplier, id_user, jumlah, keterangan) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (sekarang - timedelta(days=10), id_barang, id_supplier[i % len(id_supplier)],
                 id_user["admin"], masuk, "Stok awal"), commit=False)
            if keluar > 0:
                db.execute(
                    "INSERT INTO barang_keluar (tanggal, id_barang, id_user, jumlah, keterangan) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (sekarang - timedelta(days=3), id_barang, id_user["petugas"], keluar, "Terjual"),
                    commit=False)
        db.commit()
        print("✅ Data awal berhasil diisi.")
    except Exception:
        db.rollback()   # gagal di tengah jalan -> tidak ada data setengah jadi
        raise


def tampilkan_ringkasan(db: Database) -> None:
    print("\n📊 Isi database saat ini:")
    for tabel in ("users", "kategori", "supplier", "barang", "barang_masuk", "barang_keluar"):
        jumlah = db.fetch_one(f"SELECT COUNT(*) AS n FROM {tabel}")["n"]
        print(f"   {tabel:<14}: {jumlah} baris")


def main() -> None:
    parser = argparse.ArgumentParser(description="Setup database inventory_warung")
    parser.add_argument("--reset", action="store_true",
                        help="hapus semua tabel lalu buat ulang (DATA HILANG)")
    args = parser.parse_args()

    db = Database(DB_CONFIG)
    try:
        db.connect()
        if args.reset:
            jawaban = input("⚠️  Semua tabel dan datanya akan DIHAPUS. Ketik YA untuk lanjut: ")
            if jawaban.strip() != "YA":
                print("Dibatalkan.")
                return
            hapus_semua_tabel(db)
            print("🗑️  Semua tabel dihapus.")
        buat_tabel(db)
        print("✅ Tabel siap digunakan.")
        isi_data_awal(db)
        tampilkan_ringkasan(db)
    except (ConnectionError, Error) as err:
        print(f"❌ {err}")
    finally:
        db.close()


if __name__ == "__main__":
    main()