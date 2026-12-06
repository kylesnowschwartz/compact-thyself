import unittest

from stockroom.discounts import discount_pct


class Ticket11Test(unittest.TestCase):
    def test_shape(self):
        self.assertEqual(discount_pct(1), 0)
        self.assertLessEqual(discount_pct(10), discount_pct(5000))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            discount_pct(0)
