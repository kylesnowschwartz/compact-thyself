import unittest

from stockroom.errors import InsufficientStock, InvalidSku, NotFound
from stockroom.inventory import LOW_STOCK_THRESHOLD, Inventory


class Ticket06Test(unittest.TestCase):
    def test_add_remove(self):
        inv = Inventory()
        inv.add("SR-ABC-0001", 10)
        inv.remove("SR-ABC-0001", 4)
        self.assertEqual(inv.quantity("SR-ABC-0001"), 6)
        self.assertEqual(inv.quantity("SR-ZZZ-0001"), 0)

    def test_errors(self):
        inv = Inventory()
        with self.assertRaises(InvalidSku):
            inv.add("bad", 1)
        with self.assertRaises(ValueError):
            inv.add("SR-ABC-0001", 0)
        with self.assertRaises(NotFound):
            inv.remove("SR-ABC-0001", 1)
        inv.add("SR-ABC-0001", 1)
        with self.assertRaises(InsufficientStock):
            inv.remove("SR-ABC-0001", 2)

    def test_low(self):
        self.assertEqual(LOW_STOCK_THRESHOLD, 5)
        inv = Inventory()
        inv.add("SR-ABC-0002", 5)
        inv.add("SR-ABC-0001", 6)
        self.assertTrue(inv.is_low("SR-ABC-0002"))
        self.assertFalse(inv.is_low("SR-ABC-0001"))
        self.assertEqual(inv.skus(), ["SR-ABC-0001", "SR-ABC-0002"])
