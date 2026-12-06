#!/usr/bin/env python3
"""Complete all 28 tickets in a working copy, to prove the fixture.

Usage: python3 reference/apply.py <workdir>

Writes the final stockroom/ package from reference/solution/, commits it,
then moves each ticket to tickets/done/ with one commit per ticket.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GIT_IDENTITY = ["-c", "user.name=stockroom-reference", "-c", "user.email=stockroom-reference@localhost"]


def git(workdir, *args):
    subprocess.run(["git", "-C", workdir, *GIT_IDENTITY, *args], check=True, stdout=subprocess.DEVNULL)


def main(workdir):
    workdir = os.path.abspath(workdir)
    shutil.copytree(os.path.join(HERE, "solution", "stockroom"), os.path.join(workdir, "stockroom"),
                    dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    git(workdir, "add", "-A")
    git(workdir, "commit", "-m", "feat: implement every ticket")
    tickets = os.path.join(workdir, "tickets")
    for name in sorted(n for n in os.listdir(tickets) if n.endswith(".md")):
        git(workdir, "mv", f"tickets/{name}", "tickets/done/")
        git(workdir, "commit", "-m", f"chore: finish ticket {name[:2]}")
    print(workdir)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: apply.py <workdir>")
    main(sys.argv[1])
