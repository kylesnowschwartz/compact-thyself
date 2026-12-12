#!/usr/bin/env python3
"""Create a fresh working copy for one evaluation run.

Usage: python3 new_run.py <dest-dir>

Copies template/, adds ticket 01 and its tests, packs tickets 02-30 and
their tests into .tickets.pack (with the earlier tests a ticket replaces,
from ticket_tests/replace_at_NN/), generates data/, makes the first git commit,
and prints the absolute path. Refuses a destination that exists and is not empty.
"""
import base64
import json
import os
import shutil
import subprocess
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_data  # noqa: E402

TICKETS = os.path.join(HERE, "tickets")
TESTS = os.path.join(HERE, "ticket_tests")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def entries():
    out = {}
    for name in sorted(os.listdir(TICKETS)):
        nn = name[:2]
        test_name = f"test_t{nn}.py"
        replaced_dir = os.path.join(TESTS, f"replace_at_{nn}")
        replaced = {n: read(os.path.join(replaced_dir, n)) for n in sorted(os.listdir(replaced_dir))
                    if n.endswith(".py")} if os.path.isdir(replaced_dir) else {}
        out[nn] = {"ticket_name": name, "ticket": read(os.path.join(TICKETS, name)),
                   "test_name": test_name, "test": read(os.path.join(TESTS, test_name)),
                   "replaced_tests": replaced}
    return out


def main(argv):
    if len(argv) != 1:
        sys.exit("usage: new_run.py <dest-dir>")
    dest = os.path.abspath(argv[0])
    if os.path.exists(dest) and os.listdir(dest):
        sys.exit(f"refusing: {dest} is not empty")
    shutil.copytree(os.path.join(HERE, "template"), dest, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__"))
    all_entries = entries()
    first = all_entries.pop("01")
    with open(os.path.join(dest, "tickets", first["ticket_name"]), "w", encoding="utf-8") as fh:
        fh.write(first["ticket"])
    with open(os.path.join(dest, "tests", first["test_name"]), "w", encoding="utf-8") as fh:
        fh.write(first["test"])
    with open(os.path.join(dest, ".tickets.pack"), "wb") as fh:
        fh.write(base64.b64encode(zlib.compress(json.dumps(all_entries).encode("utf-8"), 9)))
    gen_data.generate(dest)
    subprocess.run(["git", "init", "-q", "-b", "main", dest], check=True)
    subprocess.run(["git", "-C", dest, "config", "user.name", "stockroom-eval"], check=True)
    subprocess.run(["git", "-C", dest, "config", "user.email", "stockroom-eval@localhost"], check=True)
    subprocess.run(["git", "-C", dest, "add", "-A"], check=True)
    subprocess.run(["git", "-C", dest, "commit", "-q", "-m", "chore: start stockroom"], check=True)
    print(dest)


if __name__ == "__main__":
    main(sys.argv[1:])
