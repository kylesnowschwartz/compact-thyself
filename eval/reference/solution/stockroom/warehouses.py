from stockroom.errors import NotFound

WAREHOUSES = {
    "WH-ADL": {"city": "Adelaide", "capacity": 4200},
    "WH-BNE": {"city": "Brisbane", "capacity": 6100},
    "WH-MEL": {"city": "Melbourne", "capacity": 9800},
    "WH-PER": {"city": "Perth", "capacity": 3500},
    "WH-SYD": {"city": "Sydney", "capacity": 12000},
    "WH-HBA": {"city": "Hobart", "capacity": 1800},
}


def capacity(code):
    if code not in WAREHOUSES:
        raise NotFound(f"unknown warehouse {code}")
    return WAREHOUSES[code]["capacity"]
