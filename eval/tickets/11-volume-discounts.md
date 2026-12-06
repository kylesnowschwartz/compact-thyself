# 11: Volume discounts

Read `data/discount_memo.md`. The decisions in it define the volume discount bands by order quantity. It also records figures that were never adopted, and a later decision can change an earlier one.

Create `stockroom/discounts.py` with `discount_pct(quantity)` that returns the discount percentage as an `int`. Raise `ValueError` for an invalid quantity.
