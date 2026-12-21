# Inventory Management System — Warung Sembako

Disusun oleh: **Dika Umami** | Teknik Informatika — STITEK Bontang

## Tampilan Aplikasi

| Login | Dashboard | Laporan |
| :---: | :---: | :---: |
| ![Login](docs/capture/login.png) | ![Dashboard](docs/capture/dashboard.png) | ![Laporan](docs/capture/laporan.png) |

Aplikasi desktop manajemen inventori untuk **Warung Sembako** berbasis **Python (Tkinter)** dan **MariaDB/MySQL** dengan antarmuka modern bertema Calm & Airy.

## Fitur Utama
- **Autentikasi & Hak Akses (RBAC):** Peran `Admin` (akses penuh + kelola pengguna) dan `Petugas` (lihat data master & catat transaksi).
- **Dashboard Interaktif:** Ringkasan stok, grafik donat rasio kondisi stok, grafik batang top barang, dan tabel barang stok menipis.
- **Data Master:** CRUD Kategori, Supplier, Barang, dan Pengguna.
- **Transaksi:** Pencatatan Barang Masuk dan Barang Keluar (validasi stok kurang otomatis, filter periode, pencarian).
- **Laporan & Ekspor:** Ekspor laporan stok dan transaksi ke format **CSV** (siap dibuka & dicetak melalui Excel).
- **UI Modern & Responsif:** Tema *Calm & Airy*, nyaman di layar `1366×768` (lebar minimum jendela `1180 px`) hingga `1920×1080`.

## Arsitektur Proyek
- `database/` — koneksi dan setup database (`setup_database.py`)
- `models/` — representasi entitas & hak akses (*polymorphism* via `punya_akses()`)
- `services/` — logika bisnis (tidak ada SQL di layer tampilan)
- `views/` — antarmuka Tkinter modular (`tema.py`, `dashboard_view.py`, `barang_view.py`, `kategori_view.py`, `supplier_view.py`, `user_view.py`, `masuk_view.py`, `keluar_view.py`, `laporan_view.py`, dll.)
- `tests/` — pengujian otomatis unit (`unittest`) dan end-to-end GUI (`uji_gui.py`)

## Cara Menjalankan
1. Aktifkan virtual environment:
   ```powershell
   .\venv\Scripts\Activate.ps1
