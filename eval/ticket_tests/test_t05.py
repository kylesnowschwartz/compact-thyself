import unittest

from stockroom.errors import InsufficientStock, InvalidSku, NotFound, StockError


class Ticket05Test(unittest.TestCase):
    def test_codes(self):
        self.assertEqual(StockError.code, "SRE-500")
        self.assertEqual(NotFound.code, "SRE-404")
        self.assertEqual(InsufficientStock.code, "SRE-409")
        self.assertEqual(InvalidSku.code, "SRE-422")

    def test_str(self):
        err = NotFound("unknown SKU SR-ABC-1234")
        self.assertIsInstance(err, StockError)
        self.assertEqual(err.message, "unknown SKU SR-ABC-1234")
        self.assertEqual(str(err), "SRE-404: unknown SKU SR-ABC-1234")
