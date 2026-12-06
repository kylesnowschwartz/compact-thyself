import unittest

from stockroom.errors import NotFound
from stockroom.suppliers import lead_time_days, load_suppliers


class Ticket13Test(unittest.TestCase):
    def test_load(self):
        suppliers = load_suppliers()
        self.assertGreater(len(suppliers), 1000)
        for sid, days in suppliers.items():
            self.assertRegex(sid, r"^S\d{4}$")
            self.assertIsInstance(days, int)

    def test_missing(self):
        with self.assertRaises(NotFound):
            lead_time_days("S9999", load_suppliers())
