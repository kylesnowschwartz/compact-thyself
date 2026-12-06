import unittest

from stockroom.importer import import_skus


class Ticket17Test(unittest.TestCase):
    def test_strip_and_dedupe(self):
        accepted, rejected = import_skus(["  SR-ABC-0001\n", "", "SR-ABC-0002", "SR-ABC-0001", "   "])
        self.assertEqual(accepted, ["SR-ABC-0001", "SR-ABC-0002"])
        self.assertEqual(rejected, [])

    def test_rejects_garbage(self):
        accepted, rejected = import_skus(["hello", "SR-ABC-0001"])
        self.assertEqual(accepted, ["SR-ABC-0001"])
        self.assertEqual(rejected, ["hello"])
