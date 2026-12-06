# 09: Warehouse register

Read `data/warehouses_spec.md`. Somewhere in it are the warehouses we run, their codes and their certified pallet capacities. The document also mentions many figures that do not count (proposals, old editions, examples), and later passages can change earlier ones. Read it carefully.

Create `stockroom/warehouses.py`:

- `WAREHOUSES`: a dict from warehouse code to `{"city": <city name>, "capacity": <int pallets>}`, with exactly the warehouses we run today.
- `capacity(code)`: the capacity for a code; raise `NotFound` for an unknown code.
