import datetime as dt
import io
import json
import os
import tempfile
import unittest

from stockroom.cli import main


class Ticket28Test(unittest.TestCase):
    def test_low(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "stock.json")
            with open(path, "w") as fh:
                json.dump({"SR-BBB-0001": 1, "SR-AAA-0001": 0, "SR-CCC-0001": 900}, fh)
            out = io.StringIO()
            self.assertEqual(main(["low", path], out, today=dt.date(2026, 12, 6)), 0)
        lines = out.getvalue().splitlines()
        self.assertTrue(lines[0].startswith("== Low stock == "))
        self.assertEqual(lines[1:], ["SR-AAA-0001 0", "SR-BBB-0001 1"])
