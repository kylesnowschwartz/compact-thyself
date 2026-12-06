import datetime as dt

DATE_FORMAT = "%d/%m/%Y"


def format_date(day):
    return day.strftime(DATE_FORMAT)


def parse_date(text):
    return dt.datetime.strptime(text, DATE_FORMAT).date()
