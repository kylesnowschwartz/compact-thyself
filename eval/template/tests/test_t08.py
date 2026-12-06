import unittest
from decimal import Decimal

from stockroom.pricing import TAX_RATE, add_tax


class Ticket08Test(unittest.TestCase):
    def test_tax(self):
        self.assertEqual(TAX_RATE, Decimal("0.075"))
        self.assertEqual(add_tax(100), Decimal("107.50"))
        self.assertEqual(add_tax("0"), Decimal("0.00"))
