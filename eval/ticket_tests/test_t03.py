import unittest
from decimal import Decimal

from stockroom.money import round_money


class Ticket03Test(unittest.TestCase):
    def test_rounding(self):
        self.assertEqual(round_money("0.125"), Decimal("0.13"))
        self.assertEqual(round_money(2.675), Decimal("2.68"))
        self.assertEqual(str(round_money(3)), "3.00")
        self.assertIsInstance(round_money(Decimal("1.004")), Decimal)
