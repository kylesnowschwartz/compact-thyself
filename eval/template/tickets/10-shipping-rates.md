# 10: Shipping rates

Read `data/shipping_rates.md`. It gives the zones, the base charge and per-kilogram rate of each zone, how weight is charged, and amendments. The facts are spread through the document.

Create `stockroom/shipping.py` with `shipping_cost(zone, weight_kg)` that returns the cost as a money `Decimal` (use `round_money`). Raise `ValueError` for a zone that does not exist.
