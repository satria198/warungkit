"""Laporan harian/bulanan dan ekspor CSV WarungKit."""

from __future__ import annotations

import csv
import sqlite3
from dataclasses import dataclass
from datetime import date
from pathlib import Path


def format_rupiah(amount: int) -> str:
    """Format bilangan bulat rupiah: 1500000 -> 'Rp1.500.000'."""
    sign = "-" if amount < 0 else ""
    digits = f"{abs(amount):,}".replace(",", ".")
    return f"{sign}Rp{digits}"


@dataclass(frozen=True)
class PeriodReport:
    label: str
    sales_count: int
    items_sold: int
    revenue: int
    expenses: int

    @property
    def profit(self) -> int:
        """Pendapatan dikurangi pengeluaran pada periode yang sama."""
        return self.revenue - self.expenses


@dataclass(frozen=True)
class ProductSales:
    name: str
    unit: str
    qty: int
    revenue: int


def _period_report(
    conn: sqlite3.Connection, label: str, date_filter: str, value: str
) -> PeriodReport:
    sales = conn.execute(
        "SELECT COUNT(*) AS n, COALESCE(SUM(qty), 0) AS items,"
        " COALESCE(SUM(total), 0) AS revenue FROM sales"
        f" WHERE {date_filter} = ?",
        (value,),
    ).fetchone()
    expenses = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) AS total FROM expenses"
        f" WHERE {date_filter.replace('sold_at', 'spent_at')} = ?",
        (value,),
    ).fetchone()
    return PeriodReport(
        label=label,
        sales_count=sales["n"],
        items_sold=sales["items"],
        revenue=sales["revenue"],
        expenses=expenses["total"],
    )


def daily_report(conn: sqlite3.Connection, day: date | None = None) -> PeriodReport:
    """Laporan satu hari (bawaan: hari ini)."""
    day = day or date.today()
    return _period_report(conn, day.isoformat(), "date(sold_at)", day.isoformat())


def monthly_report(
    conn: sqlite3.Connection, year: int, month: int
) -> PeriodReport:
    """Laporan satu bulan kalender, mis. monthly_report(conn, 2026, 12)."""
    if not 1 <= month <= 12:
        raise ValueError("Bulan harus antara 1 dan 12.")
    label = f"{year:04d}-{month:02d}"
    return _period_report(conn, label, "strftime('%Y-%m', sold_at)", label)


def top_products(
    conn: sqlite3.Connection, limit: int = 5, month: str | None = None
) -> list[ProductSales]:
    """Produk terlaris berdasarkan pendapatan.

    ``month`` berformat ``YYYY-MM`` membatasi ke satu bulan; kosong
    berarti sepanjang waktu.
    """
    query = (
        "SELECT p.name, p.unit, SUM(s.qty) AS qty, SUM(s.total) AS revenue"
        " FROM sales s JOIN products p ON p.id = s.product_id"
    )
    params: list = []
    if month:
        query += " WHERE strftime('%Y-%m', s.sold_at) = ?"
        params.append(month)
    query += " GROUP BY p.id ORDER BY revenue DESC, qty DESC LIMIT ?"
    params.append(limit)
    rows = conn.execute(query, params).fetchall()
    return [
        ProductSales(name=r["name"], unit=r["unit"], qty=r["qty"], revenue=r["revenue"])
        for r in rows
    ]


def expense_by_category(
    conn: sqlite3.Connection, month: str | None = None
) -> list[tuple[str, int]]:
    """Total pengeluaran per kategori, terbesar lebih dulu."""
    query = "SELECT category, SUM(amount) AS total FROM expenses"
    params: list = []
    if month:
        query += " WHERE strftime('%Y-%m', spent_at) = ?"
        params.append(month)
    query += " GROUP BY lower(category) ORDER BY total DESC"
    rows = conn.execute(query, params).fetchall()
    return [(r["category"], r["total"]) for r in rows]


def export_sales_csv(conn: sqlite3.Connection, path: str | Path) -> int:
    """Tulis seluruh penjualan ke CSV; mengembalikan jumlah baris data."""
    rows = conn.execute(
        "SELECT s.id, s.sold_at, p.name AS product, s.qty, p.unit,"
        " s.unit_price, s.total, s.note"
        " FROM sales s JOIN products p ON p.id = s.product_id"
        " ORDER BY s.sold_at, s.id"
    ).fetchall()
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            ["id", "sold_at", "product", "qty", "unit", "unit_price", "total", "note"]
        )
        for r in rows:
            writer.writerow(
                [r["id"], r["sold_at"], r["product"], r["qty"], r["unit"],
                 r["unit_price"], r["total"], r["note"]]
            )
    return len(rows)


def export_expenses_csv(conn: sqlite3.Connection, path: str | Path) -> int:
    """Tulis seluruh pengeluaran ke CSV; mengembalikan jumlah baris data."""
    rows = conn.execute(
        "SELECT id, spent_at, category, amount, note FROM expenses"
        " ORDER BY spent_at, id"
    ).fetchall()
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["id", "spent_at", "category", "amount", "note"])
        for r in rows:
            writer.writerow([r["id"], r["spent_at"], r["category"], r["amount"], r["note"]])
    return len(rows)


def export_products_csv(conn: sqlite3.Connection, path: str | Path) -> int:
    """Tulis katalog produk beserta stok saat ini ke CSV."""
    rows = conn.execute(
        "SELECT id, name, unit, buy_price, sell_price, stock FROM products"
        " ORDER BY lower(name)"
    ).fetchall()
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["id", "name", "unit", "buy_price", "sell_price", "stock"])
        for r in rows:
            writer.writerow(
                [r["id"], r["name"], r["unit"], r["buy_price"], r["sell_price"], r["stock"]]
            )
    return len(rows)
