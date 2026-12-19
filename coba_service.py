from config import DB_CONFIG
from database.connection import Database
from services.auth_service import AuthService
from services.barang_service import BarangService
from services.transaksi_service import TransaksiService

db = Database(DB_CONFIG)
auth = AuthService(db)
print(auth.login("admin", "admin123"))

barang = BarangService(db, auth)
transaksi = TransaksiService(db, auth)

telur = barang.daftar("TLR-001")[0]
print("Sebelum:", telur["nama_barang"], telur["stok"])

transaksi.catat_barang_masuk(telur["id_barang"], 1, 10, "Restock uji coba")
print("Sesudah:", barang.ambil(telur["id_barang"]))

try:
    transaksi.catat_barang_keluar(telur["id_barang"], 999, "Terjual")
except ValueError as e:
    print("Ditolak:", e)

auth.logout()
try:
    barang.daftar()
except PermissionError as e:
    print("Setelah logout:", e)
db.close()