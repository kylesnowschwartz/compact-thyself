# 13: Supplier lead times

Read `data/suppliers.csv`. Besides the data rows it has comment lines (starting with `#`) that change how rows are read. Comment lines appear throughout the file, not only at the top.

Create `stockroom/suppliers.py`:

- `load_suppliers(path="data/suppliers.csv")`: read the file and return a dict from supplier id to lead time in **days** (`int`), with only current suppliers, following every comment rule in the file.
- `lead_time_days(supplier_id, suppliers)`: look up a supplier in that dict; raise `NotFound` if it is missing.
