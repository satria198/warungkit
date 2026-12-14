import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path

from warungkit import db, reports, services


class ReportsTest(unittest.TestCase):
    def setUp(self):
        self.conn = db.connect(":memory:")
        services.add_product(
            self.conn, "Kopi Tubruk", unit="gelas", sell_price=8000, stock=100
        )
        services.add_product(
            self.conn, "Indomie Goreng", unit="porsi", sell_price=12000, stock=100
        )
        services.record_sale(
            self.conn, "Kopi Tubruk", 10, sold_at="2026-12-14 08:00:00"
        )
        services.record_sale(
            self.conn, "Indomie Goreng", 5, sold_at="2026-12-14 12:00:00"
        )
        services.record_sale(
            self.conn, "Kopi Tubruk", 4, sold_at="2026-12-15 08:00:00"
        )
        services.record_expense(
            self.conn, "bahan", 150000, spent_at="2026-12-14 07:00:00"
        )
        services.record_expense(
            self.conn, "gas", 22000, spent_at="2026-12-15 07:00:00"
        )

    def tearDown(self):
        self.conn.close()

    def test_format_rupiah(self):
        self.assertEqual(reports.format_rupiah(0), "Rp0")
        self.assertEqual(reports.format_rupiah(8000), "Rp8.000")
        self.assertEqual(reports.format_rupiah(1500000), "Rp1.500.000")
        self.assertEqual(reports.format_rupiah(-2500), "-Rp2.500")

    def test_daily_report(self):
        report = reports.daily_report(self.conn, date(2026, 12, 14))
        self.assertEqual(report.sales_count, 2)
        self.assertEqual(report.items_sold, 15)
        self.assertEqual(report.revenue, 10 * 8000 + 5 * 12000)
        self.assertEqual(report.expenses, 150000)
        self.assertEqual(report.profit, report.revenue - 150000)

    def test_daily_report_empty_day(self):
        report = reports.daily_report(self.conn, date(2026, 1, 1))
        self.assertEqual(report.revenue, 0)
        self.assertEqual(report.profit, 0)

    def test_monthly_report(self):
        report = reports.monthly_report(self.conn, 2026, 12)
        self.assertEqual(report.label, "2026-12")
        self.assertEqual(report.sales_count, 3)
        self.assertEqual(report.revenue, 14 * 8000 + 5 * 12000)
        self.assertEqual(report.expenses, 172000)

    def test_monthly_report_invalid_month(self):
        with self.assertRaises(ValueError):
            reports.monthly_report(self.conn, 2026, 13)

    def test_top_products(self):
        top = reports.top_products(self.conn, limit=2, month="2026-12")
        self.assertEqual(top[0].name, "Kopi Tubruk")
        self.assertEqual(top[0].qty, 14)
        self.assertEqual(top[1].name, "Indomie Goreng")

    def test_expense_by_category(self):
        categories = reports.expense_by_category(self.conn, month="2026-12")
        self.assertEqual(categories, [("bahan", 150000), ("gas", 22000)])

    def test_export_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            sales_path = Path(tmp) / "penjualan.csv"
            self.assertEqual(reports.export_sales_csv(self.conn, sales_path), 3)
            with open(sales_path, newline="", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(rows[0]["product"], "Kopi Tubruk")
            self.assertEqual(rows[0]["total"], "80000")

            expenses_path = Path(tmp) / "pengeluaran.csv"
            self.assertEqual(
                reports.export_expenses_csv(self.conn, expenses_path), 2
            )

            products_path = Path(tmp) / "produk.csv"
            self.assertEqual(
                reports.export_products_csv(self.conn, products_path), 2
            )
            with open(products_path, newline="", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            kopi = next(r for r in rows if r["name"] == "Kopi Tubruk")
            self.assertEqual(kopi["stock"], "86")


if __name__ == "__main__":
    unittest.main()
