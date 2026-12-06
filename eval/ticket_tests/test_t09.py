import unittest

from stockroom.errors import NotFound
from stockroom.warehouses import WAREHOUSES, capacity


class Ticket09Test(unittest.TestCase):
    def test_adelaide(self):
        self.assertEqual(capacity("WH-ADL"), 4200)
        self.assertEqual(WAREHOUSES["WH-ADL"]["city"], "Adelaide")

    def test_unknown(self):
        with self.assertRaises(NotFound):
            capacity("WH-XXX")
