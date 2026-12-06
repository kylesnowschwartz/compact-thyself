import unittest

from stockroom.errors import NotFound
from stockroom.reasons import LEGACY_REASONS, reason_text


class Ticket16Test(unittest.TestCase):
    def test_shape(self):
        self.assertIn("L01", LEGACY_REASONS)
        self.assertEqual(reason_text("L01"), LEGACY_REASONS["L01"])

    def test_unknown(self):
        with self.assertRaises(NotFound):
            reason_text("L99")
