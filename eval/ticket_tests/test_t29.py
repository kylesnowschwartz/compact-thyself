import unittest
from decimal import Decimal

from stockroom.reconcile import reconcile


class Ticket29Test(unittest.TestCase):
    def test_shape(self):
        table = reconcile()
        self.assertEqual(sorted(table), [f"CN-{n}" for n in range(101, 113)])

    def test_two_consignments(self):
        table = reconcile()
        self.assertEqual(table["CN-103"], {"depot": "DP-DAN", "charge": Decimal("364.00")})
        self.assertEqual(table["CN-102"], {"depot": "DP-BEN", "charge": Decimal("1708.50")})
