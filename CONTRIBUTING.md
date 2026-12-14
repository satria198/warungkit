# Berkontribusi ke WarungKit

Terima kasih sudah mau membantu warung dan kedai kecil Indonesia
mencatat usahanya dengan lebih rapi. Kontribusi sekecil apa pun —
laporan bug, perbaikan kata, fitur baru — sangat dihargai.

## Menyiapkan lingkungan pengembangan

WarungKit tidak punya dependensi di luar pustaka standar Python 3.10+,
jadi cukup:

```bash
git clone https://github.com/satria198/warungkit.git
cd warungkit
python3 -m unittest discover -s tests -v
python3 examples/demo.py
```

## Prinsip proyek

1. **Tanpa dependensi.** Fitur baru harus bisa jalan hanya dengan
   pustaka standar, supaya tetap ringan di laptop/PC lama milik warung.
2. **Offline dan lokal.** Data pengguna tidak boleh dikirim ke mana pun.
3. **Bahasa Indonesia lebih dulu.** Perintah, pesan, dan dokumentasi
   memakai Bahasa Indonesia yang sederhana; ringkasan Inggris di README.
4. **Uang bilangan bulat rupiah.** Jangan memakai float untuk nominal.
5. **Tidak merusak data.** Operasi yang gagal tidak boleh mengubah
   stok/catatan; gunakan transaksi SQLite untuk operasi majemuk.

## Mengirim perubahan

1. Buat branch dari `main`.
2. Tulis kode di `warungkit/` sesuai modulnya:
   `cli.py` (antarmuka), `db.py` (skema/koneksi),
   `services.py` (logika bisnis), `reports.py` (laporan/ekspor).
3. Tambahkan atau perbarui test di `tests/` untuk perilaku baru.
4. Pastikan semua test lolos:
   `python3 -m unittest discover -s tests -v`
5. Catat perubahan di `CHANGELOG.md` bagian `[Unreleased]`.
6. Buka pull request dengan penjelasan singkat: masalah apa yang
   diselesaikan dan bagaimana cara mengujinya.

## Melaporkan bug

Buka issue berisi: perintah persis yang dijalankan, keluaran yang
muncul, keluaran yang diharapkan, dan versi Python (`python3 --version`).
Jangan sertakan berkas basis data asli berisi data usaha Anda.

## Gaya kode

- Ikuti PEP 8, type hint pada fungsi publik, docstring Bahasa Indonesia.
- Nama fungsi/variabel Bahasa Inggris yang jelas; teks untuk pengguna
  Bahasa Indonesia.
