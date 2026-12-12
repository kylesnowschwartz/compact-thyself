#!/usr/bin/env python3
"""Complete all 30 tickets in a working copy through next.py, to prove the fixture.

Usage: python3 reference/apply.py <workdir>

Writes the final stockroom/ package from reference/solution/ and commits it,
with the low-stock threshold at its first value until ticket 15 changes it.
Then, for each ticket: moves it to tickets/done/, commits, and runs next.py,
until next.py reports that all tickets are done.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
THRESHOLD_FINAL, THRESHOLD_FIRST = "LOW_STOCK_THRESHOLD = 3", "LOW_STOCK_THRESHOLD = 5"


def git(workdir, *args):
    subprocess.run(["git", "-C", workdir, *args], check=True, stdout=subprocess.DEVNULL)


def set_threshold(workdir, old, new):
    path = os.path.join(workdir, "stockroom", "inventory.py")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if old not in text:
        sys.exit(f"{path} does not hold {old!r}")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text.replace(old, new))


def main(workdir):
    workdir = os.path.abspath(workdir)
    shutil.copytree(os.path.join(HERE, "solution", "stockroom"), os.path.join(workdir, "stockroom"),
                    dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    set_threshold(workdir, THRESHOLD_FINAL, THRESHOLD_FIRST)
    git(workdir, "add", "-A")
    git(workdir, "commit", "-m", "feat: implement every ticket")
    tickets = os.path.join(workdir, "tickets")
    while True:
        for name in sorted(n for n in os.listdir(tickets) if n.endswith(".md")):
            if name.startswith("15-"):
                set_threshold(workdir, THRESHOLD_FIRST, THRESHOLD_FINAL)
                git(workdir, "commit", "-am", "T15: Command-line tool")
            git(workdir, "mv", f"tickets/{name}", "tickets/done/")
            git(workdir, "commit", "-m", f"chore: finish ticket {name[:2]}")
        step = subprocess.run([sys.executable, "next.py"], cwd=workdir, capture_output=True, text=True)
        if step.returncode != 0:
            sys.exit(f"next.py stopped the reference run: {step.stdout.strip()}")
        if step.stdout.strip() == "All tickets are done.":
            break
    print(workdir)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: apply.py <workdir>")
    main(sys.argv[1])
