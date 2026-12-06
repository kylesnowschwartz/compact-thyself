from stockroom.errors import NotFound

LEAD_TIMES = {
    "S0050": 12,
    "S0112": 21,
    "S0480": 9,
    "S0721": 17,
    "S0905": 28,
    "S1200": 5,
    "S1544": 30,
}


def lead_time_days(supplier_id):
    if supplier_id not in LEAD_TIMES:
        raise NotFound(f"unknown supplier {supplier_id}")
    return LEAD_TIMES[supplier_id]
