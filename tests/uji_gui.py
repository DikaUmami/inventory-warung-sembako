"""Uji end-to-end GUI: menjalankan aplikasi sungguhan dan "mengetik" lewat kode.

Cara pakai (MySQL menyala, data awal sudah diisi, venv aktif, dari folder utama proyek):
    python -m tests.uji_gui                 # uji biasa
    python -m tests.uji_gui cuplikan        # + simpan screenshot (butuh ImageMagick `import`, khusus Linux)

Yang diperiksa: login/logout/ganti password, semua halaman (CRUD, transaksi, laporan + ekspor CSV),
hak akses Petugas, dan TATA LETAK: tidak ada widget yang keluar dari jendela pada ukuran layar ini.
Semua data uji memakai awalan UJI / uji_ dan dibersihkan di awal serta akhir.
"""

import csv
import os
import subprocess
import sys
import tempfile
import time
import traceback
from tkinter import filedialog, messagebox

PESAN: list = []          # semua kotak pesan ditangkap di sini (tidak ada yang benar-benar tampil)
messagebox.showinfo = lambda judul, pesan, **k: PESAN.append(("info", str(pesan)))
messagebox.showwarning = lambda judul, pesan, **k: PESAN.append(("peringatan", str(pesan)))
messagebox.showerror = lambda judul, pesan, **k: PESAN.append(("galat", str(pesan)))
messagebox.askyesno = lambda *a, **k: True

from services.auth_service import AuthService          # noqa: E402  (impor setelah patch messagebox)
from views.aplikasi import Aplikasi                    # noqa: E402
from views.form import DialogForm                      # noqa: E402

HASIL: list = []
AWALAN_CUPLIKAN = sys.argv[1] if len(sys.argv) > 1 else None


def cek(kondisi, keterangan: str) -> None:
    HASIL.append((bool(kondisi), keterangan))
    print(("  OK     " if kondisi else "  GAGAL  ") + keterangan)


def tunggu(app, kali: int = 3) -> None:
    for _ in range(kali):
        app.update_idletasks()
        app.update()
        time.sleep(0.04)


def cuplikan(app, nama: str) -> None:
    if not AWALAN_CUPLIKAN:
        return
    tunggu(app, 4)
    subprocess.run(["import", "-window", "root", f"/tmp/{AWALAN_CUPLIKAN}_{nama}.png"], check=False)


def dialog_terbuka(app):
    daftar = [w for w in app.winfo_children() if isinstance(w, DialogForm)]
    return daftar[-1] if daftar else None


def kirim_form(app, **nilai):
    """Mengisi dialog yang sedang terbuka lalu menekan Simpan. Mengembalikan dialognya."""
    dialog = dialog_terbuka(app)
    for kunci, isi in nilai.items():
        dialog.variabel[kunci].set(isi)
    dialog._simpan()
    tunggu(app)
    return dialog


def pilih_baris(app, view, kunci: str, nilai) -> bool:
    for i, baris in enumerate(view.tabel._baris):
        if baris.get(kunci) == nilai:
            view.tabel.tree.selection_set(str(i))
            tunggu(app)
            return True
    return False


def ada_baris(view, kunci: str, nilai) -> bool:
    return any(b.get(kunci) == nilai for b in view.tabel._baris)


def pesan_terakhir() -> str:
    return PESAN[-1][1] if PESAN else ""


def bersihkan(db) -> None:
    db.mulai_transaksi()
    for tabel in ("barang_masuk", "barang_keluar"):
        db.execute(f"DELETE FROM {tabel} WHERE id_barang IN (SELECT id_barang FROM barang WHERE kode_barang LIKE %s) "
                   "OR id_user IN (SELECT id_user FROM users WHERE username LIKE %s)",
                   ("UJI-%", "uji_%"), commit=False)
    db.execute("DELETE FROM barang WHERE kode_barang LIKE %s", ("UJI-%",), commit=False)
    db.execute("DELETE FROM supplier WHERE nama_supplier LIKE %s", ("UJI %",), commit=False)
    db.execute("DELETE FROM kategori WHERE nama_kategori LIKE %s", ("UJI %",), commit=False)
    db.execute("DELETE FROM users WHERE username LIKE %s", ("uji_%",), commit=False)
    db.commit()


def cek_tata_letak(app, utama, kunci: str) -> None:
    """Halaman harus muat di jendela: tidak ada widget yang melewati tepi kanan/bawah."""
    tunggu(app)
    view = utama._views[kunci]
    masalah = []
    if view.winfo_reqheight() > utama.wadah.winfo_height() + 1:
        masalah.append(f"tinggi dibutuhkan {view.winfo_reqheight()} > tersedia {utama.wadah.winfo_height()}")
    kanan_maks = app.winfo_rootx() + app.winfo_width()
    bawah_maks = app.winfo_rooty() + app.winfo_height()

    def telusur(induk):
        for anak in induk.winfo_children():
            if anak.winfo_ismapped() and anak.winfo_class() != "Toplevel":
                lewat_kanan = anak.winfo_rootx() + anak.winfo_width() - kanan_maks
                lewat_bawah = anak.winfo_rooty() + anak.winfo_height() - bawah_maks
                if lewat_kanan > 1 or lewat_bawah > 1:
                    masalah.append(f"{anak.winfo_class()} melewati tepi (kanan {lewat_kanan}px, bawah {lewat_bawah}px)")
            telusur(anak)
    telusur(view)
    cek(not masalah, f"tata letak '{kunci}' muat di jendela {app.winfo_width()}x{app.winfo_height()}"
        + (f" -> {masalah[:2]}" if masalah else ""))


def bagian(nama: str, fungsi, *args) -> None:
    print(f"\n[{nama}]")
    try:
        fungsi(*args)
    except Exception:                                   # satu bagian gagal tidak menghentikan bagian lain
        cek(False, f"{nama}: error tak terduga")
        traceback.print_exc()


# ======================================================================================
def uji_login_dan_tata_letak(app):
    login = app._halaman
    login.var_user.set("admin"); login.var_pass.set("salah"); login._masuk()
    cek("salah" in login.label_error.cget("text"), "login salah menampilkan pesan di formulir")
    cuplikan(app, "01_login_gagal")
    login.var_user.set("admin"); login.var_pass.set("admin123"); login._masuk()
    tunggu(app)
    utama = app._halaman
    cek(len(utama._menu) == 8, "Admin melihat 8 menu")
    for kunci in list(utama._menu):
        utama.tampilkan(kunci)
        cek_tata_letak(app, utama, kunci)
        cuplikan(app, f"02_halaman_{kunci}")
    utama.tampilkan("dashboard")


def uji_kategori(app, utama):
    utama.tampilkan("kategori"); v = utama._views["kategori"]
    v._tambah(None); kirim_form(app, nama_kategori="UJI Kategori")
    cek(ada_baris(v, "nama_kategori", "UJI Kategori"), "kategori: tambah muncul di tabel")
    v._tambah(None); d = kirim_form(app, nama_kategori="UJI Kategori")
    cek(d.winfo_exists() and "sudah ada" in d.label_error.cget("text"), "kategori: nama kembar ditolak (dialog tetap terbuka)")
    d.destroy()
    pilih_baris(app, v, "nama_kategori", "UJI Kategori"); v._ubah(v.tabel.terpilih())
    kirim_form(app, nama_kategori="UJI Kategori Baru")
    cek(ada_baris(v, "nama_kategori", "UJI Kategori Baru"), "kategori: ubah nama")
    utama.var_cari.set("uji kategori baru"); tunggu(app)
    cek(len(v.tabel._baris) == 1, "kategori: pencarian di header menyaring tabel")
    utama.var_cari.set(""); tunggu(app)


def uji_supplier(app, utama):
    utama.tampilkan("supplier"); v = utama._views["supplier"]
    v._tambah(None); kirim_form(app, nama_supplier="UJI Supplier", telepon="0812-1111-2222", alamat="Bontang")
    cek(ada_baris(v, "nama_supplier", "UJI Supplier"), "supplier: tambah")
    v._tambah(None); d = kirim_form(app, nama_supplier="UJI Lain", telepon="abc")
    cek(d.winfo_exists() and "tidak valid" in d.label_error.cget("text"), "supplier: telepon tidak valid ditolak")
    d.destroy()
    pilih_baris(app, v, "nama_supplier", "UJI Supplier"); v._ubah(v.tabel.terpilih())
    kirim_form(app, alamat="Samarinda")
    pilih_baris(app, v, "nama_supplier", "UJI Supplier")
    cek(v.tabel.terpilih()["alamat"] == "Samarinda", "supplier: ubah alamat")
    v._ubah_status(v.tabel.terpilih()); tunggu(app)
    pilih_baris(app, v, "nama_supplier", "UJI Supplier")
    cek(v.tabel.terpilih()["status_teks"] == "Nonaktif", "supplier: nonaktifkan")
    v._ubah_status(v.tabel.terpilih()); tunggu(app)
    pilih_baris(app, v, "nama_supplier", "UJI Supplier")
    cek(v.tabel.terpilih()["status_teks"] == "Aktif", "supplier: aktifkan kembali")


def uji_barang(app, utama):
    utama.tampilkan("barang"); v = utama._views["barang"]
    v._tambah(None)
    cuplikan(app, "03a_form_barang")
    kirim_form(app, kode_barang="uji-001", nama_barang="Barang Uji GUI", id_kategori="UJI Kategori Baru",
               satuan="pcs", harga_beli="68.000", minimum_stok="5")
    cek(ada_baris(v, "kode_barang", "UJI-001"), "barang: tambah (kode otomatis huruf besar)")
    pilih_baris(app, v, "kode_barang", "UJI-001")
    baris = v.tabel.terpilih()
    cek(int(baris["harga_beli"]) == 68000 and baris["stok"] == 0 and baris["kondisi"] == "Habis",
        "barang: harga '68.000' terbaca 68000, stok awal 0, kondisi Habis")
    v._tambah(None); d = kirim_form(app, kode_barang="UJI-002", nama_barang="X", id_kategori="UJI Kategori Baru",
                                    satuan="pcs", harga_beli="murah", minimum_stok="5")
    cek(d.winfo_exists() and "angka" in d.label_error.cget("text"), "barang: harga bukan angka ditolak")
    d.destroy()
    v._ubah(v.tabel.terpilih()); kirim_form(app, nama_barang="Barang Uji GUI Baru")
    cek(ada_baris(v, "nama_barang", "Barang Uji GUI Baru"), "barang: ubah nama")
    v.var_menipis.set(True); v.muat_ulang(); tunggu(app)
    cek(ada_baris(v, "kode_barang", "UJI-001") and all(b["stok"] <= b["minimum_stok"] for b in v.tabel._baris),
        "barang: filter 'hanya stok menipis'")
    v.var_menipis.set(False)
    v.var_kategori.set("UJI Kategori Baru"); v.muat_ulang(); tunggu(app)
    cek(len(v.tabel._baris) == 1, "barang: filter kategori")
    v.var_kategori.set("Semua kategori"); v.muat_ulang()
    utama.var_cari.set("uji-001"); tunggu(app)
    cek(len(v.tabel._baris) == 1, "barang: pencarian di header")
    utama.var_cari.set(""); tunggu(app)
    pilih_baris(app, v, "kode_barang", "UJI-001")
    cuplikan(app, "03_barang_terpilih")
    v._ubah_status(v.tabel.terpilih()); tunggu(app)
    pilih_baris(app, v, "kode_barang", "UJI-001")
    cek(v.tabel.terpilih()["status_teks"] == "Nonaktif", "barang: nonaktifkan")
    v._ubah_status(v.tabel.terpilih()); tunggu(app)


def uji_transaksi(app, utama):
    utama.tampilkan("masuk"); v = utama._views["masuk"]
    barang = next(k for k in v._peta_barang if k.startswith("UJI-001"))
    v.var_barang.set(barang); v.var_supplier.set("UJI Supplier"); v.var_jumlah.set("abc"); v._simpan()
    cek("bilangan bulat" in v.label_hasil.cget("text"), "masuk: jumlah 'abc' ditolak")
    v.var_supplier.set(""); v.var_jumlah.set("10"); v._simpan()
    cek("supplier" in v.label_hasil.cget("text").lower(), "masuk: supplier wajib dipilih")
    v.var_supplier.set("UJI Supplier"); v.var_jumlah.set("10"); v.var_ket.set("Restock uji"); v._simpan(); tunggu(app)
    cek("Stok sekarang 10" in v.label_hasil.cget("text"), "masuk: +10 tersimpan, pesan menampilkan stok baru")
    cek(any(b["kode_barang"] == "UJI-001" for b in v.tabel._baris), "masuk: riwayat memuat transaksi baru")
    cuplikan(app, "04_masuk_sukses")

    utama.tampilkan("keluar"); k = utama._views["keluar"]
    k.var_barang.set(next(x for x in k._peta_barang if x.startswith("UJI-001")))
    k.var_jumlah.set("99"); tunggu(app)
    cek("melebihi" in k.label_stok.cget("text"), "keluar: peringatan langsung saat jumlah melebihi stok")
    k.var_ket.set("Terjual"); k._simpan()
    cek("Stok tidak mencukupi" in k.label_hasil.cget("text"), "keluar: stok kurang ditolak oleh service")
    k.var_jumlah.set("4"); k.var_ket.set(""); k._simpan()
    cek("wajib" in k.label_hasil.cget("text").lower(), "keluar: keterangan wajib")
    k.var_alasan.set("Terjual"); k._saat_pilih_alasan()
    cek(k.var_ket.get() == "Terjual", "keluar: alasan umum mengisi keterangan")
    k._simpan(); tunggu(app)
    cek("Stok sekarang 6" in k.label_hasil.cget("text"), "keluar: -4 tersimpan, stok 6")
    cuplikan(app, "05_keluar_sukses")
    utama.var_cari.set("uji-001"); tunggu(app)
    cek(k.tabel._baris and all(b["kode_barang"] == "UJI-001" for b in k.tabel._baris), "keluar: pencarian riwayat")
    utama.var_cari.set("")
    k.filter.var_dari.set("01-01-2000"); k.filter.var_sampai.set("02-01-2000"); k.filter._terapkan(); tunggu(app)
    cek(len(k.tabel._baris) == 0, "keluar: filter periode lama -> kosong")
    k.filter.var_dari.set("xx"); k.filter._terapkan()
    cek("dd-mm-yyyy" in k.filter.label_error.cget("text"), "keluar: format tanggal salah ditolak")
    k.filter._pintas(None); tunggu(app)
    cek(any(b["kode_barang"] == "UJI-001" for b in k.tabel._baris), "keluar: tombol 'Semua' menampilkan lagi")

    utama.tampilkan("barang"); b = utama._views["barang"]
    pilih_baris(app, b, "kode_barang", "UJI-001")
    n = len(PESAN); b._hapus(b.tabel.terpilih())
    cek(len(PESAN) > n and "Nonaktifkan" in pesan_terakhir(), "barang: yang punya riwayat tidak bisa dihapus")


def uji_pengguna(app, utama):
    utama.tampilkan("pengguna"); v = utama._views["pengguna"]
    v._tambah(None)
    kirim_form(app, username="uji_gui", nama_lengkap="Uji GUI", password="rahasia1", role="Petugas")
    cek(ada_baris(v, "username", "uji_gui"), "pengguna: tambah akun")
    pilih_baris(app, v, "username", "uji_gui"); v._ubah(v.tabel.terpilih()); kirim_form(app, nama_lengkap="Uji GUI Dua")
    cek(ada_baris(v, "nama_lengkap", "Uji GUI Dua"), "pengguna: ubah nama")
    pilih_baris(app, v, "username", "uji_gui"); v._reset_password(v.tabel.terpilih())
    d = kirim_form(app, baru="baru1234", ulang="beda")
    cek(d.winfo_exists() and "tidak sama" in d.label_error.cget("text"), "pengguna: konfirmasi password harus sama")
    kirim_form(app, baru="baru1234", ulang="baru1234")
    cek(AuthService(app.db).login("uji_gui", "baru1234") is not None, "pengguna: reset password berlaku")
    pilih_baris(app, v, "username", "uji_gui"); v._ubah_status(v.tabel.terpilih()); tunggu(app)
    try:
        AuthService(app.db).login("uji_gui", "baru1234"); ditolak = False
    except ValueError:
        ditolak = True
    cek(ditolak, "pengguna: akun nonaktif tidak bisa login")
    pilih_baris(app, v, "username", "uji_gui"); v._hapus(v.tabel.terpilih()); tunggu(app)
    cek(not ada_baris(v, "username", "uji_gui"), "pengguna: hapus akun tanpa riwayat")
    pilih_baris(app, v, "username", "admin"); n = len(PESAN); v._hapus(v.tabel.terpilih())
    cek(len(PESAN) > n and "akun Anda sendiri" in pesan_terakhir(), "pengguna: Admin tidak bisa menghapus akunnya sendiri")


def uji_laporan(app, utama):
    utama.tampilkan("laporan"); v = utama._views["laporan"]
    cek(len(v._baris_semua) > 0, "laporan stok: terisi")
    with tempfile.TemporaryDirectory() as folder:
        for mode, kolom_awal in (("stok", "Kode"), ("masuk", "Tanggal"), ("keluar", "Tanggal")):
            v._ganti_mode(mode); tunggu(app)
            cuplikan(app, f"06_laporan_{mode}")
            jalur = os.path.join(folder, f"{mode}.csv")
            filedialog.asksaveasfilename = lambda **k: jalur
            v._ekspor()
            with open(jalur, newline="", encoding="utf-8-sig") as f:
                isi = list(csv.reader(f, delimiter=";"))
            cek(isi[0][0] == kolom_awal and len(isi) - 1 == len(v._baris_tampil) > 0,
                f"laporan {mode}: ekspor CSV ({len(isi) - 1} baris)")
    v._ganti_mode("stok"); v.var_menipis.set(True); v._muat(); tunggu(app)
    cek(all(b["status_stok"] == "Menipis" for b in v._baris_tampil), "laporan stok: filter stok menipis")
    v.var_menipis.set(False); v._muat()


def uji_dashboard_dan_dialog_password(app, utama):
    utama.tampilkan("dashboard"); tunggu(app)
    d = utama._views["dashboard"]
    cek(int(d.kartu_jenis._angka.cget("text").replace(".", "")) >= 9, "dashboard: jumlah jenis barang bertambah (termasuk barang uji)")
    utama._ganti_password()
    dialog = [w for w in app.winfo_children() if w.winfo_class() == "Toplevel"][0]
    dialog.var_lama.set("admin123"); dialog.var_baru.set("abcdef"); dialog.var_ulang.set("abcxyz"); dialog._simpan()
    cek("tidak sama" in dialog.label_error.cget("text"), "ganti password: konfirmasi harus sama")
    dialog.var_ulang.set("abcdef"); dialog.var_lama.set("salah"); dialog._simpan()
    cek("lama salah" in dialog.label_error.cget("text"), "ganti password: password lama salah ditolak")
    dialog.var_lama.set("admin123"); dialog.var_baru.set("admin123"); dialog.var_ulang.set("admin123"); dialog._simpan()
    cek(not dialog.winfo_exists(), "ganti password: berhasil, dialog tertutup")


def uji_petugas(app):
    app.logout(); tunggu(app)
    cek(not app.layanan.auth.sudah_login and type(app._halaman).__name__ == "LoginView", "logout: kembali ke login, sesi dihapus")
    login = app._halaman
    login.var_user.set("petugas"); login.var_pass.set("petugas123"); login._masuk(); tunggu(app)
    utama = app._halaman
    cek("pengguna" not in utama._menu and len(utama._menu) == 7, "Petugas: menu Pengguna tidak ada")
    for kunci in list(utama._menu):
        utama.tampilkan(kunci)
        cek_tata_letak(app, utama, kunci)
    for kunci in ("barang", "kategori", "supplier"):
        utama.tampilkan(kunci); v = utama._views[kunci]
        cek(not v._boleh_kelola and not v._aksi, f"Petugas: halaman {kunci} hanya-lihat (tanpa tombol ubah)")
    cuplikan(app, "07_petugas_barang")
    utama.tampilkan("masuk"); m = utama._views["masuk"]
    m.var_barang.set(next(x for x in m._peta_barang if x.startswith("UJI-001")))
    m.var_supplier.set("UJI Supplier"); m.var_jumlah.set("3"); m._simpan(); tunggu(app)
    cek("Stok sekarang 9" in m.label_hasil.cget("text"), "Petugas: boleh mencatat barang masuk (stok 6 -> 9)")
    cek(any(b["pencatat"] == "petugas" for b in m.tabel._baris), "Petugas: riwayat mencatat username petugas")


def main() -> int:
    app = Aplikasi()
    if not app.siap:
        print("Aplikasi tidak siap (database tidak terhubung).")
        return 1
    tunggu(app)
    print(f"Layar {app.winfo_screenwidth()}x{app.winfo_screenheight()} | jendela {app.winfo_width()}x{app.winfo_height()}")
    bersihkan(app.db)
    try:
        cuplikan(app, "00_login")
        bagian("Login + tata letak semua halaman", uji_login_dan_tata_letak, app)
        utama = app._halaman
        for nama, fungsi in (("Kategori", uji_kategori), ("Supplier", uji_supplier), ("Barang", uji_barang),
                             ("Transaksi", uji_transaksi), ("Pengguna", uji_pengguna), ("Laporan", uji_laporan),
                             ("Dashboard + ganti password", uji_dashboard_dan_dialog_password)):
            bagian(nama, fungsi, app, utama)
        bagian("Logout + hak akses Petugas", uji_petugas, app)
    finally:
        bersihkan(app.db)
        app.tutup()
    gagal = [k for ok, k in HASIL if not ok]
    print(f"\nRINGKASAN: {len(HASIL) - len(gagal)}/{len(HASIL)} pemeriksaan lulus")
    for k in gagal:
        print("  GAGAL ->", k)
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
