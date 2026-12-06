import re

SKU_PATTERN = re.compile(r"SR-[A-Z]{3}-[0-9]{4}")


def validate_sku(text):
    return isinstance(text, str) and SKU_PATTERN.fullmatch(text) is not None
