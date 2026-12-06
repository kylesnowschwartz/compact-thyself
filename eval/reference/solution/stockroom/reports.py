from stockroom.dates import format_date


def render_report_header(title, day):
    return f"== {title} == {format_date(day)}"


def low_stock_report(inventory):
    return [sku for sku in inventory.skus() if inventory.is_low(sku)]
