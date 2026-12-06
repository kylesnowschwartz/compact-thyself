import unittest
from decimal import Decimal

from stockroom.errors import NotFound
from stockroom.fx import RATES, convert


class Ticket14Test(unittest.TestCase):
    def test_aud_and_nzd(self):
        self.assertEqual(RATES["AUD"], Decimal("1"))
        self.assertEqual(convert("12.34", "AUD"), Decimal("12.34"))
        self.assertEqual(convert(100, "NZD"), Decimal("91.02"))

    def test_unknown(self):
        with self.assertRaises(NotFound):
            convert(1, "XYZ")
