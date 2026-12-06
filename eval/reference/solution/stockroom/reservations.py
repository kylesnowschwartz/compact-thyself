import time

from stockroom.errors import InsufficientStock, NotFound, ReservationExpired


class Reservations:
    def __init__(self, inventory, clock=time.monotonic):
        self.inventory = inventory
        self.clock = clock
        self._held = {}
        self._next = 1

    def reserve(self, sku, qty, ttl_seconds):
        if self.inventory.quantity(sku) < qty:
            raise InsufficientStock(f"not enough {sku}")
        res_id = f"RES-{self._next}"
        self._next += 1
        self._held[res_id] = (sku, qty, self.clock() + ttl_seconds)
        return res_id

    def confirm(self, res_id):
        if res_id not in self._held:
            raise NotFound(f"unknown reservation {res_id}")
        sku, qty, expires = self._held.pop(res_id)
        if self.clock() > expires:
            raise ReservationExpired(f"reservation {res_id} expired")
        self.inventory.remove(sku, qty)
