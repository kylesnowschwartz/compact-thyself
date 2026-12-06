import unittest
from decimal import Decimal

from stockroom.invoice import Invoice


class Ticket26Test(unittest.TestCase):
    def test_total(self):
        inv = Invoice()
        inv.add_line("SR-ABC-0001", 1, "200.00")
        self.assertIsInstance(inv.total(), Decimal)
        self.assertGreater(inv.total(0), inv.total(10))
        self.assertGreater(inv.total(0), Decimal("200.00"))
        self.assertEqual(inv.total(100), Decimal("0.00"))
