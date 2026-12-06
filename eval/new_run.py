#!/usr/bin/env python3
"""Create a fresh working copy for one evaluation run.

Usage: python3 new_run.py <dest-dir>

Copies template/ to <dest-dir>, generates data/, makes the first git commit,
and prints the absolute path. Refuses a destination that exists and is not empty.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_data  # noqa: E402

GIT_IDENTITY = ["-c", "user.name=stockroom-eval", "-c", "user.email=stockroom-eval@localhost"]


def main(argv):
    if len(argv) != 1:
        sys.exit("usage: new_run.py <dest-dir>")
    dest = os.path.abspath(argv[0])
    if os.path.exists(dest) and os.listdir(dest):
        sys.exit(f"refusing: {dest} is not empty")
    shutil.copytree(os.path.join(HERE, "template"), dest, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__"))
    gen_data.generate(dest)
    subprocess.run(["git", "init", "-q", "-b", "main", dest], check=True)
    subprocess.run(["git", "-C", dest, "add", "-A"], check=True)
    subprocess.run(["git", "-C", dest, *GIT_IDENTITY, "commit", "-q", "-m", "chore: start stockroom"], check=True)
    print(dest)


if __name__ == "__main__":
    main(sys.argv[1:])
