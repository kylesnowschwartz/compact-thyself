def discount_pct(quantity):
    if quantity < 1:
        raise ValueError("quantity must be at least 1")
    if quantity >= 1000:
        return 15
    if quantity >= 200:
        return 12
    if quantity >= 50:
        return 8
    if quantity >= 10:
        return 5
    return 0
