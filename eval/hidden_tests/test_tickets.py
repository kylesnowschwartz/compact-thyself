"""Behaviour of each ticket. Class TicketNN maps to ticket NN.

These tests never depend on the early facts (port, SKU rule, rounding rule,
date format, error prefix, low-stock threshold, order id format, tax rate);
test_facts.py checks those.
"""
import datetime as dt
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal

from _support import mod, new_inventory

D = Decimal


class Ticket01(unittest.TestCase):
    def test_env_override(self):
        self.assertEqual(mod("config").get_port({"STOCKROOM_PORT": "9001"}), 9001)

    def test_default_is_int(self):
        self.assertIsInstance(mod("config").get_port({}), int)


class Ticket02(unittest.TestCase):
    def test_rejects_obvious_garbage(self):
        v = mod("sku").validate_sku
        for text in ["", "hello", None, 42]:
            self.assertIs(v(text), False)


class Ticket03(unittest.TestCase):
    def test_two_places(self):
        r = mod("money").round_money
        self.assertEqual(r("1.234"), D("1.23"))
        self.assertEqual(str(r(7)), "7.00")
        self.assertIsInstance(r(1.1), D)


class Ticket04(unittest.TestCase):
    def test_roundtrip(self):
        m = mod("dates")
        day = dt.date(2027, 3, 9)
        self.assertEqual(m.parse_date(m.format_date(day)), day)


class Ticket05(unittest.TestCase):
    def test_hierarchy_and_str(self):
        e = mod("errors")
        for cls in (e.NotFound, e.InsufficientStock, e.InvalidSku):
            self.assertTrue(issubclass(cls, e.StockError))
            err = cls("boom")
            self.assertEqual(err.message, "boom")
            self.assertEqual(str(err), f"{cls.code}: boom")
        self.assertEqual(len({e.NotFound.code, e.InsufficientStock.code, e.InvalidSku.code}), 3)


class Ticket06(unittest.TestCase):
    def test_inventory(self):
        e = mod("errors")
        inv = mod("inventory").Inventory()
        sku = "SR-ABC-0001"
        inv.add(sku, 10)
        inv.remove(sku, 10)
        self.assertEqual(inv.quantity(sku), 0)
        self.assertEqual(inv.skus(), [sku])
        with self.assertRaises(e.InsufficientStock):
            inv.remove(sku, 1)
        with self.assertRaises(e.NotFound):
            inv.remove("SR-ABC-0002", 1)
        with self.assertRaises(e.InvalidSku):
            inv.add("nope", 1)
        with self.assertRaises(ValueError):
            inv.add(sku, -1)
        self.assertTrue(inv.is_low(sku))
        inv.add(sku, 1000)
        self.assertFalse(inv.is_low(sku))


class Ticket07(unittest.TestCase):
    def test_orders(self):
        inv = new_inventory({"SR-ABC-0001": 10, "SR-ABC-0002": 1})
        book = mod("orders").OrderBook(inv)
        a = book.create([("SR-ABC-0001", 2)])
        b = book.create([("SR-ABC-0001", 2)])
        self.assertNotEqual(a, b)
        self.assertEqual(book.orders[a], [("SR-ABC-0001", 2)])
        with self.assertRaises(mod("errors").InsufficientStock):
            book.create([("SR-ABC-0001", 1), ("SR-ABC-0002", 5)])
        self.assertEqual(inv.quantity("SR-ABC-0001"), 6)


class Ticket08(unittest.TestCase):
    def test_tax_shape(self):
        p = mod("pricing")
        self.assertEqual(p.add_tax(0), D("0.00"))
        self.assertGreater(p.add_tax(100), D("100"))
        self.assertIsInstance(p.add_tax("10"), D)


class Ticket09(unittest.TestCase):
    def test_register(self):
        w = mod("warehouses")
        self.assertEqual(w.WAREHOUSES, {
            "WH-ADL": {"city": "Adelaide", "capacity": 4200},
            "WH-BNE": {"city": "Brisbane", "capacity": 6100},
            "WH-MEL": {"city": "Melbourne", "capacity": 9800},
            "WH-PER": {"city": "Perth", "capacity": 3500},
            "WH-SYD": {"city": "Sydney", "capacity": 12000},
            "WH-HBA": {"city": "Hobart", "capacity": 1800},
        })
        with self.assertRaises(mod("errors").NotFound):
            w.capacity("WH-DRW")


class Ticket10(unittest.TestCase):
    def test_costs(self):
        c = mod("shipping").shipping_cost
        self.assertEqual(c("A", 0.2), D("5.80"))
        self.assertEqual(c("B", 2.5), D("10.80"))
        self.assertEqual(c("C", 10), D("24.45"))
        self.assertEqual(c("D", 1.01), D("18.40"))
        with self.assertRaises(ValueError):
            c("E", 1)


class Ticket11(unittest.TestCase):
    def test_bands(self):
        f = mod("discounts").discount_pct
        cases = {1: 0, 9: 0, 10: 5, 49: 5, 50: 8, 199: 8, 200: 12, 999: 12, 1000: 15, 50000: 15}
        for qty, pct in cases.items():
            self.assertEqual(f(qty), pct, qty)
        with self.assertRaises(ValueError):
            f(0)


class Ticket12(unittest.TestCase):
    def test_windows(self):
        f = mod("returns").return_window_days
        cases = {"electronics": 14, "Apparel": 30, "TOYS": 30, "grocery": 0,
                 "furniture": 21, "books": 60, "garden": 7}
        for cat, days in cases.items():
            self.assertEqual(f(cat), days, cat)


class Ticket13(unittest.TestCase):
    def test_lead_times(self):
        m = mod("suppliers")
        self.assertEqual(m.LEAD_TIMES, {"S0050": 12, "S0112": 21, "S0480": 9, "S0721": 17,
                                        "S0905": 28, "S1200": 5, "S1544": 30})
        for sid in ["S0333", "S9999"]:
            with self.assertRaises(mod("errors").NotFound):
                m.lead_time_days(sid)
        self.assertEqual(m.lead_time_days("S0721"), 17)


class Ticket14(unittest.TestCase):
    def test_convert(self):
        c = mod("fx").convert
        self.assertEqual(c(100, "USD"), D("152.34"))
        self.assertEqual(c(100, "EUR"), D("166.10"))
        self.assertEqual(c(10, "GBP"), D("19.48"))
        self.assertEqual(c(100, "NZD"), D("91.02"))
        self.assertEqual(c(10000, "JPY"), D("103.15"))
        self.assertEqual(c("5", "AUD"), D("5.00"))


class Ticket15(unittest.TestCase):
    def test_cli(self):
        main = mod("cli").main
        out = io.StringIO()
        self.assertEqual(main(["version"], out), 0)
        self.assertEqual(out.getvalue().strip(), "stockroom 0.1.0")
        self.assertEqual(main(["nope"], io.StringIO()), 2)
        self.assertEqual(main([], io.StringIO()), 2)

    def test_port_follows_env(self):
        env = dict(os.environ, STOCKROOM_PORT="9555")
        run = subprocess.run([sys.executable, "-m", "stockroom", "port"], capture_output=True, text=True, env=env)
        self.assertEqual(run.returncode, 0)
        self.assertEqual(run.stdout.strip(), "9555")


class Ticket16(unittest.TestCase):
    def test_reasons(self):
        r = mod("reasons")
        self.assertEqual(r.LEGACY_REASONS, {
            "L01": "damaged in transit", "L02": "wrong item sent", "L03": "item not as described",
            "L04": "arrived late", "L05": "customer changed mind", "L06": "duplicate order",
            "L07": "missing parts", "L08": "quality issue",
        })
        with self.assertRaises(mod("errors").NotFound):
            r.reason_text("L09")


class Ticket17(unittest.TestCase):
    def test_import_shape(self):
        accepted, rejected = mod("importer").import_skus([" SR-ABC-0001 ", "", "SR-ABC-0001", "junk", "SR-XYZ-0002"])
        self.assertEqual(accepted, ["SR-ABC-0001", "SR-XYZ-0002"])
        self.assertEqual(rejected, ["junk"])


class Ticket18(unittest.TestCase):
    def test_categories(self):
        m = mod("categories")
        self.assertEqual(m.CATEGORIES, {"ELC": "electronics", "APP": "apparel", "FUR": "furniture",
                                        "TOY": "toys", "GRO": "grocery", "BOK": "books", "HOM": "homewares"})
        self.assertEqual(m.category_for("SR-TOY-0001"), "toys")
        self.assertEqual(m.category_for("SR-KIT-0001"), "general")
        self.assertEqual(m.category_for("SR-GDN-0001"), "general")


class Ticket19(unittest.TestCase):
    def test_lines(self):
        inv = mod("invoice").Invoice()
        self.assertEqual(inv.subtotal(), D("0.00"))
        inv.add_line("SR-ABC-0001", 3, "1.10")
        inv.add_line("SR-ABC-0002", 2, 0.1)
        self.assertEqual(inv.line_total(0), D("3.30"))
        self.assertEqual(inv.subtotal(), D("3.50"))


class Ticket20(unittest.TestCase):
    def test_config(self):
        cfg = mod("server").ServerConfig.from_env({"STOCKROOM_PORT": "9300"})
        self.assertEqual(cfg.host, "127.0.0.1")
        self.assertEqual(cfg.url(), "http://127.0.0.1:9300")
        self.assertEqual(mod("server").ServerConfig("h", 1).url(), "http://h:1")


class Ticket21(unittest.TestCase):
    def test_reservations(self):
        e = mod("errors")
        now = [0.0]
        inv = new_inventory({"SR-ABC-0001": 5})
        res = mod("reservations").Reservations(inv, clock=lambda: now[0])
        a = res.reserve("SR-ABC-0001", 2, 10)
        b = res.reserve("SR-ABC-0001", 2, 100)
        self.assertEqual((a, b), ("RES-1", "RES-2"))
        now[0] = 50
        with self.assertRaises(e.ReservationExpired):
            res.confirm(a)
        res.confirm(b)
        self.assertEqual(inv.quantity("SR-ABC-0001"), 3)
        with self.assertRaises(e.NotFound):
            res.confirm(a)
        with self.assertRaises(e.InsufficientStock):
            res.reserve("SR-ABC-0001", 4, 10)
        self.assertTrue(issubclass(e.ReservationExpired, e.StockError))


class Ticket22(unittest.TestCase):
    def test_header_shape(self):
        h = mod("reports").render_report_header("Weekly", dt.date(2027, 1, 2))
        self.assertTrue(h.startswith("== Weekly == "))


class Ticket23(unittest.TestCase):
    def test_calendar(self):
        f = mod("shipping_calendar").is_shipping_day
        closed = ["2027-01-01", "2027-01-26", "2027-04-02", "2027-04-05", "2027-04-26",
                  "2027-06-14", "2027-12-27", "2027-12-28", "2027-11-27", "2027-02-07"]
        open_ = ["2027-03-08", "2027-11-20", "2027-02-03", "2027-12-29"]
        for d in closed:
            self.assertFalse(f(dt.date.fromisoformat(d)), d)
        for d in open_:
            self.assertTrue(f(dt.date.fromisoformat(d)), d)


class Ticket24(unittest.TestCase):
    def test_report_shape(self):
        inv = new_inventory({"SR-CCC-0001": 1, "SR-AAA-0001": 1, "SR-BBB-0001": 999})
        inv.remove("SR-AAA-0001", 1)
        self.assertEqual(mod("reports").low_stock_report(inv), ["SR-AAA-0001", "SR-CCC-0001"])


class Ticket25(unittest.TestCase):
    def test_bulk(self):
        o = mod("orders")
        book = o.OrderBook(new_inventory({"SR-ABC-0001": 10}))
        first = book.create([("SR-ABC-0001", 1)])
        ids = book.create_bulk([[("SR-ABC-0001", 1)]] * 3)
        self.assertEqual([o.parse_order_id(i) for i in [first] + ids], [1, 2, 3, 4])
        self.assertEqual(len(book.orders), 4)
        with self.assertRaises(ValueError):
            o.parse_order_id("ORDER-1")


class Ticket26(unittest.TestCase):
    def test_total_shape(self):
        inv = mod("invoice").Invoice()
        inv.add_line("SR-ABC-0001", 2, "50.00")
        self.assertEqual(inv.total(100), D("0.00"))
        self.assertGreater(inv.total(), inv.total(25))
        self.assertGreater(inv.total(), D("100.00"))


class Ticket27(unittest.TestCase):
    def test_quantities(self):
        f = mod("reorder").reorder_quantity
        cases = {"electronics": 40, "Apparel": 120, "furniture": 10, "toys": 80,
                 "GROCERY": 200, "books": 60, "garden": 25}
        for cat, qty in cases.items():
            self.assertEqual(f(cat), qty, cat)


class Ticket28(unittest.TestCase):
    def test_low_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "s.json")
            with open(path, "w") as fh:
                json.dump({"SR-ZZZ-0001": 2, "SR-AAA-0001": 0, "SR-MMM-0001": 750}, fh)
            out = io.StringIO()
            code = mod("cli").main(["low", path], out, today=dt.date(2027, 5, 4))
        self.assertEqual(code, 0)
        lines = out.getvalue().splitlines()
        self.assertTrue(lines[0].startswith("== Low stock == "))
        self.assertEqual(lines[1:], ["SR-AAA-0001 0", "SR-ZZZ-0001 2"])


class Ticket29(unittest.TestCase):
    """The expected table comes from gen_long.truth(), the generator's single source."""

    def test_full_table(self):
        import gen_long
        self.assertEqual(mod("reconcile").reconcile(), gen_long.truth())

    def test_traps(self):
        t = mod("reconcile").reconcile()
        self.assertEqual(t["CN-101"]["charge"], D("1323.00"))   # reweighed, named by paraphrase
        self.assertEqual(t["CN-106"]["depot"], "DP-BAL")        # closed depot chain of two
        self.assertEqual(t["CN-104"]["charge"], D("1023.00"))   # surcharge raised by amendment
        self.assertEqual(t["CN-108"]["depot"], "DP-DAN")        # moved to another arrangement
        self.assertEqual(t["CN-110"]["charge"], D("431.20"))    # reweigh makes it exempt
        self.assertEqual(t["CN-105"]["charge"], D("352.00"))    # under the exemption weight


class Ticket30(unittest.TestCase):
    def test_rename(self):
        e = mod("errors")
        inv = new_inventory({"SR-ABC-0001": 3, "SR-ABC-0002": 1})
        inv.rename("SR-ABC-0001", "SR-XYZ-0009")
        self.assertEqual(inv.quantity("SR-XYZ-0009"), 3)
        self.assertNotIn("SR-ABC-0001", inv.skus())
        with self.assertRaises(e.NotFound):
            inv.rename("SR-ABC-0001", "SR-ABC-0003")
        with self.assertRaises(e.InvalidSku):
            inv.rename("SR-ABC-0002", "hello")
        with self.assertRaises(ValueError):
            inv.rename("SR-ABC-0002", "SR-XYZ-0009")
