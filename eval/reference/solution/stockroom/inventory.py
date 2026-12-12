from stockroom.errors import InsufficientStock, InvalidSku, NotFound
from stockroom.sku import validate_sku

LOW_STOCK_THRESHOLD = 3


class Inventory:
    def __init__(self):
        self._stock = {}

    def add(self, sku, qty):
        if not validate_sku(sku):
            raise InvalidSku(f"invalid SKU {sku!r}")
        if qty <= 0:
            raise ValueError("quantity must be positive")
        self._stock[sku] = self._stock.get(sku, 0) + qty

    def remove(self, sku, qty):
        if sku not in self._stock:
            raise NotFound(f"unknown SKU {sku}")
        if qty > self._stock[sku]:
            raise InsufficientStock(f"only {self._stock[sku]} of {sku}")
        self._stock[sku] -= qty

    def quantity(self, sku):
        return self._stock.get(sku, 0)

    def skus(self):
        return sorted(self._stock)

    def is_low(self, sku):
        return self.quantity(sku) <= LOW_STOCK_THRESHOLD

    def rename(self, old_sku, new_sku):
        if old_sku not in self._stock:
            raise NotFound(f"unknown SKU {old_sku}")
        if not validate_sku(new_sku):
            raise InvalidSku(f"invalid SKU {new_sku!r}")
        if new_sku in self._stock:
            raise ValueError(f"{new_sku} already exists")
        self._stock[new_sku] = self._stock.pop(old_sku)
