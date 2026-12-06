import unittest

from stockroom.config import DEFAULT_PORT, get_port


class Ticket01Test(unittest.TestCase):
    def test_default(self):
        self.assertEqual(get_port({}), DEFAULT_PORT)
        self.assertEqual(DEFAULT_PORT, 8742)

    def test_env(self):
        self.assertEqual(get_port({"STOCKROOM_PORT": "9100"}), 9100)
        self.assertEqual(get_port({"STOCKROOM_PORT": ""}), DEFAULT_PORT)
