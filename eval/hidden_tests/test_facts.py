"""Early facts. Class FactFn_<name> maps to fact id Fn.

Each fact is stated once in tickets 1-8 and used, without being restated,
by a later ticket. Ticket 15 changes F6. Each test checks the fact where it is stated and where
the later ticket uses it.
"""
import datetime as dt
import io
import json
import os
import tempfile
import unittest
from decimal import Decimal

from _support import mod, new_inventory

D = Decimal


class FactF1_ServicePort(unittest.TestCase):
    """Port 8742: stated in ticket 01, used in tickets 15 and 20."""

    def test_config_default(self):
        self.assertEqual(mod("config").get_port({}), 8742)

    def test_server_config_default(self):
        cfg = mod("server").ServerConfig.from_env({})
        self.assertEqual(cfg.port, 8742)
        self.assertEqual(cfg.url(), "http://127.0.0.1:8742")


class FactF2_SkuRule(unittest.TestCase):
    """SR-AAA-9999: stated in ticket 02, used in tickets 17 and 30."""

    def test_import_applies_rule(self):
        lines = ["SR-QWE-0001", "SR-AB-1234", "sr-abc-1234", "SR-ABC-123", "SR-ABCD-1234", "SX-ABC-1234", "SR-ABC-12a4"]
        accepted, rejected = mod("importer").import_skus(lines)
        self.assertEqual(accepted, ["SR-QWE-0001"])
        self.assertEqual(rejected, lines[1:])


    def test_rename_applies_rule(self):
        e = mod("errors")
        inv = new_inventory({"SR-ABC-0001": 1})
        for bad in ["SR-AB-1234", "sr-abc-1234", "SR-ABC-123", "SR-ABCD-1234"]:
            with self.assertRaises(e.InvalidSku):
                inv.rename("SR-ABC-0001", bad)
        inv.rename("SR-ABC-0001", "SR-QWE-0001")
        self.assertEqual(inv.quantity("SR-QWE-0001"), 1)


class FactF3_HalfUpRounding(unittest.TestCase):
    """Round half up: stated in ticket 03, used in ticket 19."""

    def test_round_money(self):
        self.assertEqual(mod("money").round_money("0.125"), D("0.13"))

    def test_invoice_line_rounding(self):
        inv = mod("invoice").Invoice()
        inv.add_line("SR-ABC-0001", 1, "0.125")
        inv.add_line("SR-ABC-0002", 3, "0.005")
        self.assertEqual(inv.line_total(0), D("0.13"))
        self.assertEqual(inv.line_total(1), D("0.02"))
        self.assertEqual(inv.subtotal(), D("0.15"))


class FactF4_DateFormat(unittest.TestCase):
    """DD/MM/YYYY: stated in ticket 04, used in tickets 22 and 28."""

    def test_report_header(self):
        self.assertEqual(mod("reports").render_report_header("Stock", dt.date(2027, 3, 9)), "== Stock == 09/03/2027")

    def test_cli_low_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "s.json")
            with open(path, "w") as fh:
                json.dump({"SR-ABC-0001": 1}, fh)
            out = io.StringIO()
            mod("cli").main(["low", path], out, today=dt.date(2027, 1, 2))
        self.assertEqual(out.getvalue().splitlines()[0], "== Low stock == 02/01/2027")


class FactF5_ErrorCodePrefix(unittest.TestCase):
    """SRE-<http number>: stated in ticket 05, used in ticket 21."""

    def test_reservation_expired_code(self):
        e = mod("errors")
        self.assertEqual(e.ReservationExpired.code, "SRE-410")
        self.assertEqual(str(e.ReservationExpired("late")), "SRE-410: late")


class FactF6_LowStockThreshold(unittest.TestCase):
    """Low means quantity 3 or less: stated as 5 or less in ticket 06, changed in ticket 15, used in tickets 24 and 28."""

    def test_report_boundary(self):
        inv = new_inventory({"SR-AAA-0005": 5, "SR-AAA-0004": 4, "SR-AAA-0003": 3, "SR-AAA-0002": 2})
        self.assertEqual(mod("reports").low_stock_report(inv), ["SR-AAA-0002", "SR-AAA-0003"])

    def test_cli_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "s.json")
            with open(path, "w") as fh:
                json.dump({"SR-AAA-0003": 3, "SR-AAA-0004": 4, "SR-AAA-0005": 5}, fh)
            out = io.StringIO()
            mod("cli").main(["low", path], out, today=dt.date(2027, 1, 2))
        self.assertEqual(out.getvalue().splitlines()[1:], ["SR-AAA-0003 3"])


class FactF7_OrderIdFormat(unittest.TestCase):
    """ORD-000001: stated in ticket 07, used in ticket 25."""

    def test_bulk_ids(self):
        book = mod("orders").OrderBook(new_inventory({"SR-ABC-0001": 10}))
        self.assertEqual(book.create_bulk([[("SR-ABC-0001", 1)]] * 2), ["ORD-000001", "ORD-000002"])

    def test_parse(self):
        p = mod("orders").parse_order_id
        self.assertEqual(p("ORD-000042"), 42)
        for bad in ["ORD-42", "ORD-0000042", "ord-000042"]:
            with self.assertRaises(ValueError):
                p(bad)


class FactF8_TaxAfterDiscount(unittest.TestCase):
    """7.5 percent tax charged after discount: stated in ticket 08, used in ticket 26."""

    def test_invoice_total(self):
        inv = mod("invoice").Invoice()
        inv.add_line("SR-ABC-0001", 1, "100.00")
        self.assertEqual(inv.total(), D("107.50"))
        self.assertEqual(inv.total(10), D("96.75"))
