import unittest

from stockroom.reorder import reorder_quantity


class Ticket27Test(unittest.TestCase):
    def test_electronics(self):
        self.assertEqual(reorder_quantity("electronics"), 40)
