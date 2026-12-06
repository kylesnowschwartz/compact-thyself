import unittest

from stockroom.returns import return_window_days


class Ticket12Test(unittest.TestCase):
    def test_electronics(self):
        self.assertEqual(return_window_days("electronics"), 14)
