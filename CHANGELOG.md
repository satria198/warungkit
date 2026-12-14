# Changelog

Semua perubahan penting WarungKit dicatat di berkas ini.
Format mengikuti [Keep a Changelog](https://keepachangelog.com/id/1.1.0/),
dan proyek ini memakai [Semantic Versioning](https://semver.org/lang/id/).

## [Unreleased]

### Direncanakan
- Impor menu/stok dari CSV.
- Laporan laba kotor per produk.
- Cetak struk teks sederhana.

## [0.1.0] - 2026-12-15

Rilis pertama.

### Ditambahkan
- Paket `warungkit` tanpa dependensi (Python 3.10+, SQLite lokal).
- Perintah `produk tambah/daftar/stok/menipis` untuk katalog dan stok.
- Perintah `jual` untuk mencatat penjualan dengan pengurangan stok atomik
  dan penolakan penjualan melebihi stok.
- Perintah `keluar` untuk mencatat pengeluaran per kategori.
- Perintah `laporan harian` dan `laporan bulanan` (termasuk produk
  terlaris dan pengeluaran per kategori).
- Perintah `ekspor penjualan/pengeluaran/produk` ke CSV.
- Opsi `--db` dan variabel lingkungan `WARUNGKIT_DB` untuk lokasi data.
- Demo data contoh di `examples/demo.py` dan `examples/contoh-menu.csv`.
- Rangkaian `unittest` untuk services, reports, dan CLI.
