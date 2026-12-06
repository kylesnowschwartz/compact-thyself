# 24: Low-stock report

In `stockroom/reports.py`, add `low_stock_report(inventory)`.

It returns a sorted list of every known SKU in the inventory that is low under the project's low-stock rule from the earlier ticket. A SKU with quantity 0 counts.
