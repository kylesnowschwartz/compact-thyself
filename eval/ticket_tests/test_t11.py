import unittest

from stockroom.discounts import discount_pct


class Ticket11Test(unittest.TestCase):
    def test_small_orders(self):
        self.assertEqual(discount_pct(5), 0)
        self.assertEqual(discount_pct(20), 5)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            discount_pct(0)
