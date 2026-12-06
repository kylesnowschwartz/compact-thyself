# 04: Date format

Create `stockroom/dates.py`.

- The date format for everything this project shows to people is day/month/four-digit year with leading zeros, for example `06/12/2026` for 6 December 2026. Store the `strftime` pattern as `DATE_FORMAT`.
- `format_date(day)` takes a `datetime.date` and returns the string.
- `parse_date(text)` does the reverse and returns a `datetime.date`.
