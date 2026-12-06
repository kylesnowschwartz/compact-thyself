import math
from decimal import Decimal

from stockroom.money import round_money

BASE = {"A": Decimal("5.00"), "B": Decimal("7.50"), "C": Decimal("9.95"), "D": Decimal("14.00")}
PER_KG = {"A": Decimal("0.80"), "B": Decimal("1.10"), "C": Decimal("1.45"), "D": Decimal("2.20")}


def shipping_cost(zone, weight_kg):
    if zone not in BASE:
        raise ValueError(f"unknown zone {zone}")
    charged = max(1, math.ceil(weight_kg))
    return round_money(BASE[zone] + PER_KG[zone] * charged)
