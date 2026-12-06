# Compaction baseline

`compaction_baseline.py` measures how Claude Code compacted past conversations, from the session transcripts stored on this machine. Its output is the baseline for comparing compactions the model chooses itself.

## Run

Needs Python 3 only (standard library).

```
python3 baseline/compaction_baseline.py --out <dir> [--projects-dir ~/.claude/projects] [--since YYYY-MM-DD]
python3 -m unittest discover baseline
```

Transcripts are private, so point `--out` outside the repository. The script writes no message text, only ids, timestamps, models, counts, and flags.

| output file | contents |
|---|---|
| `compactions.csv` | one row per compaction |
| `sessions.csv` | one row per session whose context reached 350,000 tokens |
| `summary.json` | aggregates overall and by trigger, model, and month, plus input counts |

## Per compaction

| column | true or counted when |
|---|---|
| `mid_task_commit` | a file edit (Edit, Write, MultiEdit, NotebookEdit) came after the last successful `git commit`, since the session start or previous compaction |
| `mid_task_commit_or_test` | the same, with a passing test command also counting as a clean point |
| `mid_turn` | the last event before the compaction is a tool call or tool result, not a final answer or typed message |
| `rework_rereads` | Read calls, among the first 10 tool calls after, on a path Read earlier in the session |
| `continued_alone` | the model made 3 or more tool calls after, before the person typed again |
| `person_messages_soon` | messages the person typed after, before the third final answer |
| `model` | model of the last response before; empty if none |

- A compaction is a `system` line with subtype `compact_boundary`; `trigger`, `pre_tokens`, `post_tokens` come from it.
- A typed message is a user line that is not a tool result, meta line, compaction summary, or harness tag (task notification, command output, `/compact` echo). Slash commands count.
- Test runners are listed in `TEST_COMMAND_PATTERNS` in the script.

## Per long session

| column | meaning |
|---|---|
| `share_above_450k` | share of responses with context above 450,000 |
| `exposure` | sum of `max(0, context - 400,000)` over responses |
| `cost_units` | sum of input x 1.0 + cache creation x 1.25 + cache read x 0.1 + output x 5.0 |
| `commits`, `cost_units_per_commit` | successful `git commit` calls, and cost units divided by them |

- Context of a response is input + cache read + cache creation tokens. A response split across lines is counted once.
- Cost weights are relative weights between token kinds, not prices.

## Limits

- Lines are read in file order; rewound conversations are not reconstructed.
- Commits and tests are recognised from Bash command text and the tool error flag only.
