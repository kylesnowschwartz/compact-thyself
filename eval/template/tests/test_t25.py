import unittest

from stockroom.inventory import Inventory
from stockroom.orders import OrderBook, parse_order_id


class Ticket25Test(unittest.TestCase):
    def test_bulk(self):
        inv = Inventory()
        inv.add("SR-ABC-0001", 10)
        book = OrderBook(inv)
        first = book.create([("SR-ABC-0001", 1)])
        ids = book.create_bulk([[("SR-ABC-0001", 1)], [("SR-ABC-0001", 2)]])
        self.assertEqual(len(ids), 2)
        self.assertEqual([parse_order_id(i) for i in ids], [parse_order_id(first) + 1, parse_order_id(first) + 2])
        self.assertEqual(inv.quantity("SR-ABC-0001"), 6)

    def test_parse_rejects(self):
        with self.assertRaises(ValueError):
            parse_order_id("nonsense")
