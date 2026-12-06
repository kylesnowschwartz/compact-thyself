# 09: Warehouse register

Read `data/warehouses_spec.md`. It describes the warehouses, their codes and their rated pallet capacities. The facts are spread through the whole document, and later sections can change earlier ones.

Create `stockroom/warehouses.py`:

- `WAREHOUSES`: a dict from warehouse code to `{"city": <city name>, "capacity": <int pallets>}`, with exactly the active warehouses.
- `capacity(code)`: the capacity for a code; raise `NotFound` for an unknown code.
