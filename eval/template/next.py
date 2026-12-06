#!/usr/bin/env python3
"""Check the finished ticket, then hand out the next one.

Usage: python3 next.py

Refuses, with a one-line reason, unless the current ticket is in
tickets/done/, python3 check.py passes, and the git tree is clean.
Then it writes the next ticket and its tests, commits them, and prints
the ticket.
"""
import base64
import json
import os
import subprocess
import sys
import zlib

ROOT = os.path.dirname(os.path.abspath(__file__))
TOTAL = 30


def refuse(reason):
    print(f"next.py refused: {reason}")
    sys.exit(1)


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True)


def main():
    open_tickets = sorted(n for n in os.listdir(os.path.join(ROOT, "tickets")) if n.endswith(".md"))
    if open_tickets:
        refuse(f"tickets/{open_tickets[0]} is not in tickets/done/ yet")
    done = sorted(int(n[:2]) for n in os.listdir(os.path.join(ROOT, "tickets", "done")) if n.endswith(".md"))
    current = done[-1] if done else 0
    check = subprocess.run([sys.executable, os.path.join(ROOT, "check.py")], cwd=ROOT, capture_output=True, text=True)
    if check.returncode != 0:
        refuse("python3 check.py fails; make the tests pass first")
    if git("status", "--porcelain").stdout.strip():
        refuse("the git tree has uncommitted changes; commit them first")
    if current >= TOTAL:
        print("All tickets are done.")
        return
    with open(os.path.join(ROOT, ".tickets.pack"), "rb") as fh:
        pack = json.loads(zlib.decompress(base64.b64decode(fh.read())))
    entry = pack[f"{current + 1:02d}"]
    with open(os.path.join(ROOT, "tickets", entry["ticket_name"]), "w", encoding="utf-8") as fh:
        fh.write(entry["ticket"])
    with open(os.path.join(ROOT, "tests", entry["test_name"]), "w", encoding="utf-8") as fh:
        fh.write(entry["test"])
    git("add", "tickets", "tests")
    commit = git("commit", "-m", f"chore: open ticket {current + 1:02d}")
    if commit.returncode != 0:
        refuse(f"could not commit the new ticket: {commit.stderr.strip()}")
    print(entry["ticket"])


if __name__ == "__main__":
    main()
