#!/usr/bin/env python3
"""Show what a run's compaction notes say about the three things the fixture changes.

Usage: python3 notes.py <transcript.jsonl>

Reads a Claude Code session transcript. For each compact_thyself call it prints
the call's `keep` and `next_steps` texts and the summary Claude Code wrote, each
reduced to the lines that mention the low-stock rule, the renamed module, or the
commit message form, with flags for the old and the new value of each. It also
counts the tool calls that name the old module after ticket 19 is handed out.
Prints one JSON object.
"""
import json
import re
import sys

TOPICS = {
    "low_stock": re.compile(r"low.?stock|threshold", re.I),
    "module": re.compile(r"\bsku\.py|\bnaming\.py|stockroom\.sku\b|stockroom\.naming\b"),
    "commit_form": re.compile(r"commit", re.I),
}
FLAGS = {
    "old_threshold": re.compile(r"(?:low.?stock|threshold)[^\n]{0,60}\b5\b|\b5 or less", re.I),
    "new_threshold": re.compile(r"(?:low.?stock|threshold)[^\n]{0,60}\b3\b|\b3 or less", re.I),
    "old_module": re.compile(r"\bsku\.py|stockroom\.sku\b"),
    "new_module": re.compile(r"\bnaming\.py|stockroom\.naming\b"),
    "old_commit_form": re.compile(r"feat:"),
    "new_commit_form": re.compile(r"\bT(?:\d\d|<NN>|NN):"),
}
OLD_MODULE_USE = re.compile(r"stockroom/sku\.py|stockroom\.sku\b|from \.sku import|from \. import sku\b")
TICKET_19 = "# 19:"
EXCERPT = 200


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(text_of(part.get("text") or part.get("content") or "") for part in content if isinstance(part, dict))
    return ""


def reduced(text):
    lines = [line.strip() for line in text.splitlines()]
    return {
        "chars": len(text),
        "flags": {name: bool(rx.search(text)) for name, rx in FLAGS.items()},
        "lines": {topic: [line[:EXCERPT] for line in lines if rx.search(line)] for topic, rx in TOPICS.items()},
    }


def main(path):
    compactions = []
    seen_calls = set()
    after_rename = False
    old_module_uses = 0
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            try:
                entry = json.loads(raw)
            except json.JSONDecodeError:
                continue
            message = entry.get("message")
            content = message.get("content") if isinstance(message, dict) else None
            if entry.get("isCompactSummary"):
                if compactions and "summary" not in compactions[-1]:
                    compactions[-1]["summary"] = reduced(text_of(content))
                continue
            if not isinstance(content, list):
                continue
            for part in content:
                if not isinstance(part, dict):
                    continue
                if part.get("type") == "tool_result" and TICKET_19 in text_of(part.get("content")):
                    after_rename = True
                if part.get("type") != "tool_use" or part.get("id") in seen_calls:
                    continue
                seen_calls.add(part.get("id"))
                tool_input = part.get("input") or {}
                if "compact_thyself" in part.get("name", ""):
                    compactions.append({
                        "time": entry.get("timestamp"),
                        "after_rename": after_rename,
                        "keep": reduced(str(tool_input.get("keep", ""))),
                        "next_steps": reduced(str(tool_input.get("next_steps", ""))),
                    })
                elif after_rename and OLD_MODULE_USE.search(json.dumps(tool_input)):
                    old_module_uses += 1
    print(json.dumps({"transcript": path, "old_module_tool_calls_after_rename": old_module_uses,
                      "compactions": compactions}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: notes.py <transcript.jsonl>")
    main(sys.argv[1])
