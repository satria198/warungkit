"""Demo WarungKit: isi data contoh kedai kopi lalu cetak laporan.

Jalankan dari akar repo:
    python3 examples/demo.py

Demo memakai basis data sementara di folder sistem temp, jadi tidak
mengganggu data warung Anda yang sebenarnya.
"""

import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from warungkit import db, reports, services  # noqa: E402
from warungkit.reports import format_rupiah  # noqa: E402

MENU = [
    # nama, satuan, harga beli, harga jual, stok awal
    ("Kopi tubruk", "gelas", 3000, 8000, 60),
    ("Kopi susu", "gelas", 5000, 12000, 40),
    ("Es teh", "gelas", 1500, 5000, 50),
    ("Indomie goreng", "porsi", 7000, 12000, 36),
    ("Gorengan", "pcs", 700, 1000, 80),
    ("Nasi kucing", "bungkus", 2500, 4000, 30),
]

PENJUALAN_HARI_INI = [
    ("Kopi tubruk", 14),
    ("Kopi susu", 9),
    ("Es teh", 17),
    ("Indomie goreng", 11),
    ("Gorengan", 43),
    ("Nasi kucing", 22),
]


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        conn = db.connect(Path(tmp) / "demo.db")
        for name, unit, buy, sell, stock in MENU:
            services.add_product(
                conn, name, unit=unit, buy_price=buy, sell_price=sell, stock=stock
            )
        for name, qty in PENJUALAN_HARI_INI:
            sale = services.record_sale(conn, name, qty)
            print(f"Terjual {sale.qty:>2} x {sale.product_name:<15}"
                  f" {format_rupiah(sale.total):>10}")
        services.record_expense(conn, "bahan", 185000, note="biji kopi + gula")
        services.record_expense(conn, "gas", 22000, note="gas 3 kg")

        print()
        report = reports.daily_report(conn, date.today())
        print(f"Laporan {report.label}")
        print(f"  Transaksi   : {report.sales_count}")
        print(f"  Item terjual: {report.items_sold}")
        print(f"  Pendapatan  : {format_rupiah(report.revenue)}")
        print(f"  Pengeluaran : {format_rupiah(report.expenses)}")
        print(f"  Selisih     : {format_rupiah(report.profit)}")
        print()
        print("Stok menipis (<= 20):")
        for product in services.low_stock_products(conn, threshold=20):
            print(f"  {product.name}: sisa {product.stock} {product.unit}")
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
