# compact-thyself

A Claude Code plugin that lets Claude manage its own context window. Claude sees how full its
context is against a target, decides when to compact the conversation, starts the compaction
itself, and then carries on with its task. You type nothing.

Use it with the most capable models. Smaller models do better with automatic compaction alone.

## What Claude gets

| Part | What it is |
| --- | --- |
| Fuel gauge | One line, such as `[fuel] ctx 310.0k · target 400.0k (78%) · hard limit 950.0k`. Past the target it reads `(over by 31.0k)`. Only Claude sees it. |
| `compact_thyself` tool | Two fields: `keep`, what the summary must preserve, and `next_steps`, a prompt Claude receives after the compaction. The call ends Claude's turn; the plugin then compacts and sends `next_steps`. |

| Number | Meaning |
| --- | --- |
| Target | Where a compaction is wanted. Claude compacts near it at the end of a unit of work, and may pass it to finish one. |
| Hard limit | Where Claude Code compacts by itself: the automatic compaction point, or the model window when automatic compaction is off. |

- The gauge comes with each prompt you send, and on a tool result each time the context has
  grown by 5% of the target since the last line.
- The tool description gives Claude the rules: keep working below the target, compact at the
  next end of a unit of work near or past it, never break off a unit of work to compact.
- There is no gauge line while the token count is unknown, such as right after a compaction.
- A compaction that cannot start yet is retried when the session next goes idle, up to three
  times, then dropped with a notice. A blocked compaction sends no follow-up prompt and shows a
  notice. Interrupting the turn that called the tool drops the request.

## Install

In a Claude Code session:

```
/plugin marketplace add kylesnowschwartz/compact-thyself
/plugin install compact-thyself@compact-thyself
```

Then run `/reload-plugins`, or start a new session. To update, run
`claude plugin update compact-thyself@compact-thyself` in a shell.

To install from a local clone, give the clone's path to `/plugin marketplace add` instead.

## Settings

| Setting | Where | Default |
| --- | --- | --- |
| Target (tokens) | The plugin's `target_tokens` option, in the plugin's row of `/plugin` or under `pluginConfigs` in settings | `0`: 40% of the model window |
| Hard limit | Claude Code's own: the **Auto-compact** row in `/config`, and the `CLAUDE_CODE_AUTO_COMPACT_WINDOW` environment variable | Near the model window |

- Keep automatic compaction on as a backstop, and keep its point well above the target.
- A target at or above the hard limit is read as 80% of the hard limit.

## Compaction log

Each compaction the plugin runs adds one JSON line to `compactions/<session id>.jsonl` in the
plugin's data folder (`~/.claude/plugins/data/`, in the folder named for this plugin); a session
with no known id uses `unknown.jsonl`. Each session has its own file, so sessions that compact at
the same moment do not overwrite each other's lines. A line holds the time, session,
folder, outcome, the context size when Claude called the tool, the target, the hard limit, and
the size before and after.

## Limits

- Main conversation only. Subagents get no gauge, and the tool refuses them.
- The follow-up prompt shows in the transcript as a prompt from the compact-thyself plugin.
- The hard limit is read once per model window size, from a local estimate with no extra
  requests.
- A queued request is lost if the plugin reloads before the compaction starts.

## Development

- `claude plugin test .` runs the plugin tests in `tests/`.
- `eval/` holds a long-run evaluation project; `eval/README.md` explains how to run and score it.
- `baseline/` measures past compactions from stored transcripts; see `baseline/README.md`.

## License

MIT
