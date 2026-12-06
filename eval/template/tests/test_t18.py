import unittest

from stockroom.categories import category_for, load_categories


class Ticket18Test(unittest.TestCase):
    def test_load(self):
        cats = load_categories()
        self.assertGreater(len(cats), 50)
        for prefix, cat in cats.items():
            self.assertEqual(len(prefix), 3)
            self.assertIsInstance(cat, str)

    def test_general(self):
        self.assertEqual(category_for("SR-ABC-0001", {}), "general")
        self.assertEqual(category_for("SR-ABC-0001", {"ABC": "x"}), "x")
