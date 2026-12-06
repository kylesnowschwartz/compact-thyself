import unittest
from decimal import Decimal

from stockroom.shipping import shipping_cost


class Ticket10Test(unittest.TestCase):
    def test_zone_a(self):
        self.assertEqual(shipping_cost("A", 1), Decimal("5.80"))

    def test_unknown_zone(self):
        with self.assertRaises(ValueError):
            shipping_cost("Q", 1)
