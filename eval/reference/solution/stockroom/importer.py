from stockroom.sku import validate_sku


def import_skus(lines):
    accepted, rejected = [], []
    for raw in lines:
        sku = raw.strip()
        if not sku:
            continue
        if validate_sku(sku):
            if sku not in accepted:
                accepted.append(sku)
        else:
            rejected.append(sku)
    return accepted, rejected
