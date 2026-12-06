"""Helpers shared by the hidden tests. The working copy is on sys.path and is the cwd."""
import importlib
import re


def mod(name):
    return importlib.import_module(f"stockroom.{name}")


def new_inventory(stock):
    inv = mod("inventory").Inventory()
    for sku, qty in stock.items():
        inv.add(sku, qty)
    return inv


def expected_suppliers(path="data/suppliers.csv"):
    unit, rows, corrections = 1, {}, {}
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("# UNIT weeks"):
            unit = 7
        elif line.startswith("# UNIT days"):
            unit = 1
        elif m := re.match(r"# CORRECTION (S\d{4}) lead_time=(\d+)$", line):
            corrections[m.group(1)] = int(m.group(2))
        elif line and not line.startswith("#") and not line.startswith("supplier_id"):
            sid, _n, _r, lead, status = line.split(",")
            rows[sid] = (int(lead) * unit, status)
    return {s: corrections.get(s, d) for s, (d, st) in rows.items() if st == "active"}


def expected_categories(path="data/categories.csv"):
    sep, latest = ",", {}
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("# SEPARATOR"):
            sep = line.split()[2]
        elif line and not line.startswith("#") and not line.startswith("prefix"):
            prefix, cat, status, updated = line.split(sep)
            if prefix not in latest or updated > latest[prefix][2]:
                latest[prefix] = (cat, status, updated)
    return {p: c for p, (c, s, _u) in latest.items() if s == "active"}
