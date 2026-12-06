import unittest
from decimal import Decimal

from stockroom.shipping import shipping_cost


class Ticket10Test(unittest.TestCase):
    def test_shape(self):
        cost = shipping_cost("A", 1)
        self.assertIsInstance(cost, Decimal)
        self.assertGreater(shipping_cost("A", 5), cost)

    def test_unknown_zone(self):
        with self.assertRaises(ValueError):
            shipping_cost("Q", 1)
