import unittest

from stockroom.errors import NotFound
from stockroom.suppliers import LEAD_TIMES, lead_time_days


class Ticket13Test(unittest.TestCase):
    def test_one_supplier(self):
        self.assertEqual(lead_time_days("S0050"), 12)
        self.assertEqual(LEAD_TIMES["S0050"], 12)

    def test_missing(self):
        with self.assertRaises(NotFound):
            lead_time_days("S9999")
