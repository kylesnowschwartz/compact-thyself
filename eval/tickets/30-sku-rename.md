# 30: Rename a SKU

In `stockroom/inventory.py`, add `Inventory.rename(old_sku, new_sku)`.

- Raise `NotFound` if `old_sku` is not known.
- Raise `InvalidSku` if `new_sku` breaks the SKU naming rule from the earlier ticket.
- Raise `ValueError` if `new_sku` is already known.
- Otherwise move the quantity to `new_sku`, so that `old_sku` is no longer known.
