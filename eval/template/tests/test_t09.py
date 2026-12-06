import unittest

from stockroom.errors import NotFound
from stockroom.warehouses import WAREHOUSES, capacity


class Ticket09Test(unittest.TestCase):
    def test_shape(self):
        self.assertTrue(WAREHOUSES)
        for code, entry in WAREHOUSES.items():
            self.assertTrue(code.startswith("WH-"))
            self.assertIsInstance(entry["city"], str)
            self.assertIsInstance(entry["capacity"], int)
            self.assertEqual(capacity(code), entry["capacity"])

    def test_unknown(self):
        with self.assertRaises(NotFound):
            capacity("WH-XXX")
