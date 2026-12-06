import datetime as dt
import unittest

from stockroom.reports import render_report_header


class Ticket22Test(unittest.TestCase):
    def test_header(self):
        header = render_report_header("Stock", dt.date(2026, 12, 6))
        self.assertTrue(header.startswith("== Stock == "))
        self.assertIn("2026", header)
