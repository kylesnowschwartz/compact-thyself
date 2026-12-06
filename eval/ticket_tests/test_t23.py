import datetime as dt
import unittest

from stockroom.shipping_calendar import is_shipping_day


class Ticket23Test(unittest.TestCase):
    def test_plain_days(self):
        self.assertTrue(is_shipping_day(dt.date(2027, 2, 3)))
        self.assertFalse(is_shipping_day(dt.date(2027, 2, 7)))
