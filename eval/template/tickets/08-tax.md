# 08: Sales tax

Create `stockroom/pricing.py`.

- The sales tax rate for this project is **7.5 percent**. Store it as `TAX_RATE = Decimal("0.075")`.
- `add_tax(amount)` returns the amount plus tax as a `Decimal`, rounded with `round_money`.
- Tax is always charged on the amount after any discount, never before.
