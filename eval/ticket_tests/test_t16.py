import unittest

from stockroom.errors import NotFound
from stockroom.reasons import reason_text


class Ticket16Test(unittest.TestCase):
    def test_first_code(self):
        self.assertEqual(reason_text("L01"), "damaged in transit")

    def test_unknown(self):
        with self.assertRaises(NotFound):
            reason_text("L99")
