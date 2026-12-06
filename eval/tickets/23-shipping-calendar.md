# 23: Shipping calendar

Read `data/ops_calendar.log`. The operations lines in it say which days goods ship in 2027: the normal working days, closures, cancelled closures and extra opened days. They use several wordings, and other lines mention dates that do not count.

Create `stockroom/shipping_calendar.py` with `is_shipping_day(day)` that takes a `datetime.date` in 2027 and returns `True` or `False`.
