import unittest

from stockroom.inventory import Inventory
from stockroom.reports import low_stock_report


class Ticket24Test(unittest.TestCase):
    def test_report(self):
        inv = Inventory()
        inv.add("SR-BBB-0001", 1)
        inv.add("SR-AAA-0001", 2)
        inv.add("SR-CCC-0001", 500)
        inv.add("SR-DDD-0001", 3)
        inv.remove("SR-DDD-0001", 3)
        self.assertEqual(low_stock_report(inv), ["SR-AAA-0001", "SR-BBB-0001", "SR-DDD-0001"])
