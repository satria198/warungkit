"""Antarmuka baris perintah WarungKit.

Contoh:
    warungkit produk tambah "Kopi tubruk" --satuan gelas --beli 3000 --jual 8000 --stok 50
    warungkit jual "Kopi tubruk" 2
    warungkit keluar bahan 150000 --catatan "biji kopi 1 kg"
    warungkit laporan harian
    warungkit laporan bulanan 2026-12
    warungkit ekspor penjualan penjualan.csv
"""

from __future__ import annotations

import argparse
import sys
from datetime import date

from . import __version__, db, reports, services
from .reports import format_rupiah
from .services import WarungError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="warungkit",
        description="Catat stok, penjualan, dan pengeluaran warung/kedai kecil.",
    )
    parser.add_argument("--version", action="version", version=f"warungkit {__version__}")
    parser.add_argument(
        "--db",
        metavar="PATH",
        help="berkas basis data SQLite (bawaan: $WARUNGKIT_DB atau ~/.warungkit/warungkit.db)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_produk = sub.add_parser("produk", help="kelola produk dan stok")
    produk_sub = p_produk.add_subparsers(dest="produk_command", required=True)

    p_tambah = produk_sub.add_parser("tambah", help="tambah produk baru")
    p_tambah.add_argument("nama")
    p_tambah.add_argument("--satuan", default="pcs", help="satuan, mis. pcs/gelas/kg")
    p_tambah.add_argument("--beli", type=int, default=0, help="harga beli per satuan (Rp)")
    p_tambah.add_argument("--jual", type=int, default=0, help="harga jual per satuan (Rp)")
    p_tambah.add_argument("--stok", type=int, default=0, help="stok awal")

    produk_sub.add_parser("daftar", help="daftar semua produk beserta stok")

    p_stok = produk_sub.add_parser("stok", help="tambah/kurangi stok, mis. stok \"Kopi\" +20")
    p_stok.add_argument("nama")
    p_stok.add_argument("delta", type=int, help="perubahan stok, boleh negatif")

    p_menipis = produk_sub.add_parser("menipis", help="produk yang stoknya menipis")
    p_menipis.add_argument("--batas", type=int, default=5, help="ambang stok (bawaan 5)")

    p_jual = sub.add_parser("jual", help="catat penjualan")
    p_jual.add_argument("nama")
    p_jual.add_argument("jumlah", type=int)
    p_jual.add_argument("--harga", type=int, help="harga satuan khusus (Rp)")
    p_jual.add_argument("--catatan", default="")

    p_keluar = sub.add_parser("keluar", help="catat pengeluaran")
    p_keluar.add_argument("kategori", help="mis. bahan, gas, listrik, sewa")
    p_keluar.add_argument("jumlah", type=int, help="jumlah rupiah")
    p_keluar.add_argument("--catatan", default="")

    p_laporan = sub.add_parser("laporan", help="laporan harian/bulanan")
    laporan_sub = p_laporan.add_subparsers(dest="laporan_command", required=True)
    p_harian = laporan_sub.add_parser("harian", help="laporan satu hari")
    p_harian.add_argument(
        "tanggal", nargs="?", help="YYYY-MM-DD (bawaan: hari ini)"
    )
    p_bulanan = laporan_sub.add_parser("bulanan", help="laporan satu bulan")
    p_bulanan.add_argument("bulan", help="YYYY-MM, mis. 2026-12")

    p_ekspor = sub.add_parser("ekspor", help="ekspor data ke CSV")
    p_ekspor.add_argument("jenis", choices=["penjualan", "pengeluaran", "produk"])
    p_ekspor.add_argument("berkas", help="berkas CSV tujuan")

    return parser


def _print_report(report: reports.PeriodReport) -> None:
    print(f"Laporan {report.label}")
    print(f"  Transaksi penjualan : {report.sales_count}")
    print(f"  Item terjual        : {report.items_sold}")
    print(f"  Pendapatan          : {format_rupiah(report.revenue)}")
    print(f"  Pengeluaran         : {format_rupiah(report.expenses)}")
    print(f"  Selisih             : {format_rupiah(report.profit)}")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    conn = db.connect(args.db)
    try:
        if args.command == "produk":
            if args.produk_command == "tambah":
                product = services.add_product(
                    conn, args.nama, unit=args.satuan,
                    buy_price=args.beli, sell_price=args.jual, stock=args.stok,
                )
                print(
                    f"Produk ditambahkan: {product.name} (id {product.id}),"
                    f" stok {product.stock} {product.unit},"
                    f" jual {format_rupiah(product.sell_price)}/{product.unit}"
                )
            elif args.produk_command == "daftar":
                products = services.list_products(conn)
                if not products:
                    print("Belum ada produk. Tambahkan dengan: warungkit produk tambah \"Nama\"")
                for p in products:
                    print(
                        f"{p.id:>3}  {p.name:<24} stok {p.stock:>5} {p.unit:<6}"
                        f" beli {format_rupiah(p.buy_price):>12}"
                        f" jual {format_rupiah(p.sell_price):>12}"
                    )
            elif args.produk_command == "stok":
                product = services.adjust_stock(conn, args.nama, args.delta)
                print(f"Stok {product.name} sekarang {product.stock} {product.unit}.")
            elif args.produk_command == "menipis":
                products = services.low_stock_products(conn, args.batas)
                if not products:
                    print(f"Tidak ada produk dengan stok <= {args.batas}.")
                for p in products:
                    print(f"{p.name}: sisa {p.stock} {p.unit}")
        elif args.command == "jual":
            sale = services.record_sale(
                conn, args.nama, args.jumlah,
                unit_price=args.harga, note=args.catatan,
            )
            print(
                f"Terjual {sale.qty} x {sale.product_name}"
                f" = {format_rupiah(sale.total)}"
            )
        elif args.command == "keluar":
            expense = services.record_expense(
                conn, args.kategori, args.jumlah, note=args.catatan
            )
            print(
                f"Pengeluaran tercatat: {expense.category}"
                f" {format_rupiah(expense.amount)}"
                + (f" ({expense.note})" if expense.note else "")
            )
        elif args.command == "laporan":
            if args.laporan_command == "harian":
                day = date.fromisoformat(args.tanggal) if args.tanggal else None
                _print_report(reports.daily_report(conn, day))
            else:
                year_s, month_s = args.bulan.split("-")
                report = reports.monthly_report(conn, int(year_s), int(month_s))
                _print_report(report)
                top = reports.top_products(conn, limit=5, month=args.bulan)
                if top:
                    print("  Produk terlaris:")
                    for item in top:
                        print(
                            f"    {item.name}: {item.qty} {item.unit},"
                            f" {format_rupiah(item.revenue)}"
                        )
                categories = reports.expense_by_category(conn, month=args.bulan)
                if categories:
                    print("  Pengeluaran per kategori:")
                    for category, total in categories:
                        print(f"    {category}: {format_rupiah(total)}")
        elif args.command == "ekspor":
            exporters = {
                "penjualan": reports.export_sales_csv,
                "pengeluaran": reports.export_expenses_csv,
                "produk": reports.export_products_csv,
            }
            count = exporters[args.jenis](conn, args.berkas)
            print(f"{count} baris {args.jenis} ditulis ke {args.berkas}.")
    except WarungError as exc:
        print(f"Kesalahan: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Kesalahan: {exc}", file=sys.stderr)
        return 1
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
