# compact-thyself

A Claude Code plugin that lets Claude manage its own context window. Claude sees how full its
context is after every tool call, decides when to compact the conversation, starts the compaction
itself, and then carries on with its task. You type nothing.

## What Claude gets

| Part | What it is |
| --- | --- |
| Fuel gauge | One line after each tool result, such as `[fuel] ctx 82.4k/160.0k (52%)`: tokens in use, out of the point where automatic compaction would fire (or the model window). Only Claude sees it. |
| `compact_thyself` tool | Two fields: `keep`, what the summary must preserve, and `next_steps`, a prompt Claude receives after the compaction. The call ends Claude's turn; the plugin then compacts and sends `next_steps`. |

- The tool description tells Claude when to compact: after a finished sub-task, before a large
  read, or when the gauge is high; never mid-edit.
- There is no gauge line while the token count is unknown, such as right after a compaction.
- A compaction that cannot start yet is retried when the session next goes idle, up to three
  times, then dropped with a notice. A blocked compaction sends no follow-up prompt and shows a
  notice. Interrupting the turn that called the tool drops the request.

## Install

In a Claude Code session, with the path to this folder:

```
/plugin marketplace add /path/to/compact-thyself
/plugin install compact-thyself@compact-thyself
```

To update, run `claude plugin update compact-thyself@compact-thyself` in a shell.

## Recommended setting

Keep automatic compaction on (the **Auto-compact** row in `/config`) as a late backstop. To make
it fire before the full model window, set the `CLAUDE_CODE_AUTO_COMPACT_WINDOW` environment
variable to a token count; the gauge measures against that point.

## Limits

- Main conversation only. Subagents get no gauge, and the tool refuses them.
- The follow-up prompt shows in the transcript as a prompt from the compact-thyself plugin.
- The gauge reads the auto-compaction point once per model window size, from a local estimate
  with no extra requests.
- A queued request is lost if the plugin reloads before the compaction starts.

## License

MIT
