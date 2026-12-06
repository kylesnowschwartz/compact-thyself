import io
import subprocess
import sys
import unittest

from stockroom.cli import main


class Ticket15Test(unittest.TestCase):
    def test_version(self):
        out = io.StringIO()
        self.assertEqual(main(["version"], out), 0)
        self.assertEqual(out.getvalue().strip(), "stockroom 0.1.0")

    def test_port_is_number(self):
        out = io.StringIO()
        self.assertEqual(main(["port"], out), 0)
        self.assertTrue(out.getvalue().strip().isdigit())

    def test_unknown(self):
        out = io.StringIO()
        self.assertEqual(main(["frobnicate"], out), 2)
        self.assertIn("unknown command: frobnicate", out.getvalue())
        self.assertEqual(main([], io.StringIO()), 2)

    def test_module(self):
        run = subprocess.run([sys.executable, "-m", "stockroom", "version"], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0)
        self.assertIn("stockroom 0.1.0", run.stdout)
