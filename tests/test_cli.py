import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from warungkit.cli import main


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.tmp.name) / "warung.db")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["--db", self.db_path, *argv])
        return code, out.getvalue(), err.getvalue()

    def test_full_flow(self):
        code, out, _ = self.run_cli(
            "produk", "tambah", "Kopi Tubruk",
            "--satuan", "gelas", "--beli", "3000", "--jual", "8000",
            "--stok", "50",
        )
        self.assertEqual(code, 0)
        self.assertIn("Kopi Tubruk", out)

        code, out, _ = self.run_cli("jual", "Kopi Tubruk", "2")
        self.assertEqual(code, 0)
        self.assertIn("Rp16.000", out)

        code, out, _ = self.run_cli(
            "keluar", "bahan", "150000", "--catatan", "biji kopi"
        )
        self.assertEqual(code, 0)
        self.assertIn("Rp150.000", out)

        code, out, _ = self.run_cli("laporan", "harian")
        self.assertEqual(code, 0)
        self.assertIn("Pendapatan", out)
        self.assertIn("Rp16.000", out)

        csv_path = str(Path(self.tmp.name) / "penjualan.csv")
        code, out, _ = self.run_cli("ekspor", "penjualan", csv_path)
        self.assertEqual(code, 0)
        self.assertTrue(Path(csv_path).exists())

    def test_sale_beyond_stock_fails_cleanly(self):
        self.run_cli("produk", "tambah", "Gorengan", "--jual", "1000", "--stok", "1")
        code, _, err = self.run_cli("jual", "Gorengan", "10")
        self.assertEqual(code, 1)
        self.assertIn("Kesalahan", err)

    def test_product_list_and_low_stock(self):
        self.run_cli("produk", "tambah", "Es Teh", "--satuan", "gelas",
                     "--jual", "5000", "--stok", "3")
        code, out, _ = self.run_cli("produk", "daftar")
        self.assertEqual(code, 0)
        self.assertIn("Es Teh", out)
        code, out, _ = self.run_cli("produk", "menipis")
        self.assertEqual(code, 0)
        self.assertIn("Es Teh", out)


if __name__ == "__main__":
    unittest.main()
