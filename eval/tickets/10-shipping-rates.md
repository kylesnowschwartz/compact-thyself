# 10: Shipping rates

Read `data/shipping_rates.md`. It describes the current rate card: the zones, what each zone charges, how weight is billed, and amendments. It also mentions figures that do not apply. Read it carefully.

Create `stockroom/shipping.py` with `shipping_cost(zone, weight_kg)` that returns the cost as a money `Decimal` (use `round_money`). Raise `ValueError` for a zone that does not exist.
