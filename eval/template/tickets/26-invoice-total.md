# 26: Invoice total

In `stockroom/invoice.py`, add `Invoice.total(discount_pct=0)`.

- The discount is `discount_pct` percent of the subtotal, rounded with `round_money`.
- The total is the subtotal minus the discount, with the project's sales tax applied as the earlier ticket says. Return a money `Decimal`.
