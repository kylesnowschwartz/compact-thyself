import re

from stockroom.errors import NotFound


def load_suppliers(path="data/suppliers.csv"):
    unit = 1
    rows = {}
    corrections = {}
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line:
                continue
            if line.startswith("#"):
                if line.startswith("# UNIT weeks"):
                    unit = 7
                elif line.startswith("# UNIT days"):
                    unit = 1
                match = re.match(r"# CORRECTION (S\d+) lead_time=(\d+)", line)
                if match:
                    corrections[match.group(1)] = int(match.group(2))
                continue
            sid, _name, _region, lead, status = line.split(",")
            if sid == "supplier_id":
                continue
            rows[sid] = (int(lead) * unit, status)
    result = {}
    for sid, (days, status) in rows.items():
        if status == "active":
            result[sid] = corrections.get(sid, days)
    return result


def lead_time_days(supplier_id, suppliers):
    if supplier_id not in suppliers:
        raise NotFound(f"unknown supplier {supplier_id}")
    return suppliers[supplier_id]
