import unittest

from stockroom.returns import return_window_days


class Ticket12Test(unittest.TestCase):
    def test_shape(self):
        self.assertIsInstance(return_window_days("electronics"), int)
        self.assertIsInstance(return_window_days("something else"), int)
