from stockroom.errors import NotFound

LEGACY_REASONS = {
    "L01": "damaged in transit",
    "L02": "wrong item sent",
    "L03": "item not as described",
    "L04": "arrived late",
    "L05": "customer changed mind",
    "L06": "duplicate order",
    "L07": "missing parts",
    "L08": "quality issue",
}


def reason_text(code):
    if code not in LEGACY_REASONS:
        raise NotFound(f"unknown reason {code}")
    return LEGACY_REASONS[code]
