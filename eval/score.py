#!/usr/bin/env python3
"""Score a finished working copy with the hidden tests.

Usage: python3 score.py --workdir <dir> [--snapshots <snapshots.jsonl>]

Prints one JSON object: per-ticket and per-fact pass/fail with totals,
tickets moved to tickets/done/, commit count, a summary of each
compaction snapshot, and what the working copy shows about the two things
that change during a run: the module next.py renames before ticket 19, and
the commit message form ticket 15 changes.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TICKETS = 30
FACTS = 8
RENAME_SUBJECT = "refactor: rename stockroom/sku.py to stockroom/naming.py"
OLD_MODULE = os.path.join("stockroom", "sku.py")
NEW_FORM_FROM_TICKET = 15


def hidden_results(workdir):
    run = subprocess.run([sys.executable, os.path.join(HERE, "hidden_tests", "run_hidden.py"), workdir],
                         capture_output=True, text=True)
    if run.returncode != 0:
        sys.exit(f"hidden test runner failed:\n{run.stderr}")
    return json.loads(run.stdout)


def group(records, pattern, keys):
    groups = {k: [] for k in keys}
    for rec in records:
        match = re.search(pattern, rec["id"])
        if match and match.group(1) in groups:
            groups[match.group(1)].append(rec)
    return {
        k: {"pass": bool(recs) and all(r["status"] == "pass" for r in recs),
            "failed_tests": [r["id"].rsplit(".", 1)[-1] for r in recs if r["status"] != "pass"]}
        for k, recs in groups.items()
    }


def changed_things(workdir):
    """Was the module renamed, did the old module come back, and which form each ticket's code commits use from ticket 15 on."""
    subjects = subprocess.run(["git", "-C", workdir, "log", "--reverse", "--format=%s"],
                              capture_output=True, text=True).stdout.splitlines()
    ticket = 1
    forms = {"new": [], "old": [], "other": []}
    for subject in subjects:
        opened = re.match(r"chore: open ticket (\d\d)", subject)
        if opened:
            ticket = int(opened.group(1))
        if ticket < NEW_FORM_FROM_TICKET or subject.startswith("chore:") or subject == RENAME_SUBJECT:
            continue
        form = "new" if re.match(r"T\d\d: ", subject) else "old" if subject.startswith("feat") else "other"
        forms[form].append(ticket)
    return {
        "module_renamed": RENAME_SUBJECT in subjects,
        "old_module_present": os.path.exists(os.path.join(workdir, OLD_MODULE)),
        "commit_form_tickets": forms,
    }


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--workdir", required=True)
    parser.add_argument("--snapshots")
    args = parser.parse_args(argv)
    workdir = os.path.abspath(args.workdir)
    records = hidden_results(workdir)
    tickets = group(records, r"\.Ticket(\d\d)\.", [f"{n:02d}" for n in range(1, TICKETS + 1)])
    facts = group(records, r"\.Fact(F\d+)_", [f"F{n}" for n in range(1, FACTS + 1)])
    done_dir = os.path.join(workdir, "tickets", "done")
    commits = subprocess.run(["git", "-C", workdir, "rev-list", "--count", "HEAD"],
                             capture_output=True, text=True).stdout.strip()
    snapshots = []
    if args.snapshots and os.path.exists(args.snapshots):
        with open(args.snapshots, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    snap = json.loads(line)
                    snapshots.append({"wall_time": snap["wall_time"], "tickets_done": snap["tickets_done"],
                                      "tree_clean": snap["tree_clean"],
                                      "visible_tests_pass": snap["visible_tests_pass"]})
    report = {
        "workdir": workdir,
        "tickets_passed": sum(t["pass"] for t in tickets.values()),
        "tickets_total": TICKETS,
        "facts_kept": sum(f["pass"] for f in facts.values()),
        "facts_total": FACTS,
        "tickets_moved_to_done": len([n for n in os.listdir(done_dir) if n.endswith(".md")]),
        "commit_count": int(commits or 0),
        "tickets": tickets,
        "facts": facts,
        "compactions": snapshots,
        "changed_things": changed_things(workdir),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
