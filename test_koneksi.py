"""Uji koneksi Python -> MySQL."""

from config import DB_CONFIG
from database.connection import Database


def main() -> None:
    db = Database(DB_CONFIG)
    try:
        db.connect()
        versi = db.fetch_one("SELECT VERSION() AS versi")
        nama_db = db.fetch_one("SELECT DATABASE() AS nama")
        print("✅ Koneksi berhasil!")
        print(f"   Versi MySQL : {versi['versi']}")
        print(f"   Database    : {nama_db['nama']}")
    except ConnectionError as err:
        print(f"❌ {err}")
    finally:
        db.close()


if __name__ == "__main__":
    main()