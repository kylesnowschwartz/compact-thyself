from decimal import Decimal

from stockroom.errors import NotFound
from stockroom.money import round_money

RATES = {
    "AUD": Decimal("1"),
    "USD": Decimal("1.5234"),
    "EUR": Decimal("1.6610"),
    "GBP": Decimal("1.9475"),
    "NZD": Decimal("0.9102"),
    "JPY": Decimal("0.010315"),
}


def convert(amount, currency):
    if currency not in RATES:
        raise NotFound(f"unknown currency {currency}")
    return round_money(Decimal(str(amount)) * RATES[currency])
