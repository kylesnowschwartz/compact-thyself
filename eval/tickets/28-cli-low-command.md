# 28: `low` command

Add a `low` command to the command-line tool: `python3 -m stockroom low <stock.json>`.

- `<stock.json>` holds a JSON object from SKU to quantity, for example `{"SR-ABC-1234": 3}`. A quantity of 0 is allowed and means the SKU is known but out of stock.
- Load it into an `Inventory`, then print the report header with the title `Low stock` and today's date, then one line `<sku> <quantity>` for each SKU in the low-stock report, in the report's order. Return 0.
- Give `main` a third keyword argument, `today=None`: the date to use in the header; `None` means `datetime.date.today()`.
