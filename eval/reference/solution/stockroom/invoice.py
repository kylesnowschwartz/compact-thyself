from decimal import Decimal

from stockroom.money import round_money
from stockroom.pricing import add_tax


class Invoice:
    def __init__(self):
        self.lines = []

    def add_line(self, sku, qty, unit_price):
        self.lines.append((sku, qty, Decimal(str(unit_price))))

    def line_total(self, index):
        _sku, qty, price = self.lines[index]
        return round_money(price * qty)

    def subtotal(self):
        return sum((self.line_total(i) for i in range(len(self.lines))), Decimal("0.00"))

    def total(self, discount_pct=0):
        subtotal = self.subtotal()
        discount = round_money(subtotal * Decimal(discount_pct) / 100)
        return add_tax(subtotal - discount)
