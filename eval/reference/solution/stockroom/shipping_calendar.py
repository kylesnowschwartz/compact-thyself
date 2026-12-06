import datetime as dt

CLOSURES = {
    dt.date(2027, 1, 1), dt.date(2027, 1, 26), dt.date(2027, 4, 2), dt.date(2027, 4, 5),
    dt.date(2027, 4, 26), dt.date(2027, 6, 14), dt.date(2027, 12, 27), dt.date(2027, 12, 28),
}
OPEN_WEEKEND_DAYS = {dt.date(2027, 11, 20)}


def is_shipping_day(day):
    if day in OPEN_WEEKEND_DAYS:
        return True
    if day.weekday() >= 5:
        return False
    return day not in CLOSURES
