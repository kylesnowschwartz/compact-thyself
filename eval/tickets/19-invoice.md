# 19: Invoice lines

Create `stockroom/invoice.py` with a class `Invoice`.

- `add_line(sku, qty, unit_price)`: store a line. `unit_price` may be a `str`, `int`, `float` or `Decimal`; keep it exact (convert through `str`).
- `line_total(index)`: quantity times unit price for that line, rounded with the money rounding rule from the earlier ticket.
- `subtotal()`: the sum of all line totals as a `Decimal` (`Decimal("0.00")` for an empty invoice).
