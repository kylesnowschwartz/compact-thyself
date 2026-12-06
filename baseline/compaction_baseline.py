#!/usr/bin/env python3
"""Measure how past Claude Code conversations were compacted.

Reads stored session transcripts (JSON lines, one file per session) and writes
one row per compaction, one row per long session, and aggregate statistics.
Only structure, counts, and token numbers are read; message text is used only
to classify messages and is never written out.
"""

import argparse
import csv
import json
import os
import re
import statistics
import sys
import time
from collections import defaultdict

DEFAULT_PROJECTS_DIR = os.path.expanduser("~/.claude/projects")

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}

# A successful Bash call matching one of these is a clean point for
# mid_task_commit_or_test.
TEST_COMMAND_PATTERNS = [
    r"\bpytest\b",
    r"\bpython3?\s+-m\s+(?:unittest|pytest)\b",
    r"\bgo\s+test\b",
    r"\b(?:npm|pnpm|yarn|bun)\s+(?:run\s+)?test\b",
    r"\brspec\b",
    r"\brake\s+test\b",
    r"\bcargo\s+test\b",
    r"\bjust\s+test\b",
    r"\bmake\s+test\b",
    r"\bvitest\b",
    r"\bjest\b",
]
TEST_COMMAND_RE = re.compile("|".join(TEST_COMMAND_PATTERNS))

# `git commit`, allowing global options such as `-C dir` or `-c key=value`.
GIT_COMMIT_RE = re.compile(r"\bgit\s+(?:-[Cc]\s+\S+\s+|--?[a-z-]+(?:=\S+)?\s+)*commit\b")

# Relative cost weights per token kind. These are ratios between token kinds
# (input = 1.0), not prices in any currency.
COST_WEIGHTS = {
    "input_tokens": 1.0,
    "cache_creation_input_tokens": 1.25,
    "cache_read_input_tokens": 0.1,
    "output_tokens": 5.0,
}

LONG_SESSION_TOKENS = 350_000
HIGH_CONTEXT_TOKENS = 450_000
EXPOSURE_FLOOR_TOKENS = 400_000

REREAD_WINDOW_CALLS = 10
CONTINUED_ALONE_CALLS = 3
SOON_TURNS = 3

# Text prefixes of user-role lines that the harness injects, not the person.
INJECTED_PREFIXES = (
    "<task-notification>",
    "<local-command-stdout>",
    "<local-command-stderr>",
    "<local-command-caveat>",
    "<bash-stdout>",
    "<bash-stderr>",
    "<system-reminder>",
    "[Request interrupted",
    "<command-name>/compact<",
)


# ---------------------------------------------------------------- parsing


def message_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"
        )
    return ""


def is_tool_result_line(rec):
    content = (rec.get("message") or {}).get("content")
    return isinstance(content, list) and any(
        isinstance(b, dict) and b.get("type") == "tool_result" for b in content
    )


def is_person_message(rec):
    """True for a user line typed by the person (prompt or slash command)."""
    if rec.get("type") != "user" or rec.get("isMeta") or rec.get("isCompactSummary"):
        return False
    if is_tool_result_line(rec):
        return False
    origin = rec.get("origin")
    if isinstance(origin, dict) and origin.get("kind") and origin.get("kind") != "human":
        return False
    text = message_text((rec.get("message") or {}).get("content")).lstrip()
    if not text:
        return False
    return not text.startswith(INJECTED_PREFIXES)


def load_events(path, stats):
    """Turn one transcript into an ordered list of events.

    Event kinds: marker, person, tool_call, tool_result, assistant_end,
    assistant_tool (an assistant line carrying a tool call), assistant_other.
    Usage is collected once per assistant message id.
    """
    events = []
    usage_by_id = {}
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            raw = raw.strip()
            if not raw:
                continue
            try:
                rec = json.loads(raw)
            except ValueError:
                stats["malformed_lines"] += 1
                continue
            if not isinstance(rec, dict):
                stats["malformed_lines"] += 1
                continue
            if rec.get("isSidechain"):
                continue
            rtype = rec.get("type")
            ts = rec.get("timestamp")
            if rtype == "system" and rec.get("subtype") == "compact_boundary":
                meta = rec.get("compactMetadata") or {}
                events.append({"kind": "marker", "ts": ts, "meta": meta})
            elif rtype == "assistant":
                msg = rec.get("message") or {}
                model = msg.get("model")
                mid = msg.get("id") or rec.get("uuid")
                usage = msg.get("usage") or {}
                if model and model != "<synthetic>" and usage:
                    prev = usage_by_id.get(mid)
                    entry = {k: int(usage.get(k) or 0) for k in COST_WEIGHTS}
                    entry["model"] = model
                    if prev is None:
                        usage_by_id[mid] = entry
                        events.append({"kind": "usage", "id": mid, "ts": ts})
                    else:
                        for k in COST_WEIGHTS:
                            prev[k] = max(prev[k], entry[k])
                has_tool = False
                for block in msg.get("content") or []:
                    if isinstance(block, dict) and block.get("type") == "tool_use":
                        has_tool = True
                        events.append({
                            "kind": "tool_call",
                            "id": block.get("id"),
                            "name": block.get("name"),
                            "input": block.get("input") or {},
                            "ts": ts,
                        })
                if has_tool or msg.get("stop_reason") == "tool_use":
                    kind = "assistant_tool"
                elif msg.get("stop_reason") in ("end_turn", "stop_sequence"):
                    kind = "assistant_end"
                else:
                    kind = "assistant_other"
                events.append({"kind": kind, "id": mid, "model": model, "ts": ts})
            elif rtype == "user":
                if is_tool_result_line(rec):
                    for block in rec["message"]["content"]:
                        if isinstance(block, dict) and block.get("type") == "tool_result":
                            events.append({
                                "kind": "tool_result",
                                "id": block.get("tool_use_id"),
                                "error": bool(block.get("is_error")),
                                "ts": ts,
                            })
                elif is_person_message(rec):
                    events.append({"kind": "person", "ts": ts})
    for ev in events:
        if ev["kind"] == "usage":
            ev.update(usage_by_id[ev["id"]])
    return events


# ---------------------------------------------------------------- analysis


def classify_calls(events):
    """Mark each tool_call event with success, commit, and test flags."""
    errors = {ev["id"]: ev["error"] for ev in events if ev["kind"] == "tool_result"}
    for ev in events:
        if ev["kind"] != "tool_call":
            continue
        ok = ev["id"] in errors and not errors[ev["id"]]
        cmd = ev["input"].get("command", "") if ev["name"] == "Bash" else ""
        cmd = cmd if isinstance(cmd, str) else ""
        ev["commit"] = ok and bool(GIT_COMMIT_RE.search(cmd))
        ev["test"] = ok and bool(TEST_COMMAND_RE.search(cmd))
        ev["edit"] = ev["name"] in EDIT_TOOLS


def compaction_rows(events, session_id, project):
    rows = []
    markers = [i for i, ev in enumerate(events) if ev["kind"] == "marker"]
    prev_marker = -1
    for mi in markers:
        ev = events[mi]
        meta = ev["meta"]
        window = events[prev_marker + 1:mi]

        def dirty(clean):
            seen_edit = False
            for w in window:
                if w["kind"] != "tool_call":
                    continue
                if clean(w):
                    seen_edit = False
                elif w["edit"]:
                    seen_edit = True
            return seen_edit

        model = None
        for w in reversed(events[:mi]):
            if w["kind"] == "usage":
                model = w["model"]
                break

        last = None
        for w in reversed(events[:mi]):
            if w["kind"] in ("tool_result", "assistant_tool", "assistant_end", "assistant_other", "person"):
                last = w["kind"]
                break
        mid_turn = last in ("tool_result", "assistant_tool")

        read_before = {
            w["input"].get("file_path")
            for w in events[:mi]
            if w["kind"] == "tool_call" and w["name"] == "Read"
        }
        after = events[mi + 1:]
        next_marker = next((j for j, w in enumerate(after) if w["kind"] == "marker"), len(after))
        after = after[:next_marker]
        calls_after = [w for w in after if w["kind"] == "tool_call"][:REREAD_WINDOW_CALLS]
        rereads = sum(
            1 for w in calls_after
            if w["name"] == "Read" and w["input"].get("file_path") in read_before
        )

        alone_calls = 0
        for w in after:
            if w["kind"] == "person":
                break
            if w["kind"] == "tool_call":
                alone_calls += 1

        person_soon = 0
        ends = set()
        for w in after:
            if w["kind"] == "assistant_end":
                ends.add(w["id"])
                if len(ends) >= SOON_TURNS:
                    break
            elif w["kind"] == "person":
                person_soon += 1

        rows.append({
            "session_id": session_id,
            "project": project,
            "timestamp": ev["ts"] or "",
            "trigger": meta.get("trigger", ""),
            "pre_tokens": meta.get("preTokens", ""),
            "post_tokens": meta.get("postTokens", ""),
            "model": model or "",
            "mid_task_commit": dirty(lambda w: w["commit"]),
            "mid_task_commit_or_test": dirty(lambda w: w["commit"] or w["test"]),
            "mid_turn": mid_turn,
            "rework_rereads": rereads,
            "continued_alone": alone_calls >= CONTINUED_ALONE_CALLS,
            "person_messages_soon": person_soon,
        })
        prev_marker = mi
    return rows


def session_row(events, session_id, project):
    responses = [ev for ev in events if ev["kind"] == "usage"]
    if not responses:
        return None
    contexts = [
        r["input_tokens"] + r["cache_read_input_tokens"] + r["cache_creation_input_tokens"]
        for r in responses
    ]
    peak = max(contexts)
    if peak < LONG_SESSION_TOKENS:
        return None
    cost = sum(sum(r[k] * w for k, w in COST_WEIGHTS.items()) for r in responses)
    commits = sum(1 for ev in events if ev["kind"] == "tool_call" and ev["commit"])
    models = defaultdict(int)
    for r in responses:
        models[r["model"]] += 1
    return {
        "session_id": session_id,
        "project": project,
        "first_timestamp": next((ev["ts"] for ev in events if ev.get("ts")), "") or "",
        "model": max(models, key=models.get),
        "responses": len(responses),
        "peak_context": peak,
        "share_above_450k": round(sum(c > HIGH_CONTEXT_TOKENS for c in contexts) / len(contexts), 4),
        "exposure": sum(max(0, c - EXPOSURE_FLOOR_TOKENS) for c in contexts),
        "cost_units": round(cost, 1),
        "commits": commits,
        "cost_units_per_commit": round(cost / commits, 1) if commits else "",
        "compactions": sum(1 for ev in events if ev["kind"] == "marker"),
    }


# ---------------------------------------------------------------- aggregation


def share(rows, key):
    return round(sum(1 for r in rows if r[key]) / len(rows), 3) if rows else None


def mean(values):
    return round(statistics.mean(values), 1) if values else None


def compaction_summary(rows):
    pre = [r["pre_tokens"] for r in rows if isinstance(r["pre_tokens"], (int, float))]
    return {
        "count": len(rows),
        "share_mid_task_commit": share(rows, "mid_task_commit"),
        "share_mid_task_commit_or_test": share(rows, "mid_task_commit_or_test"),
        "share_mid_turn": share(rows, "mid_turn"),
        "mean_pre_tokens": mean(pre),
        "median_pre_tokens": statistics.median(pre) if pre else None,
        "mean_rework_rereads": round(statistics.mean(r["rework_rereads"] for r in rows), 2) if rows else None,
        "share_continued_alone": share(rows, "continued_alone"),
        "mean_person_messages_soon": round(statistics.mean(r["person_messages_soon"] for r in rows), 2) if rows else None,
    }


def session_summary(rows):
    if not rows:
        return {"long_sessions": 0}
    cost = sum(r["cost_units"] for r in rows)
    commits = sum(r["commits"] for r in rows)
    return {
        "long_sessions": len(rows),
        "mean_share_above_450k": round(statistics.mean(r["share_above_450k"] for r in rows), 3),
        "mean_exposure": round(statistics.mean(r["exposure"] for r in rows)),
        "median_exposure": statistics.median(r["exposure"] for r in rows),
        "total_cost_units": round(cost),
        "total_commits": commits,
        "cost_units_per_commit": round(cost / commits) if commits else None,
    }


def grouped(rows, keyfn, summarize):
    groups = defaultdict(list)
    for r in rows:
        groups[keyfn(r)].append(r)
    return {k: summarize(v) for k, v in sorted(groups.items())}


def month(ts):
    return ts[:7] if ts else "unknown"


def build_summary(comp_rows, sess_rows, stats):
    return {
        "inputs": stats,
        "compactions": {
            "overall": compaction_summary(comp_rows),
            "by_trigger": grouped(comp_rows, lambda r: r["trigger"], compaction_summary),
            "by_model": grouped(comp_rows, lambda r: r["model"] or "unknown", compaction_summary),
            "by_month": grouped(comp_rows, lambda r: month(r["timestamp"]), compaction_summary),
        },
        "long_sessions": {
            "overall": session_summary(sess_rows),
            "by_model": grouped(sess_rows, lambda r: r["model"], session_summary),
            "by_month": grouped(sess_rows, lambda r: month(r["first_timestamp"]), session_summary),
        },
    }


# ---------------------------------------------------------------- driver


def transcript_files(projects_dir):
    for folder in sorted(os.listdir(projects_dir)):
        fdir = os.path.join(projects_dir, folder)
        if not os.path.isdir(fdir):
            continue
        for name in sorted(os.listdir(fdir)):
            path = os.path.join(fdir, name)
            if name.endswith(".jsonl") and os.path.isfile(path):
                yield folder, name[: -len(".jsonl")], path


def analyse(projects_dir, since=None):
    stats = {"files": 0, "malformed_lines": 0, "sessions_with_markers": 0,
             "markers_auto": 0, "markers_manual": 0, "markers_other": 0}
    comp_rows, sess_rows = [], []
    for project, session_id, path in transcript_files(projects_dir):
        stats["files"] += 1
        events = load_events(path, stats)
        classify_calls(events)
        rows = compaction_rows(events, session_id, project)
        if since:
            rows = [r for r in rows if r["timestamp"][:10] >= since]
        if rows:
            stats["sessions_with_markers"] += 1
        for r in rows:
            key = "markers_" + (r["trigger"] if r["trigger"] in ("auto", "manual") else "other")
            stats[key] += 1
        comp_rows.extend(rows)
        srow = session_row(events, session_id, project)
        if srow and (not since or srow["first_timestamp"][:10] >= since):
            sess_rows.append(srow)
    return comp_rows, sess_rows, stats


def write_csv(path, rows, fields):
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


COMP_FIELDS = ["session_id", "project", "timestamp", "trigger", "pre_tokens", "post_tokens",
               "model", "mid_task_commit", "mid_task_commit_or_test", "mid_turn",
               "rework_rereads", "continued_alone", "person_messages_soon"]
SESS_FIELDS = ["session_id", "project", "first_timestamp", "model", "responses", "peak_context",
               "share_above_450k", "exposure", "cost_units", "commits",
               "cost_units_per_commit", "compactions"]


def fmt(v):
    return "-" if v is None else str(v)


def print_table(summary):
    cols = [("n", "count"), ("midCommit", "share_mid_task_commit"),
            ("midCommit|Test", "share_mid_task_commit_or_test"), ("midTurn", "share_mid_turn"),
            ("meanPre", "mean_pre_tokens"), ("medPre", "median_pre_tokens"),
            ("rereads", "mean_rework_rereads"), ("alone", "share_continued_alone"),
            ("personSoon", "mean_person_messages_soon")]
    comp = summary["compactions"]
    lines = [("group", [c[0] for c in cols])]
    lines.append(("overall", [fmt(comp["overall"][k]) for _, k in cols]))
    for section in ("by_trigger", "by_model", "by_month"):
        for name, s in comp[section].items():
            lines.append((f"{section[3:]}:{name}", [fmt(s[k]) for _, k in cols]))
    w0 = max(len(l[0]) for l in lines)
    widths = [max(len(l[1][i]) for l in lines) for i in range(len(cols))]
    for label, vals in lines:
        print(label.ljust(w0), "  ".join(v.rjust(widths[i]) for i, v in enumerate(vals)))
    print()
    ls = summary["long_sessions"]["overall"]
    print("long sessions (peak context >= 350k):", ", ".join(f"{k}={fmt(v)}" for k, v in ls.items()))
    print("inputs:", ", ".join(f"{k}={v}" for k, v in summary["inputs"].items()))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--projects-dir", default=DEFAULT_PROJECTS_DIR)
    ap.add_argument("--since", help="only compactions and sessions on or after YYYY-MM-DD")
    ap.add_argument("--out", required=True, help="directory for compactions.csv, sessions.csv, summary.json")
    args = ap.parse_args(argv)
    start = time.time()
    comp_rows, sess_rows, stats = analyse(args.projects_dir, args.since)
    stats["seconds"] = round(time.time() - start, 1)
    os.makedirs(args.out, exist_ok=True)
    write_csv(os.path.join(args.out, "compactions.csv"), comp_rows, COMP_FIELDS)
    write_csv(os.path.join(args.out, "sessions.csv"), sess_rows, SESS_FIELDS)
    summary = build_summary(comp_rows, sess_rows, stats)
    with open(os.path.join(args.out, "summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    print_table(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
