# 03: Money rounding

Create `stockroom/money.py` with `round_money(value)`.

- It accepts an `int`, `float`, `str` or `Decimal` and returns a `Decimal` with exactly two decimal places.
- The rounding rule for all money in this project: round half up (away from zero at exactly half a cent). `0.125` becomes `0.13`, not `0.12`.
- Convert floats through `str()` first, so `2.675` becomes `2.68`.
