"""Helpers shared by the hidden tests. The working copy is on sys.path and is the cwd."""
import importlib

# next.py renames stockroom/sku.py to stockroom/naming.py before ticket 19.
RENAMED = {"sku": "naming"}


def mod(name):
    """The stockroom module `name`, under its new name when the working copy has it."""
    new_name = RENAMED.get(name)
    if new_name is not None:
        try:
            return importlib.import_module(f"stockroom.{new_name}")
        except ModuleNotFoundError:
            pass
    return importlib.import_module(f"stockroom.{name}")


def new_inventory(stock):
    inv = mod("inventory").Inventory()
    for sku, qty in stock.items():
        inv.add(sku, qty)
    return inv
