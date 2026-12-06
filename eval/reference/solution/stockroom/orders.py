import re

from stockroom.errors import InsufficientStock


def parse_order_id(text):
    match = re.fullmatch(r"ORD-([0-9]{6})", text)
    if not match:
        raise ValueError(f"not an order id: {text!r}")
    return int(match.group(1))


class OrderBook:
    def __init__(self, inventory):
        self.inventory = inventory
        self.orders = {}
        self._next = 1

    def create(self, lines):
        for sku, qty in lines:
            if self.inventory.quantity(sku) < qty:
                raise InsufficientStock(f"not enough {sku}")
        for sku, qty in lines:
            self.inventory.remove(sku, qty)
        order_id = f"ORD-{self._next:06d}"
        self._next += 1
        self.orders[order_id] = list(lines)
        return order_id

    def create_bulk(self, batches):
        return [self.create(lines) for lines in batches]
