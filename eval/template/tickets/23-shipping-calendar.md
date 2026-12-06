# 23: Shipping calendar

Read `data/ops_calendar.log`. The `svc=ops` lines say which days goods ship in 2027: the normal working days, closures, cancelled closures, and extra opened days. They are spread through the log and use several wordings.

Create `stockroom/shipping_calendar.py` with `is_shipping_day(day)` that takes a `datetime.date` in 2027 and returns `True` or `False`.
