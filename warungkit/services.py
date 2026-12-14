"""Logika bisnis WarungKit: produk, stok, penjualan, pengeluaran.

Semua uang disimpan sebagai bilangan bulat rupiah (tanpa sen) supaya
perhitungan laporan selalu persis dan tidak terkena galat float.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass


class WarungError(Exception):
    """Kesalahan yang layak ditampilkan ke pengguna apa adanya."""


@dataclass(frozen=True)
class Product:
    id: int
    name: str
    unit: str
    buy_price: int
    sell_price: int
    stock: int

    @property
    def margin(self) -> int:
        """Selisih harga jual dan harga beli per satuan (rupiah)."""
        return self.sell_price - self.buy_price


@dataclass(frozen=True)
class Sale:
    id: int
    product_name: str
    qty: int
    unit_price: int
    total: int
    note: str
    sold_at: str


@dataclass(frozen=True)
class Expense:
    id: int
    category: str
    amount: int
    note: str
    spent_at: str


def _product_from_row(row: sqlite3.Row) -> Product:
    return Product(
        id=row["id"],
        name=row["name"],
        unit=row["unit"],
        buy_price=row["buy_price"],
        sell_price=row["sell_price"],
        stock=row["stock"],
    )


def add_product(
    conn: sqlite3.Connection,
    name: str,
    unit: str = "pcs",
    buy_price: int = 0,
    sell_price: int = 0,
    stock: int = 0,
) -> Product:
    """Tambahkan produk baru. Nama harus unik (tidak peka huruf besar)."""
    name = name.strip()
    if not name:
        raise WarungError("Nama produk tidak boleh kosong.")
    if buy_price < 0 or sell_price < 0 or stock < 0:
        raise WarungError("Harga dan stok tidak boleh negatif.")
    existing = find_product(conn, name)
    if existing is not None:
        raise WarungError(f"Produk '{existing.name}' sudah ada (id {existing.id}).")
    cur = conn.execute(
        "INSERT INTO products (name, unit, buy_price, sell_price, stock)"
        " VALUES (?, ?, ?, ?, ?)",
        (name, unit.strip() or "pcs", buy_price, sell_price, stock),
    )
    conn.commit()
    return get_product(conn, cur.lastrowid)


def get_product(conn: sqlite3.Connection, product_id: int) -> Product:
    row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if row is None:
        raise WarungError(f"Produk dengan id {product_id} tidak ditemukan.")
    return _product_from_row(row)


def find_product(conn: sqlite3.Connection, name: str) -> Product | None:
    """Cari produk berdasarkan nama persis (tidak peka huruf besar)."""
    row = conn.execute(
        "SELECT * FROM products WHERE lower(name) = lower(?)", (name.strip(),)
    ).fetchone()
    return _product_from_row(row) if row is not None else None


def list_products(conn: sqlite3.Connection) -> list[Product]:
    rows = conn.execute("SELECT * FROM products ORDER BY lower(name)").fetchall()
    return [_product_from_row(row) for row in rows]


def adjust_stock(conn: sqlite3.Connection, name: str, delta: int) -> Product:
    """Tambah/kurangi stok produk; stok tidak boleh menjadi negatif."""
    product = find_product(conn, name)
    if product is None:
        raise WarungError(f"Produk '{name}' tidak ditemukan.")
    new_stock = product.stock + delta
    if new_stock < 0:
        raise WarungError(
            f"Stok '{product.name}' hanya {product.stock} {product.unit},"
            f" tidak bisa dikurangi {abs(delta)}."
        )
    conn.execute("UPDATE products SET stock = ? WHERE id = ?", (new_stock, product.id))
    conn.commit()
    return get_product(conn, product.id)


def record_sale(
    conn: sqlite3.Connection,
    name: str,
    qty: int,
    unit_price: int | None = None,
    note: str = "",
    sold_at: str | None = None,
) -> Sale:
    """Catat penjualan dan kurangi stok secara atomik.

    ``unit_price`` kosong berarti memakai harga jual produk saat ini.
    ``sold_at`` (format ``YYYY-MM-DD HH:MM:SS``) berguna untuk mencatat
    penjualan susulan; kosong berarti waktu sekarang.
    """
    if qty <= 0:
        raise WarungError("Jumlah penjualan harus lebih dari 0.")
    product = find_product(conn, name)
    if product is None:
        raise WarungError(f"Produk '{name}' tidak ditemukan.")
    if product.stock < qty:
        raise WarungError(
            f"Stok '{product.name}' hanya {product.stock} {product.unit},"
            f" tidak cukup untuk menjual {qty}."
        )
    price = product.sell_price if unit_price is None else unit_price
    if price < 0:
        raise WarungError("Harga satuan tidak boleh negatif.")
    total = price * qty
    with conn:
        conn.execute(
            "UPDATE products SET stock = stock - ? WHERE id = ?", (qty, product.id)
        )
        if sold_at:
            cur = conn.execute(
                "INSERT INTO sales (product_id, qty, unit_price, total, note, sold_at)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (product.id, qty, price, total, note, sold_at),
            )
        else:
            cur = conn.execute(
                "INSERT INTO sales (product_id, qty, unit_price, total, note)"
                " VALUES (?, ?, ?, ?, ?)",
                (product.id, qty, price, total, note),
            )
    row = conn.execute(
        "SELECT s.*, p.name AS product_name FROM sales s"
        " JOIN products p ON p.id = s.product_id WHERE s.id = ?",
        (cur.lastrowid,),
    ).fetchone()
    return Sale(
        id=row["id"],
        product_name=row["product_name"],
        qty=row["qty"],
        unit_price=row["unit_price"],
        total=row["total"],
        note=row["note"],
        sold_at=row["sold_at"],
    )


def record_expense(
    conn: sqlite3.Connection,
    category: str,
    amount: int,
    note: str = "",
    spent_at: str | None = None,
) -> Expense:
    """Catat pengeluaran (belanja bahan, gas, listrik, dan sebagainya)."""
    category = category.strip()
    if not category:
        raise WarungError("Kategori pengeluaran tidak boleh kosong.")
    if amount <= 0:
        raise WarungError("Jumlah pengeluaran harus lebih dari 0.")
    if spent_at:
        cur = conn.execute(
            "INSERT INTO expenses (category, amount, note, spent_at)"
            " VALUES (?, ?, ?, ?)",
            (category, amount, note, spent_at),
        )
    else:
        cur = conn.execute(
            "INSERT INTO expenses (category, amount, note) VALUES (?, ?, ?)",
            (category, amount, note),
        )
    conn.commit()
    row = conn.execute(
        "SELECT * FROM expenses WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return Expense(
        id=row["id"],
        category=row["category"],
        amount=row["amount"],
        note=row["note"],
        spent_at=row["spent_at"],
    )


def low_stock_products(conn: sqlite3.Connection, threshold: int = 5) -> list[Product]:
    """Produk yang stoknya menipis (<= threshold), untuk daftar belanja."""
    rows = conn.execute(
        "SELECT * FROM products WHERE stock <= ? ORDER BY stock, lower(name)",
        (threshold,),
    ).fetchall()
    return [_product_from_row(row) for row in rows]
