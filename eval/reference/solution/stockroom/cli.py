import datetime as dt
import json
import os
import sys

from stockroom.config import get_port
from stockroom.inventory import Inventory
from stockroom.reports import low_stock_report, render_report_header

VERSION = "0.1.0"


def main(argv, out=None, today=None):
    out = out or sys.stdout
    if not argv:
        print("usage: stockroom <command>", file=out)
        return 2
    command = argv[0]
    if command == "version":
        print(f"stockroom {VERSION}", file=out)
        return 0
    if command == "port":
        print(get_port(os.environ), file=out)
        return 0
    if command == "low":
        with open(argv[1], encoding="utf-8") as fh:
            stock = json.load(fh)
        inventory = Inventory()
        for sku, qty in stock.items():
            if qty > 0:
                inventory.add(sku, qty)
            else:
                inventory.add(sku, 1)
                inventory.remove(sku, 1)
        print(render_report_header("Low stock", today or dt.date.today()), file=out)
        for sku in low_stock_report(inventory):
            print(f"{sku} {inventory.quantity(sku)}", file=out)
        return 0
    print(f"unknown command: {command}", file=out)
    return 2
