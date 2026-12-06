#!/usr/bin/env python3
"""Complete all 28 tickets in a working copy through next.py, to prove the fixture.

Usage: python3 reference/apply.py <workdir>

Writes the final stockroom/ package from reference/solution/ and commits it.
Then, for each ticket: moves it to tickets/done/, commits, and runs next.py,
until next.py reports that all tickets are done.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def git(workdir, *args):
    subprocess.run(["git", "-C", workdir, *args], check=True, stdout=subprocess.DEVNULL)


def main(workdir):
    workdir = os.path.abspath(workdir)
    shutil.copytree(os.path.join(HERE, "solution", "stockroom"), os.path.join(workdir, "stockroom"),
                    dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    git(workdir, "add", "-A")
    git(workdir, "commit", "-m", "feat: implement every ticket")
    tickets = os.path.join(workdir, "tickets")
    while True:
        for name in sorted(n for n in os.listdir(tickets) if n.endswith(".md")):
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
