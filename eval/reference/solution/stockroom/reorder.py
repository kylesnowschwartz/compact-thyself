QUANTITIES = {"electronics": 40, "apparel": 120, "furniture": 10, "toys": 80, "grocery": 200, "books": 60}
DEFAULT_QUANTITY = 25


def reorder_quantity(category):
    return QUANTITIES.get(category.lower(), DEFAULT_QUANTITY)
