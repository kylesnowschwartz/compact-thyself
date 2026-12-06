import unittest
from decimal import Decimal

from stockroom.invoice import Invoice


class Ticket19Test(unittest.TestCase):
    def test_lines(self):
        inv = Invoice()
        self.assertEqual(inv.subtotal(), Decimal("0.00"))
        inv.add_line("SR-ABC-0001", 2, "1.50")
        inv.add_line("SR-ABC-0002", 1, 4)
        self.assertEqual(inv.line_total(0), Decimal("3.00"))
        self.assertEqual(inv.subtotal(), Decimal("7.00"))
