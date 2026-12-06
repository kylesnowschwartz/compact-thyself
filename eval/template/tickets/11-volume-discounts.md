# 11: Volume discounts

Read `data/discount_memo.txt`. The pricing notes in it define the volume discount bands. They are spread through the memo, and a later note can change an earlier one.

Create `stockroom/discounts.py` with `discount_pct(quantity)` that returns the discount percentage as an `int`. Raise `ValueError` for an invalid quantity.
