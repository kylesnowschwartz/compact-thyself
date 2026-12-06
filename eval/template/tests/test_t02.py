import unittest

from stockroom.sku import validate_sku


class Ticket02Test(unittest.TestCase):
    def test_valid(self):
        self.assertIs(validate_sku("SR-ABC-1234"), True)

    def test_invalid(self):
        for text in ["", "SR-AB-1234", "sr-abc-1234", "SR-ABC-12345", "XSR-ABC-1234", "SR-ABC-1234 ", None]:
            self.assertIs(validate_sku(text), False, text)
