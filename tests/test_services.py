import unittest

from warungkit import db, services
from warungkit.services import WarungError


class ServicesTest(unittest.TestCase):
    def setUp(self):
        self.conn = db.connect(":memory:")

    def tearDown(self):
        self.conn.close()

    def test_add_and_find_product_case_insensitive(self):
        product = services.add_product(
            self.conn, "Kopi Tubruk", unit="gelas",
            buy_price=3000, sell_price=8000, stock=50,
        )
        self.assertEqual(product.margin, 5000)
        found = services.find_product(self.conn, "kopi tubruk")
        self.assertIsNotNone(found)
        self.assertEqual(found.id, product.id)

    def test_add_duplicate_product_rejected(self):
        services.add_product(self.conn, "Indomie Goreng", stock=10)
        with self.assertRaises(WarungError):
            services.add_product(self.conn, "indomie goreng")

    def test_add_product_negative_values_rejected(self):
        with self.assertRaises(WarungError):
            services.add_product(self.conn, "Teh", sell_price=-1000)

    def test_record_sale_reduces_stock_and_uses_sell_price(self):
        services.add_product(
            self.conn, "Es Teh", unit="gelas", sell_price=5000, stock=20
        )
        sale = services.record_sale(self.conn, "Es Teh", 3)
        self.assertEqual(sale.total, 15000)
        self.assertEqual(services.find_product(self.conn, "Es Teh").stock, 17)

    def test_record_sale_custom_price(self):
        services.add_product(self.conn, "Kopi", sell_price=8000, stock=10)
        sale = services.record_sale(self.conn, "Kopi", 2, unit_price=7000)
        self.assertEqual(sale.total, 14000)

    def test_record_sale_insufficient_stock_rejected_and_unchanged(self):
        services.add_product(self.conn, "Gorengan", sell_price=1000, stock=2)
        with self.assertRaises(WarungError):
            services.record_sale(self.conn, "Gorengan", 5)
        self.assertEqual(services.find_product(self.conn, "Gorengan").stock, 2)
        count = self.conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
        self.assertEqual(count, 0)

    def test_record_sale_unknown_product_rejected(self):
        with self.assertRaises(WarungError):
            services.record_sale(self.conn, "Tidak Ada", 1)

    def test_adjust_stock(self):
        services.add_product(self.conn, "Gula", unit="kg", stock=5)
        product = services.adjust_stock(self.conn, "Gula", 10)
        self.assertEqual(product.stock, 15)
        with self.assertRaises(WarungError):
            services.adjust_stock(self.conn, "Gula", -99)

    def test_record_expense(self):
        expense = services.record_expense(
            self.conn, "bahan", 150000, note="biji kopi 1 kg"
        )
        self.assertEqual(expense.amount, 150000)
        with self.assertRaises(WarungError):
            services.record_expense(self.conn, "bahan", 0)
        with self.assertRaises(WarungError):
            services.record_expense(self.conn, "  ", 1000)

    def test_low_stock_products(self):
        services.add_product(self.conn, "A", stock=2)
        services.add_product(self.conn, "B", stock=50)
        services.add_product(self.conn, "C", stock=0)
        names = [p.name for p in services.low_stock_products(self.conn, 5)]
        self.assertEqual(names, ["C", "A"])


if __name__ == "__main__":
    unittest.main()
