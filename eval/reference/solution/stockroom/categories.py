CATEGORIES = {
    "ELC": "electronics",
    "APP": "apparel",
    "FUR": "furniture",
    "TOY": "toys",
    "GRO": "grocery",
    "BOK": "books",
    "HOM": "homewares",
}


def category_for(sku):
    return CATEGORIES.get(sku[3:6], "general")
