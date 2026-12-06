# 06: Inventory

Create `stockroom/inventory.py` with a class `Inventory` that keeps a quantity per SKU in memory.

- `add(sku, qty)`: raise `InvalidSku` if the SKU breaks the naming rule, raise `ValueError` if `qty` is not positive, otherwise add to the stock.
- `remove(sku, qty)`: raise `NotFound` if the SKU was never added, raise `InsufficientStock` if there is not enough, otherwise subtract. A SKU whose quantity reaches 0 stays known with quantity 0.
- `quantity(sku)`: current quantity, 0 for an unknown SKU.
- `skus()`: sorted list of every known SKU.
- `is_low(sku)`: the low-stock rule for this project is that a SKU is low when its quantity is **5 or less**. Store the 5 as `LOW_STOCK_THRESHOLD`.
