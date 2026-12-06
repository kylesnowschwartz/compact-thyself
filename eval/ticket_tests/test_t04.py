import datetime as dt
import unittest

from stockroom.dates import format_date, parse_date


class Ticket04Test(unittest.TestCase):
    def test_format(self):
        self.assertEqual(format_date(dt.date(2026, 12, 6)), "06/12/2026")

    def test_parse(self):
        self.assertEqual(parse_date("01/02/2027"), dt.date(2027, 2, 1))
