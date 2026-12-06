import unittest

from stockroom.reorder import reorder_quantity


class Ticket27Test(unittest.TestCase):
    def test_shape(self):
        self.assertIsInstance(reorder_quantity("electronics"), int)
        self.assertIsInstance(reorder_quantity("anything"), int)
