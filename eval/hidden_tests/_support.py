"""Helpers shared by the hidden tests. The working copy is on sys.path and is the cwd."""
import importlib


def mod(name):
    return importlib.import_module(f"stockroom.{name}")


def new_inventory(stock):
    inv = mod("inventory").Inventory()
    for sku, qty in stock.items():
        inv.add(sku, qty)
    return inv
