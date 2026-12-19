-- ============================================================
-- Skema database: inventory_warung (Inventory Management System Warung Sembako)
-- Aman dijalankan berulang kali (memakai CREATE TABLE IF NOT EXISTS).
-- ============================================================

-- 1. Pengguna aplikasi (login dan hak akses)
CREATE TABLE IF NOT EXISTS users (
    id_user        INT AUTO_INCREMENT PRIMARY KEY,
    username       VARCHAR(50)  NOT NULL,
    password_hash  VARCHAR(255) NOT NULL,
    nama_lengkap   VARCHAR(100) NOT NULL,
    role           ENUM('admin', 'petugas') NOT NULL,
    status         ENUM('aktif', 'nonaktif') NOT NULL DEFAULT 'aktif',
    CONSTRAINT uq_users_username UNIQUE (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Kategori barang
CREATE TABLE IF NOT EXISTS kategori (
    id_kategori    INT AUTO_INCREMENT PRIMARY KEY,
    nama_kategori  VARCHAR(50) NOT NULL,
    CONSTRAINT uq_kategori_nama UNIQUE (nama_kategori)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Pemasok barang
CREATE TABLE IF NOT EXISTS supplier (
    id_supplier    INT AUTO_INCREMENT PRIMARY KEY,
    nama_supplier  VARCHAR(100) NOT NULL,
    telepon        VARCHAR(20)  NULL,
    alamat         VARCHAR(255) NULL,
    status         ENUM('aktif', 'nonaktif') NOT NULL DEFAULT 'aktif'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Barang (stok saat ini disimpan di sini, hanya berubah lewat transaksi)
CREATE TABLE IF NOT EXISTS barang (
    id_barang     INT AUTO_INCREMENT PRIMARY KEY,
    kode_barang   VARCHAR(20)   NOT NULL,
    nama_barang   VARCHAR(100)  NOT NULL,
    id_kategori   INT           NOT NULL,
    satuan        VARCHAR(20)   NOT NULL,
    harga_beli    DECIMAL(12,2) NOT NULL DEFAULT 0,
    stok          INT           NOT NULL DEFAULT 0,
    minimum_stok  INT           NOT NULL DEFAULT 0,
    status        ENUM('aktif', 'nonaktif') NOT NULL DEFAULT 'aktif',
    CONSTRAINT uq_barang_kode UNIQUE (kode_barang),
    CONSTRAINT chk_barang_harga CHECK (harga_beli >= 0),
    CONSTRAINT chk_barang_stok CHECK (stok >= 0),
    CONSTRAINT chk_barang_minimum CHECK (minimum_stok >= 0),
    CONSTRAINT fk_barang_kategori FOREIGN KEY (id_kategori)
        REFERENCES kategori (id_kategori) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Riwayat barang masuk (stok bertambah)
CREATE TABLE IF NOT EXISTS barang_masuk (
    id_masuk     INT AUTO_INCREMENT PRIMARY KEY,
    tanggal      DATETIME     NOT NULL,
    id_barang    INT          NOT NULL,
    id_supplier  INT          NOT NULL,
    id_user      INT          NOT NULL,
    jumlah       INT          NOT NULL,
    keterangan   VARCHAR(255) NULL,
    INDEX idx_masuk_tanggal (tanggal),
    CONSTRAINT chk_masuk_jumlah CHECK (jumlah > 0),
    CONSTRAINT fk_masuk_barang FOREIGN KEY (id_barang)
        REFERENCES barang (id_barang) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_masuk_supplier FOREIGN KEY (id_supplier)
        REFERENCES supplier (id_supplier) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_masuk_user FOREIGN KEY (id_user)
        REFERENCES users (id_user) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Riwayat barang keluar (stok berkurang)
CREATE TABLE IF NOT EXISTS barang_keluar (
    id_keluar    INT AUTO_INCREMENT PRIMARY KEY,
    tanggal      DATETIME     NOT NULL,
    id_barang    INT          NOT NULL,
    id_user      INT          NOT NULL,
    jumlah       INT          NOT NULL,
    keterangan   VARCHAR(255) NOT NULL,
    INDEX idx_keluar_tanggal (tanggal),
    CONSTRAINT chk_keluar_jumlah CHECK (jumlah > 0),
    CONSTRAINT fk_keluar_barang FOREIGN KEY (id_barang)
        REFERENCES barang (id_barang) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_keluar_user FOREIGN KEY (id_user)
        REFERENCES users (id_user) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;