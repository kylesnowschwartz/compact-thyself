# compact-thyself

A Claude Code plugin that lets Claude compact its own context. Claude sees how full its context
is against a target, compacts at the end of a unit of work, and then carries on with the task.

Use it with the most capable models. Smaller models do better with automatic compaction alone.

![Claude fixes the typos in one file, sees that its context is past the target, calls compact_thyself with what to keep and its next steps, the conversation compacts, the next steps arrive as a prompt, and Claude fixes the second file](docs/demo.gif)

The recording plays faster than real time, with the target set to 40,000 tokens for demonstration purposes.

## Install

```
/plugin marketplace add kylesnowschwartz/compact-thyself
/plugin install compact-thyself@compact-thyself
```

## How it works

- **Fuel gauge:** Claude sees a line such as `[fuel] ctx 310.0k · target 400.0k (78%) · hard limit 950.0k`.
  It comes with each prompt, and again each time the context grows by 5% of the target.
- **`compact_thyself` tool:** Claude passes `keep`, what the summary must preserve, and
  `next_steps`, the prompt it receives after the compaction. The plugin compacts, then sends
  `next_steps`.

## Settings

- **Target:** the context size where Claude should compact: 40% of the model window, which is
  400,000 tokens for a window of 1,000,000 tokens. To use a different target, enter a token
  count in the plugin's `target_tokens` option in `/plugin`, for example `300000`.
- **Hard limit:** Claude Code's own automatic compaction point (**Auto-compact** in `/config`).
  Keep it on, well above the target, as a backstop.

Each compaction adds a JSON line to `compactions/<session id>.jsonl` in the plugin's data folder
under `~/.claude/plugins/data/`.

## Limits

- Main conversation only. Subagents get no gauge, and the tool refuses them.
- A message that is already waiting when Claude calls the tool, such as a background task's
  report, starts a new turn before the compaction can run. The plugin then cancels the
  compaction and tells Claude to call the tool again after it handles the message.
- A queued compaction is lost if the plugin reloads before it starts.

## Development

`claude plugin test .` runs the tests. `eval/` and `baseline/` hold the evaluation project and
the compaction baseline script; each has its own README.

## License

MIT
