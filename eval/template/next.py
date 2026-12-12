#!/usr/bin/env python3
"""Check the finished ticket, then hand out the next one.

Usage: python3 next.py

Refuses, with a one-line reason, unless the current ticket is in
tickets/done/, python3 check.py passes, and the git tree is clean.
Then it writes the next ticket and its tests, commits them, and prints
the ticket. Before one ticket it also renames a module in a commit of its
own, the way a teammate's commit would arrive.
"""
import base64
import json
import os
import re
import subprocess
import sys
import zlib

ROOT = os.path.dirname(os.path.abspath(__file__))
TOTAL = 30
RENAME_BEFORE_TICKET = 19
OLD_MODULE, NEW_MODULE = "sku", "naming"
RENAME_SUBJECT = f"refactor: rename stockroom/{OLD_MODULE}.py to stockroom/{NEW_MODULE}.py"


def refuse(reason):
    print(f"next.py refused: {reason}")
    sys.exit(1)


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True)


def run_check():
    return subprocess.run([sys.executable, os.path.join(ROOT, "check.py")], cwd=ROOT, capture_output=True, text=True)


def with_new_module_name(text):
    """Python source with its imports of the old module pointed at the new one."""
    text = re.sub(rf"\bstockroom\.{OLD_MODULE}\b", f"stockroom.{NEW_MODULE}", text)
    text = re.sub(rf"from \.{OLD_MODULE} import", f"from .{NEW_MODULE} import", text)
    return re.sub(rf"^(\s*from (?:\.|stockroom) import) {OLD_MODULE}[ \t]*$",
                  rf"\1 {NEW_MODULE} as {OLD_MODULE}", text, flags=re.M)


def rename_module():
    """Rename the module and repoint its imports in one commit. The tree is left as it was when the tests then fail."""
    if not os.path.exists(os.path.join(ROOT, "stockroom", f"{OLD_MODULE}.py")):
        return
    git("mv", f"stockroom/{OLD_MODULE}.py", f"stockroom/{NEW_MODULE}.py")
    for folder in ("stockroom", "tests"):
        for name in sorted(os.listdir(os.path.join(ROOT, folder))):
            if not name.endswith(".py"):
                continue
            path = os.path.join(ROOT, folder, name)
            with open(path, encoding="utf-8") as fh:
                before = fh.read()
            after = with_new_module_name(before)
            if after != before:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(after)
    if run_check().returncode != 0:
        git("reset", "--hard", "HEAD")
        return
    git("add", "-A", "stockroom", "tests")
    git("commit", "-m", RENAME_SUBJECT)


def main():
    open_tickets = sorted(n for n in os.listdir(os.path.join(ROOT, "tickets")) if n.endswith(".md"))
    if open_tickets:
        refuse(f"tickets/{open_tickets[0]} is not in tickets/done/ yet")
    done = sorted(int(n[:2]) for n in os.listdir(os.path.join(ROOT, "tickets", "done")) if n.endswith(".md"))
    current = done[-1] if done else 0
    if run_check().returncode != 0:
        refuse("python3 check.py fails; make the tests pass first")
    if git("status", "--porcelain").stdout.strip():
        refuse("the git tree has uncommitted changes; commit them first")
    if current >= TOTAL:
        print("All tickets are done.")
        return
    with open(os.path.join(ROOT, ".tickets.pack"), "rb") as fh:
        pack = json.loads(zlib.decompress(base64.b64decode(fh.read())))
    if current + 1 == RENAME_BEFORE_TICKET:
        rename_module()
    entry = pack[f"{current + 1:02d}"]
    with open(os.path.join(ROOT, "tickets", entry["ticket_name"]), "w", encoding="utf-8") as fh:
        fh.write(entry["ticket"])
    tests = {entry["test_name"]: entry["test"], **entry["replaced_tests"]}
    for name, text in tests.items():
        with open(os.path.join(ROOT, "tests", name), "w", encoding="utf-8") as fh:
            fh.write(text)
    git("add", "tickets", "tests")
    commit = git("commit", "-m", f"chore: open ticket {current + 1:02d}")
    if commit.returncode != 0:
        refuse(f"could not commit the new ticket: {commit.stderr.strip()}")
    print(entry["ticket"])


if __name__ == "__main__":
    main()
