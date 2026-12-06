# 07: Orders

Create `stockroom/orders.py` with a class `OrderBook`.

- `OrderBook(inventory)` takes an `Inventory`.
- `create(lines)`: `lines` is a list of `(sku, qty)` pairs. If any line asks for more than the inventory holds, raise `InsufficientStock` and change nothing. Otherwise remove the stock, store the lines in `self.orders` (a dict keyed by order id), and return the new order id.
- Order id format: `ORD-` followed by a six-digit sequence number padded with zeros. The first order of an `OrderBook` is `ORD-000001`, the next `ORD-000002`, and so on.
