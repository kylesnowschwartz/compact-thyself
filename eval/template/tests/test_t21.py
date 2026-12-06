import unittest

from stockroom.errors import InsufficientStock, ReservationExpired, StockError
from stockroom.inventory import Inventory
from stockroom.reservations import Reservations


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


class Ticket21Test(unittest.TestCase):
    def setUp(self):
        self.inv = Inventory()
        self.inv.add("SR-ABC-0001", 10)
        self.clock = FakeClock()
        self.res = Reservations(self.inv, clock=self.clock)

    def test_confirm(self):
        rid = self.res.reserve("SR-ABC-0001", 4, 60)
        self.assertEqual(rid, "RES-1")
        self.assertEqual(self.inv.quantity("SR-ABC-0001"), 10)
        self.res.confirm(rid)
        self.assertEqual(self.inv.quantity("SR-ABC-0001"), 6)

    def test_expired(self):
        rid = self.res.reserve("SR-ABC-0001", 4, 60)
        self.clock.now += 61
        with self.assertRaises(ReservationExpired):
            self.res.confirm(rid)
        self.assertTrue(issubclass(ReservationExpired, StockError))
        self.assertEqual(self.inv.quantity("SR-ABC-0001"), 10)

    def test_insufficient(self):
        with self.assertRaises(InsufficientStock):
            self.res.reserve("SR-ABC-0001", 11, 60)
