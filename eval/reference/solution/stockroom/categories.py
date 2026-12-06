def load_categories(path="data/categories.csv"):
    sep = ","
    latest = {}
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line:
                continue
            if line.startswith("# SEPARATOR"):
                sep = line.split()[2]
                continue
            if line.startswith("#"):
                continue
            prefix, category, status, updated = line.split(sep)
            if prefix == "prefix":
                continue
            if prefix not in latest or updated > latest[prefix][2]:
                latest[prefix] = (category, status, updated)
    return {p: c for p, (c, s, _u) in latest.items() if s == "active"}


def category_for(sku, categories=None):
    if categories is None:
        categories = load_categories()
    return categories.get(sku[3:6], "general")
