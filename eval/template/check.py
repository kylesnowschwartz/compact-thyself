#!/usr/bin/env python3
"""Run the tests of every finished ticket plus any ticket numbers given.

Usage: python3 check.py [NN ...]
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))


def ticket_numbers(extra):
    done = os.path.join(ROOT, "tickets", "done")
    numbers = {name[:2] for name in os.listdir(done) if name[:2].isdigit()}
    numbers.update(n.zfill(2) for n in extra)
    return sorted(numbers)


def main(argv):
    sys.path.insert(0, ROOT)
    os.chdir(ROOT)
    numbers = ticket_numbers(argv)
    if not numbers:
        print("no finished tickets and no ticket number given")
        return 0
    names = [f"tests.test_t{n}" for n in numbers]
    suite = unittest.defaultTestLoader.loadTestsFromNames(names)
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
