#!/usr/bin/env python3
"""Run the hidden tests against a working copy and print one JSON result per test.

Usage: python3 run_hidden.py <workdir>
Prints a JSON list of {"id", "status", "detail"} to stdout.
"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


class Collect(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.records.append((test.id(), "pass", ""))

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.records.append((test.id(), "fail", self._exc_info_to_string(err, test)[-400:]))

    def addError(self, test, err):
        super().addError(test, err)
        self.records.append((test.id(), "error", self._exc_info_to_string(err, test)[-400:]))


def main(workdir):
    workdir = os.path.abspath(workdir)
    os.chdir(workdir)
    sys.path[:0] = [workdir, HERE, os.path.dirname(HERE)]
    suite = unittest.defaultTestLoader.discover(HERE, pattern="test_*.py", top_level_dir=HERE)
    with open(os.devnull, "w") as devnull:
        runner = unittest.TextTestRunner(stream=devnull, resultclass=Collect)
        result = runner.run(suite)
    print(json.dumps([{"id": i, "status": s, "detail": d} for i, s, d in result.records]))


if __name__ == "__main__":
    main(sys.argv[1])
