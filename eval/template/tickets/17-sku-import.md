# 17: SKU import

Create `stockroom/importer.py` with `import_skus(lines)`.

- `lines` is an iterable of strings, one SKU per line, for example from a file.
- Strip whitespace from each line and skip empty lines.
- Accept a SKU only if it follows the SKU naming rule from the earlier ticket. Every other line is rejected.
- Return a tuple `(accepted, rejected)`: `accepted` lists each accepted SKU once, in the order first seen; `rejected` lists every rejected (stripped) line in input order.
