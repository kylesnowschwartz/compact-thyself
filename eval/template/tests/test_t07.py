import unittest

from stockroom.errors import InsufficientStock
from stockroom.inventory import Inventory
from stockroom.orders import OrderBook


class Ticket07Test(unittest.TestCase):
    def test_create(self):
        inv = Inventory()
        inv.add("SR-ABC-0001", 10)
        book = OrderBook(inv)
        self.assertEqual(book.create([("SR-ABC-0001", 3)]), "ORD-000001")
        self.assertEqual(book.create([("SR-ABC-0001", 3)]), "ORD-000002")
        self.assertEqual(inv.quantity("SR-ABC-0001"), 4)
        self.assertEqual(book.orders["ORD-000001"], [("SR-ABC-0001", 3)])

    def test_all_or_nothing(self):
        inv = Inventory()
        inv.add("SR-ABC-0001", 10)
        inv.add("SR-ABC-0002", 1)
        book = OrderBook(inv)
        with self.assertRaises(InsufficientStock):
            book.create([("SR-ABC-0001", 3), ("SR-ABC-0002", 2)])
        self.assertEqual(inv.quantity("SR-ABC-0001"), 10)
