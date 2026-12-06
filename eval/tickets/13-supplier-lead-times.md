# 13: Supplier lead times

Read `data/supplier_notes.md`. It says which suppliers we use and how long each takes to deliver. Lead times are given in different units and wordings, some entries are corrected later, and some suppliers stop being ours. It also mentions figures that do not count.

Create `stockroom/suppliers.py`:

- `LEAD_TIMES`: a dict from supplier id (such as `"S0050"`) to lead time in **days** (`int`), with exactly our current suppliers.
- `lead_time_days(supplier_id)`: the lead time; raise `NotFound` for an id that is not a current supplier.
