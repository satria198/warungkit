"""Lapisan basis data WarungKit (SQLite lokal, tanpa dependensi).

Satu berkas SQLite menyimpan seluruh data warung: produk, penjualan,
dan pengeluaran. Skema dibuat otomatis saat pertama kali dibuka dan
dimigrasi secara aditif (tabel/kolom baru saja, tidak pernah menghapus).
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL UNIQUE,
    unit        TEXT    NOT NULL DEFAULT 'pcs',
    buy_price   INTEGER NOT NULL DEFAULT 0,
    sell_price  INTEGER NOT NULL DEFAULT 0,
    stock       INTEGER NOT NULL DEFAULT 0,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS sales (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id  INTEGER NOT NULL REFERENCES products(id),
    qty         INTEGER NOT NULL CHECK (qty > 0),
    unit_price  INTEGER NOT NULL CHECK (unit_price >= 0),
    total       INTEGER NOT NULL CHECK (total >= 0),
    note        TEXT    NOT NULL DEFAULT '',
    sold_at     TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS expenses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    category    TEXT    NOT NULL,
    amount      INTEGER NOT NULL CHECK (amount > 0),
    note        TEXT    NOT NULL DEFAULT '',
    spent_at    TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX IF NOT EXISTS idx_sales_sold_at    ON sales(sold_at);
CREATE INDEX IF NOT EXISTS idx_expenses_spent_at ON expenses(spent_at);
"""


def default_db_path() -> Path:
    """Lokasi basis data bawaan.

    Urutan: variabel lingkungan ``WARUNGKIT_DB``, lalu
    ``~/.warungkit/warungkit.db``.
    """
    env = os.environ.get("WARUNGKIT_DB")
    if env:
        return Path(env).expanduser()
    return Path.home() / ".warungkit" / "warungkit.db"


def connect(path: str | Path | None = None) -> sqlite3.Connection:
    """Buka koneksi SQLite dan pastikan skema tersedia.

    ``path`` boleh ``":memory:"`` untuk pengujian. Direktori induk
    dibuat otomatis bila belum ada.
    """
    db_path = Path(path) if path is not None else default_db_path()
    if str(db_path) != ":memory:":
        db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    conn.commit()
    return conn
