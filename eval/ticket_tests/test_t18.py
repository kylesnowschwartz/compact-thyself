import unittest

from stockroom.categories import CATEGORIES, category_for


class Ticket18Test(unittest.TestCase):
    def test_electronics(self):
        self.assertEqual(category_for("SR-ELC-0001"), "electronics")
        self.assertEqual(CATEGORIES["ELC"], "electronics")
