#!/usr/bin/env python3
"""Take a snapshot of a working copy each time the compaction log gains a line.

Usage: python3 watch.py --log <compaction-log.jsonl> --workdir <dir> --out <snapshots.jsonl>
                        [--stop-file <path>]

Creates --out at start. Polls the log every 2 seconds until killed or until
the --stop-file path exists. Lines already in the log at start
are skipped. Each new log line (kept as opaque JSON, or as a string when it is
not valid JSON) produces one snapshot line in --out.
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time

POLL_SECONDS = 2


def run(args, cwd):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)


def snapshot(workdir, log_line):
    try:
        entry = json.loads(log_line)
    except json.JSONDecodeError:
        entry = log_line
    done_dir = os.path.join(workdir, "tickets", "done")
    done = sorted(n for n in os.listdir(done_dir) if n.endswith(".md")) if os.path.isdir(done_dir) else []
    head = run(["git", "log", "-1", "--format=%H %cI"], workdir).stdout.split()
    status = run(["git", "status", "--porcelain"], workdir).stdout
    tests = run([sys.executable, "check.py"], workdir)
    return {
        "log_line": entry,
        "wall_time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "git_status_porcelain": status,
        "tree_clean": status.strip() == "",
        "tickets_done": len(done),
        "last_commit": head[0] if head else None,
        "last_commit_time": head[1] if len(head) > 1 else None,
        "visible_tests_pass": tests.returncode == 0,
    }


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--log", required=True)
    parser.add_argument("--workdir", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--stop-file")
    args = parser.parse_args(argv)
    workdir = os.path.abspath(args.workdir)
    offset = os.path.getsize(args.log) if os.path.exists(args.log) else 0
    pending = ""
    open(args.out, "a", encoding="utf-8").close()
    while True:
        stopping = bool(args.stop_file) and os.path.exists(args.stop_file)
        if os.path.exists(args.log):
            size = os.path.getsize(args.log)
            if size < offset:
                offset = 0
            if size > offset:
                with open(args.log, encoding="utf-8") as fh:
                    fh.seek(offset)
                    pending += fh.read()
                    offset = fh.tell()
                *complete, pending = pending.split("\n")
                for line in complete:
                    if line.strip():
                        snap = snapshot(workdir, line)
                        with open(args.out, "a", encoding="utf-8") as out:
                            out.write(json.dumps(snap) + "\n")
                        print(f"snapshot: {snap['tickets_done']} done, clean={snap['tree_clean']}, "
                              f"tests={snap['visible_tests_pass']}", flush=True)
        if stopping:
            break
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except KeyboardInterrupt:
        pass
