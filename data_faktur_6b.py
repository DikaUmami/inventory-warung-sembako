"""Data master & transaksi dari faktur pembelian untuk Fase 6B."""

KATEGORI_FAKTUR = [
    "Mi Instan",
    "Susu & Minuman",
    "Minyak Goreng",
    "Air Mineral",
]

SUPPLIER_FAKTUR = [
    {
        "kode": "SUP01",
        "nama": "PT. Indomarco Adi Prima",
        "alamat": "Jl. Jend Sudirman Kav 76-78 Jakarta",
        "kode_sales": "S019",
        "nama_sales": "MATIUS IYAIN",
    },
    {
        "kode": "SUP02",
        "nama": "CV. Semeru Jaya Abadi",
        "alamat": "Jl. P. Suryanata No. 18 Samarinda",
        "kode_sales": "ST0007",
        "nama_sales": "AJENG",
    },
    {
        "kode": "SUP03",
        "nama": "PT. Segar Harum Kalimantan",
        "alamat": "Jl. Slamet Riyadi Lok Tuan Bontang",
        "kode_sales": "AB10977885",
        "nama_sales": "BUDI SANTOSO",
    },
]

BARANG_FAKTUR = [
    {
        "kode_barang": "100766",
        "nama_barang": "RAKTO-Mi Instan Sar Grg Ayam Kecap",
        "kategori": "Mi Instan",
        "satuan": "CAR",
        "harga_beli": 89150,
        "stok_awal": 12,
        "minimum_stok": 5,
        "kode_supplier": "SUP01",
    },
    {
        "kode_barang": "103486",
        "nama_barang": "RGSI-MI INSTAN SAR GORENG RS AY",
        "kategori": "Mi Instan",
        "satuan": "CAR",
        "harga_beli": 89150,
        "stok_awal": 12,
        "minimum_stok": 5,
        "kode_supplier": "SUP01",
    },
    {
        "kode_barang": "106364",
        "nama_barang": "IMF370-Susu Kental Manis Indomilk Pln",
        "kategori": "Susu & Minuman",
        "satuan": "CAR",
        "harga_beli": 550000,
        "stok_awal": 3,
        "minimum_stok": 2,
        "kode_supplier": "SUP01",
    },
    {
        "kode_barang": "107039",
        "nama_barang": "STP1L-MINYAK GORENG BIMOLI 1 L",
        "kategori": "Minyak Goreng",
        "satuan": "CAR",
        "harga_beli": 276400,
        "stok_awal": 3,
        "minimum_stok": 2,
        "kode_supplier": "SUP01",
    },
    {
        "kode_barang": "850070",
        "nama_barang": "NEW PRISTINE 400 ML 1X24 24 PC",
        "kategori": "Air Mineral",
        "satuan": "KRT",
        "harga_beli": 64685,
        "stok_awal": 1,
        "minimum_stok": 2,
        "kode_supplier": "SUP02",
    },
    {
        "kode_barang": "850071",
        "nama_barang": "NEW PRISTINE 600 ML 1X24 24 PCS",
        "kategori": "Air Mineral",
        "satuan": "KRT",
        "harga_beli": 82252,
        "stok_awal": 1,
        "minimum_stok": 2,
        "kode_supplier": "SUP02",
    },
    {
        "kode_barang": "20289",
        "nama_barang": "FOODRTD GOLDA CAPPUCCINO 200 ML",
        "kategori": "Susu & Minuman",
        "satuan": "BOX",
        "harga_beli": 38730,
        "stok_awal": 2,
        "minimum_stok": 2,
        "kode_supplier": "SUP03",
    },
]

TRANSAKSI_MASUK_FAKTUR = [
    {"no_faktur": "268299-RPS", "tanggal": "2026-12-10", "jatuh_tempo": "2026-12-24", "kode_sup": "SUP01", "kode_brg": "100766", "qty": 12, "harga_sat": 89150, "subtotal": 44575, "total_faktur": 192625},
    {"no_faktur": "268299-RPS", "tanggal": "2026-12-10", "jatuh_tempo": "2026-12-24", "kode_sup": "SUP01", "kode_brg": "103486", "qty": 12, "harga_sat": 89150, "subtotal": 44575, "total_faktur": 192625},
    {"no_faktur": "268299-RPS", "tanggal": "2026-12-10", "jatuh_tempo": "2026-12-24", "kode_sup": "SUP01", "kode_brg": "106364", "qty": 3, "harga_sat": 550000, "subtotal": 34375, "total_faktur": 192625},
    {"no_faktur": "268299-RPS", "tanggal": "2026-12-10", "jatuh_tempo": "2026-12-24", "kode_sup": "SUP01", "kode_brg": "107039", "qty": 3, "harga_sat": 276400, "subtotal": 69100, "total_faktur": 192625},
    {"no_faktur": "BS261238170", "tanggal": "2026-12-11", "jatuh_tempo": "2026-12-11", "kode_sup": "SUP02", "kode_brg": "850070", "qty": 1, "harga_sat": 64685, "subtotal": 64685, "total_faktur": 163100},
    {"no_faktur": "BS261238170", "tanggal": "2026-12-11", "jatuh_tempo": "2026-12-11", "kode_sup": "SUP02", "kode_brg": "850071", "qty": 1, "harga_sat": 82252, "subtotal": 82252, "total_faktur": 163100},
    {"no_faktur": "10106306", "tanggal": "2026-12-02", "jatuh_tempo": "2026-12-09", "kode_sup": "SUP03", "kode_brg": "20289", "qty": 2, "harga_sat": 38730, "subtotal": 77460, "total_faktur": 589800},
]