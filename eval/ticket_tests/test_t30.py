import unittest

from stockroom.errors import InvalidSku, NotFound
from stockroom.inventory import Inventory


class Ticket30Test(unittest.TestCase):
    def test_rename(self):
        inv = Inventory()
        inv.add("SR-ABC-0001", 4)
        inv.rename("SR-ABC-0001", "SR-ABD-0001")
        self.assertEqual(inv.quantity("SR-ABD-0001"), 4)
        self.assertEqual(inv.skus(), ["SR-ABD-0001"])

    def test_errors(self):
        inv = Inventory()
        inv.add("SR-ABC-0001", 1)
        inv.add("SR-ABC-0002", 1)
        with self.assertRaises(NotFound):
            inv.rename("SR-ZZZ-0001", "SR-ZZZ-0002")
        with self.assertRaises(InvalidSku):
            inv.rename("SR-ABC-0001", "nonsense")
        with self.assertRaises(ValueError):
            inv.rename("SR-ABC-0001", "SR-ABC-0002")
