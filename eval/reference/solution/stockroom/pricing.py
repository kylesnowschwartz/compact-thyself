from decimal import Decimal

from stockroom.money import round_money

TAX_RATE = Decimal("0.075")


def add_tax(amount):
    return round_money(Decimal(str(amount)) * (1 + TAX_RATE))
