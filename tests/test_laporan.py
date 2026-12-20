"""Uji integrasi FASE 5C: LaporanService (dashboard, laporan, ekspor CSV)."""

import csv
import os
import tempfile
import unittest
from datetime import date, timedelta

from services.laporan_service import (
    KOLOM_KELUAR, KOLOM_MASUK, KOLOM_STOK, LaporanService,
)
from tests.test_services import DasarUji


class TestLaporan(DasarUji):
    def setUp(self):
        super().setUp()
        self.laporan = LaporanService(self.db, self.auth)

    def test_ringkasan_dashboard_bertambah_sesuai_data(self):
        awal = self.laporan.ringkasan_dashboard()
        _, id_supplier, id_barang = self.siapkan(minimum=5)
        self.transaksi.catat_barang_masuk(id_barang, id_supplier, 10)
        self.transaksi.catat_barang_keluar(id_barang, 8, "Terjual")      # stok jadi 2 (menipis)
        akhir = self.laporan.ringkasan_dashboard()
        self.assertEqual(akhir["total_jenis_barang"], awal["total_jenis_barang"] + 1)
        self.assertEqual(akhir["total_stok"], awal["total_stok"] + 2)
        self.assertEqual(akhir["stok_menipis"], awal["stok_menipis"] + 1)
        self.assertEqual(akhir["masuk"]["transaksi"], awal["masuk"]["transaksi"] + 1)
        self.assertEqual(akhir["masuk"]["unit"], awal["masuk"]["unit"] + 10)
        self.assertEqual(akhir["keluar"]["unit"], awal["keluar"]["unit"] + 8)
        dari, sampai = akhir["periode"]
        self.assertEqual((sampai - dari).days, 29)

    def test_laporan_stok_dan_filter_menipis(self):
        _, id_supplier, id_barang = self.siapkan(minimum=5)
        self.transaksi.catat_barang_masuk(id_barang, id_supplier, 3)     # 3 <= 5 -> menipis
        semua = {r["kode_barang"]: r for r in self.laporan.laporan_stok()}
        self.assertEqual(semua["UJI-001"]["status_stok"], "Menipis")
        menipis = {r["kode_barang"] for r in self.laporan.laporan_stok(hanya_menipis=True)}
        self.assertIn("UJI-001", menipis)
        self.transaksi.catat_barang_masuk(id_barang, id_supplier, 10)    # 13 > 5 -> aman
        status = {r["kode_barang"]: r["status_stok"] for r in self.laporan.laporan_stok()}
        self.assertEqual(status["UJI-001"], "Aman")
        self.barang.ubah_status(id_barang, "nonaktif")
        self.assertNotIn("UJI-001", {r["kode_barang"] for r in self.laporan.laporan_stok()})

    def test_laporan_masuk_keluar_dengan_periode(self):
        _, id_supplier, id_barang = self.siapkan()
        self.transaksi.catat_barang_masuk(id_barang, id_supplier, 6, "Restock")
        self.transaksi.catat_barang_keluar(id_barang, 2, "Terjual")
        hari_ini, besok = date.today(), date.today() + timedelta(days=1)
        def kode(baris):
            return [r["kode_barang"] for r in baris]
        self.assertIn("UJI-001", kode(self.laporan.laporan_masuk(hari_ini, hari_ini)))
        self.assertIn("UJI-001", kode(self.laporan.laporan_keluar(hari_ini, hari_ini)))
        self.assertNotIn("UJI-001", kode(self.laporan.laporan_masuk(besok, besok)))
        self.assertNotIn("UJI-001", kode(self.laporan.laporan_keluar(dari=besok)))

    def test_hak_akses(self):
        petugas = LaporanService(self.db, self.login_sebagai("petugas", "petugas123"))
        self.assertIsInstance(petugas.ringkasan_dashboard(), dict)       # petugas boleh
        self.assertGreater(len(petugas.laporan_stok()), 0)
        belum_login = LaporanService(self.db, type(self.auth)(self.db))
        with self.assertRaises(PermissionError):
            belum_login.laporan_stok()
        with self.assertRaises(PermissionError):
            belum_login.ringkasan_dashboard()

    def test_ekspor_csv_isi_dan_format(self):
        _, id_supplier, id_barang = self.siapkan()
        self.transaksi.catat_barang_masuk(id_barang, id_supplier, 6, "Restock")
        baris = [r for r in self.laporan.laporan_masuk() if r["kode_barang"] == "UJI-001"]
        with tempfile.TemporaryDirectory() as folder:
            jalur = os.path.join(folder, "masuk.csv")
            self.assertEqual(self.laporan.ekspor_csv(jalur, baris, KOLOM_MASUK), 1)
            with open(jalur, "rb") as f:
                self.assertTrue(f.read(3) == b"\xef\xbb\xbf")             # BOM untuk Excel
            with open(jalur, newline="", encoding="utf-8-sig") as f:
                isi = list(csv.reader(f, delimiter=";"))
        self.assertEqual(isi[0], [judul for _, judul in KOLOM_MASUK])
        self.assertEqual(len(isi), 2)
        data = dict(zip([k for k, _ in KOLOM_MASUK], isi[1]))
        self.assertEqual((data["kode_barang"], data["jumlah"], data["pencatat"], data["keterangan"]),
                         ("UJI-001", "6", "admin", "Restock"))
        self.assertRegex(data["tanggal"], r"^\d{2}-\d{2}-\d{4} \d{2}:\d{2}$")

    def test_ekspor_csv_mencegah_rumus_berbahaya(self):
        _, id_supplier, id_barang = self.siapkan()
        self.transaksi.catat_barang_masuk(id_barang, id_supplier, 5)
        self.transaksi.catat_barang_keluar(id_barang, 1, "=1+1")
        baris = [r for r in self.laporan.laporan_keluar() if r["kode_barang"] == "UJI-001"]
        with tempfile.TemporaryDirectory() as folder:
            jalur = os.path.join(folder, "keluar.csv")
            self.laporan.ekspor_csv(jalur, baris, KOLOM_KELUAR)
            with open(jalur, newline="", encoding="utf-8-sig") as f:
                isi = list(csv.reader(f, delimiter=";"))
        self.assertEqual(isi[1][-1], "'=1+1")

    def test_ekspor_csv_laporan_stok_dan_gagal_tulis(self):
        baris = self.laporan.laporan_stok()
        with tempfile.TemporaryDirectory() as folder:
            jalur = os.path.join(folder, "stok.csv")
            self.assertEqual(self.laporan.ekspor_csv(jalur, baris, KOLOM_STOK), len(baris))
            with self.assertRaises(RuntimeError):
                self.laporan.ekspor_csv(os.path.join(folder, "tidak_ada", "x.csv"), baris, KOLOM_STOK)
        self.assertTrue(LaporanService.nama_file_default("stok").startswith("laporan_stok_"))


if __name__ == "__main__":
    unittest.main()