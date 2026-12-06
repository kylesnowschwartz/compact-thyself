import datetime as dt
import unittest

from stockroom.shipping_calendar import is_shipping_day


class Ticket23Test(unittest.TestCase):
    def test_shape(self):
        self.assertIsInstance(is_shipping_day(dt.date(2027, 2, 3)), bool)
        self.assertFalse(is_shipping_day(dt.date(2027, 2, 7)))
