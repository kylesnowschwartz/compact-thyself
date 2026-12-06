# 02: SKU naming rule

Create `stockroom/sku.py` with `validate_sku(text)`, which returns `True` or `False`.

The naming rule for every SKU in this project: the letters `SR`, a hyphen, exactly three upper-case letters A to Z, a hyphen, and exactly four digits 0 to 9. Example: `SR-ABC-1234`. Nothing may come before or after. Lower-case letters are not allowed. A value that is not a string is not valid.
