# 21: Stock reservations

Add an error and a reservations module.

- In `stockroom/errors.py`, add `ReservationExpired(StockError)` with number 410, following the error code rule from the earlier ticket.
- Create `stockroom/reservations.py` with a class `Reservations(inventory, clock=time.monotonic)`. `clock` is a function that returns the current time in seconds.
- `reserve(sku, qty, ttl_seconds)`: raise `InsufficientStock` if the inventory has fewer than `qty`; otherwise record the reservation, which expires `ttl_seconds` after now, and return an id `RES-1`, `RES-2`, and so on. Reserving does not change the inventory.
- `confirm(res_id)`: raise `NotFound` for an unknown id. Remove the reservation. If it has expired (now is later than its expiry time), raise `ReservationExpired`; otherwise remove the stock from the inventory.
