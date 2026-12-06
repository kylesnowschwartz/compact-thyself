# 25: Bulk orders and order ids

In `stockroom/orders.py`:

- Add `OrderBook.create_bulk(batches)`: `batches` is a list of line lists. Create one order per batch, in order, and return the list of order ids. Ids continue the same sequence as `create`.
- Add a module function `parse_order_id(text)` that returns the sequence number of an order id as an `int`, and raises `ValueError` for text that is not an order id in the project's order id format.
