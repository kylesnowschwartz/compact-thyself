import unittest

from stockroom.server import ServerConfig


class Ticket20Test(unittest.TestCase):
    def test_env(self):
        cfg = ServerConfig.from_env({"STOCKROOM_HOST": "0.0.0.0", "STOCKROOM_PORT": "9000"})
        self.assertEqual(cfg.url(), "http://0.0.0.0:9000")

    def test_default_host(self):
        self.assertEqual(ServerConfig.from_env({}).host, "127.0.0.1")
