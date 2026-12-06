import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compaction_baseline as cb  # noqa: E402


class Builder:
    """Writes a synthetic transcript in the stored JSON-lines shape."""

    def __init__(self):
        self.lines = []
        self.n = 0

    def _id(self):
        self.n += 1
        return f"id{self.n}"

    def person(self, text="please do the thing"):
        self.lines.append({"type": "user", "timestamp": "2026-10-01T00:00:00Z",
                           "origin": {"kind": "human"},
                           "message": {"role": "user", "content": text}})
        return self

    def injected(self, text="<task-notification>x</task-notification>"):
        self.lines.append({"type": "user", "timestamp": "2026-10-01T00:00:00Z",
                           "message": {"role": "user", "content": text}})
        return self

    def tool(self, name, inp, error=False, result=True, ctx=1000, model="claude-test"):
        tid = self._id()
        self.lines.append({"type": "assistant", "timestamp": "2026-10-01T00:00:00Z",
                           "message": {"id": self._id(), "model": model, "stop_reason": "tool_use",
                                       "usage": {"input_tokens": 10, "cache_read_input_tokens": ctx,
                                                 "cache_creation_input_tokens": 0, "output_tokens": 5},
                                       "content": [{"type": "tool_use", "id": tid, "name": name,
                                                    "input": inp}]}})
        if result:
            self.lines.append({"type": "user", "timestamp": "2026-10-01T00:00:00Z",
                               "message": {"role": "user", "content": [
                                   {"type": "tool_result", "tool_use_id": tid, "is_error": error,
                                    "content": "ok"}]}})
        return self

    def answer(self, ctx=1000):
        self.lines.append({"type": "assistant", "timestamp": "2026-10-01T00:00:00Z",
                           "message": {"id": self._id(), "model": "claude-test", "stop_reason": "end_turn",
                                       "usage": {"input_tokens": 10, "cache_read_input_tokens": ctx,
                                                 "cache_creation_input_tokens": 0, "output_tokens": 5},
                                       "content": [{"type": "text", "text": "done"}]}})
        return self

    def marker(self, trigger="auto", pre=200000):
        self.lines.append({"type": "system", "subtype": "compact_boundary",
                           "timestamp": "2026-10-02T00:00:00Z",
                           "compactMetadata": {"trigger": trigger, "preTokens": pre}})
        self.lines.append({"type": "user", "isCompactSummary": True, "timestamp": "2026-10-02T00:00:00Z",
                           "message": {"role": "user", "content": "summary"}})
        return self

    def edit(self):
        return self.tool("Edit", {"file_path": "/a.py"})

    def bash(self, cmd, error=False):
        return self.tool("Bash", {"command": cmd}, error=error)

    def read(self, path):
        return self.tool("Read", {"file_path": path})


def run(builder, extra_raw=()):
    with tempfile.TemporaryDirectory() as root:
        proj = os.path.join(root, "-proj")
        os.makedirs(proj)
        with open(os.path.join(proj, "s1.jsonl"), "w") as fh:
            for line in builder.lines:
                fh.write(json.dumps(line) + "\n")
            for raw in extra_raw:
                fh.write(raw + "\n")
        return cb.analyse(root)


def row(builder):
    comp, _, _ = run(builder)
    assert len(comp) == 1
    return comp[0]


class MidTaskCommit(unittest.TestCase):
    def test_edit_after_commit_is_mid_task(self):
        r = row(Builder().person().bash("git commit -m x").edit().answer().marker())
        self.assertTrue(r["mid_task_commit"])

    def test_commit_after_edit_is_clean(self):
        r = row(Builder().person().edit().bash("git -C /r commit -m x").answer().marker())
        self.assertFalse(r["mid_task_commit"])

    def test_failed_commit_does_not_count(self):
        r = row(Builder().person().edit().bash("git commit -m x", error=True).answer().marker())
        self.assertTrue(r["mid_task_commit"])

    def test_previous_compaction_resets_window(self):
        b = Builder().person().edit().answer().marker().person().read("/x").answer().marker()
        comp, _, _ = run(b)
        self.assertEqual([r["mid_task_commit"] for r in comp], [True, False])


class MidTaskCommitOrTest(unittest.TestCase):
    def test_passing_test_is_clean(self):
        r = row(Builder().person().edit().bash("python3 -m unittest discover").answer().marker())
        self.assertTrue(r["mid_task_commit"])
        self.assertFalse(r["mid_task_commit_or_test"])

    def test_failing_test_is_not_clean(self):
        r = row(Builder().person().edit().bash("go test ./...", error=True).answer().marker())
        self.assertTrue(r["mid_task_commit_or_test"])


class MidTurn(unittest.TestCase):
    def test_after_tool_result(self):
        self.assertTrue(row(Builder().person().read("/x").marker())["mid_turn"])

    def test_after_tool_call_without_result(self):
        self.assertTrue(row(Builder().person().tool("Read", {"file_path": "/x"}, result=False).marker())["mid_turn"])

    def test_after_final_answer(self):
        self.assertFalse(row(Builder().person().read("/x").answer().marker())["mid_turn"])


class Rereads(unittest.TestCase):
    def test_counts_reads_of_files_read_before(self):
        b = Builder().person().read("/a").read("/b").answer().marker()
        b.read("/a").read("/c").read("/b")
        self.assertEqual(row(b)["rework_rereads"], 2)

    def test_only_first_ten_calls(self):
        b = Builder().person().read("/a").answer().marker()
        for i in range(10):
            b.read(f"/new{i}")
        b.read("/a")
        self.assertEqual(row(b)["rework_rereads"], 0)


class ContinuedAlone(unittest.TestCase):
    def test_three_calls_before_person(self):
        b = Builder().person().read("/a").marker().read("/b").read("/c").read("/d").answer().person()
        self.assertTrue(row(b)["continued_alone"])

    def test_person_speaks_first(self):
        b = Builder().person().read("/a").answer().marker().person().read("/b").read("/c").read("/d")
        self.assertFalse(row(b)["continued_alone"])

    def test_injected_messages_are_not_the_person(self):
        b = Builder().person().read("/a").marker().injected().read("/b").read("/c").read("/d")
        self.assertTrue(row(b)["continued_alone"])


class PersonMessagesSoon(unittest.TestCase):
    def test_counts_within_three_turns(self):
        b = Builder().person().answer().marker()
        b.person().answer().person().answer().person().answer().person().answer()
        self.assertEqual(row(b)["person_messages_soon"], 3)

    def test_zero_when_model_continues(self):
        b = Builder().person().read("/a").marker().read("/b").answer()
        self.assertEqual(row(b)["person_messages_soon"], 0)

    def test_compact_command_echo_is_not_counted(self):
        b = Builder().person().answer().marker().injected("<command-name>/compact</command-name>")
        self.assertEqual(row(b)["person_messages_soon"], 0)


class Inputs(unittest.TestCase):
    def test_malformed_lines_are_counted_and_skipped(self):
        comp, _, stats = run(Builder().person().answer().marker(), extra_raw=["{not json", "[1]"])
        self.assertEqual(stats["malformed_lines"], 2)
        self.assertEqual(len(comp), 1)

    def test_sidechain_lines_are_skipped(self):
        b = Builder().person().answer().marker()
        b.lines[-2]["isSidechain"] = True
        comp, _, _ = run(b)
        self.assertEqual(comp, [])

    def test_marker_fields(self):
        r = row(Builder().person().answer().marker(trigger="manual", pre=123))
        self.assertEqual((r["trigger"], r["pre_tokens"], r["model"]), ("manual", 123, "claude-test"))


class Sessions(unittest.TestCase):
    def test_long_session_metrics(self):
        b = Builder().person().edit().bash("git commit -m x").answer(ctx=500000).answer(ctx=360000)
        _, sess, _ = run(b)
        self.assertEqual(len(sess), 1)
        s = sess[0]
        self.assertEqual(s["commits"], 1)
        self.assertEqual(s["exposure"], 100010)
        self.assertEqual(s["share_above_450k"], 0.25)

    def test_short_session_excluded(self):
        _, sess, _ = run(Builder().person().answer())
        self.assertEqual(sess, [])


if __name__ == "__main__":
    unittest.main()
