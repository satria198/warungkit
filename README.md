# WarungKit

**Toolkit CLI tanpa dependensi untuk warung dan kedai kecil Indonesia.**
Catat stok, penjualan, dan pengeluaran dari terminal; lihat laporan
harian/bulanan; ekspor ke CSV. Semua data tersimpan lokal di SQLite —
tanpa internet, tanpa akun, tanpa biaya langganan.

> **English summary:** WarungKit is a zero-dependency Python CLI for
> small Indonesian food stalls and coffee shops (*warung/kedai*). It
> tracks inventory, sales, and expenses in a local SQLite database,
> prints daily/monthly reports with top-selling products and expense
> breakdowns, and exports everything to CSV. Money is stored as integer
> rupiah, the interface is in Bahasa Indonesia, and it runs anywhere
> Python 3.10+ runs — including old laptops and cheap mini-PCs that
> small shops actually own.

## Kenapa WarungKit?

Jutaan warung, kedai kopi, dan toko kelontong di Indonesia masih
mencatat penjualan di buku tulis. Aplikasi kasir (POS) modern umumnya
berlangganan, butuh internet, dan dirancang untuk ritel yang lebih
besar. WarungKit mengisi celah di tengah: pencatatan digital yang
sederhana, cepat, dan sepenuhnya milik pemilik warung.

- **Tanpa dependensi** — hanya pustaka standar Python 3.10+.
- **Offline penuh** — data di satu berkas SQLite lokal, mudah dicadangkan.
- **Bahasa Indonesia** — perintah dan laporan memakai istilah warung
  sehari-hari (`jual`, `keluar`, `laporan harian`).
- **Uang persis** — semua nominal bilangan bulat rupiah, tanpa galat float.
- **Aman dari salah catat** — penjualan melebihi stok ditolak dan tidak
  mengubah data apa pun.

## Fitur

| Area | Kemampuan |
| --- | --- |
| Produk & stok | Tambah produk (satuan, harga beli/jual, stok awal), daftar produk, tambah/kurangi stok, peringatan stok menipis |
| Penjualan | Catat penjualan (harga bawaan atau harga khusus), stok berkurang otomatis dan atomik |
| Pengeluaran | Catat pengeluaran per kategori (bahan, gas, listrik, sewa, …) dengan catatan |
| Laporan | Harian dan bulanan: transaksi, item terjual, pendapatan, pengeluaran, selisih; produk terlaris dan pengeluaran per kategori pada laporan bulanan |
| Ekspor | Penjualan, pengeluaran, dan produk ke CSV (siap dibuka di spreadsheet) |

## Instalasi

Butuh Python 3.10 atau lebih baru. Dari repo ini:

```bash
git clone https://github.com/satria198/warungkit.git
cd warungkit
pip install .
```

Atau tanpa instalasi, jalankan langsung dari folder repo:

```bash
python3 -m warungkit --help
```

Data tersimpan di `~/.warungkit/warungkit.db`. Lokasi lain bisa dipilih
dengan opsi `--db PATH` atau variabel lingkungan `WARUNGKIT_DB`.

## Contoh pemakaian

Skenario kedai kopi kecil:

```bash
# Daftarkan menu
warungkit produk tambah "Kopi tubruk" --satuan gelas --beli 3000 --jual 8000 --stok 60
warungkit produk tambah "Indomie goreng" --satuan porsi --beli 7000 --jual 12000 --stok 36
warungkit produk tambah "Gorengan" --satuan pcs --beli 700 --jual 1000 --stok 80

# Catat penjualan hari ini
warungkit jual "Kopi tubruk" 14
warungkit jual "Indomie goreng" 11
warungkit jual "Gorengan" 43

# Catat pengeluaran
warungkit keluar bahan 185000 --catatan "biji kopi + gula"
warungkit keluar gas 22000 --catatan "gas 3 kg"

# Laporan hari ini dan bulan ini
warungkit laporan harian
warungkit laporan bulanan 2026-12

# Cek stok yang menipis untuk daftar belanja besok
warungkit produk menipis --batas 20

# Ekspor untuk pembukuan di spreadsheet
warungkit ekspor penjualan penjualan.csv
```

Contoh keluaran laporan harian:

```text
Laporan 2026-12-15
  Transaksi penjualan : 3
  Item terjual        : 68
  Pendapatan          : Rp287.000
  Pengeluaran         : Rp207.000
  Selisih             : Rp80.000
```

Demo lengkap dengan data contoh bisa dijalankan tanpa menyentuh data
asli:

```bash
python3 examples/demo.py
```

## Struktur proyek

```text
warungkit/
├── warungkit/
│   ├── cli.py        # antarmuka baris perintah (argparse)
│   ├── db.py         # koneksi SQLite + skema
│   ├── services.py   # logika bisnis: produk, stok, penjualan, pengeluaran
│   └── reports.py    # laporan harian/bulanan + ekspor CSV
├── tests/            # unittest untuk services, reports, dan CLI
├── examples/         # demo.py + contoh-menu.csv
├── pyproject.toml
├── CHANGELOG.md
└── CONTRIBUTING.md
```

## Pengujian

```bash
python3 -m unittest discover -s tests -v
```

## Peta jalan

- [ ] Impor menu/stok dari CSV
- [ ] Laporan laba kotor per produk (memakai harga beli)
- [ ] Cetak struk teks sederhana
- [ ] Pengingat stok menipis saat laporan harian
- [ ] Antarmuka web lokal opsional (tetap tanpa dependensi)

## Kontribusi

Kontribusi sangat diterima — lihat [CONTRIBUTING.md](CONTRIBUTING.md).
Terutama: laporan bug dari pemakaian nyata di warung/kedai, terjemahan
istilah daerah, dan fitur yang dibutuhkan pemilik warung kecil.

## Lisensi

[MIT](LICENSE) © 2026 Satria desmawan
