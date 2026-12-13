import { expect, test } from 'claude-code/testing'
import { gaugeLine, isGaugeDue, targetTokens } from '../hooks/gauge'

const TOOL = 'mcp__compact-thyself__compact_thyself'
const SUMMARY = { role: 'user', text: 'summary', toolUses: [] }

function usage(tokens: () => number) {
  return (_: unknown, e: unknown) => ({
    value: {
      startedAt: 0,
      rateLimits: [],
      context: {
        tokens: tokens(),
        window: 200000,
        percent: 0,
        breakdown: (e as { breakdown?: string }).breakdown
          ? ({ isAutoCompactEnabled: true, autoCompactThreshold: 160000 } as never)
          : undefined,
      },
    },
  })
}

test('gauge line shows the target, the standing against it, and the hard limit', () => {
  expect(gaugeLine(310000, 400000, 950000)).toBe('[fuel] ctx 310.0k · target 400.0k (78%) · hard limit 950.0k')
  expect(gaugeLine(431000, 400000, 950000)).toBe('[fuel] ctx 431.0k · target 400.0k (over by 31.0k) · hard limit 950.0k')
  expect(gaugeLine(41234, undefined, undefined)).toBe('[fuel] ctx 41.2k')
  expect(gaugeLine(undefined, 400000, 950000)).toBeUndefined()
})

test('the target is the configured count, else 40% of the window, and sits below the hard limit', () => {
  expect(targetTokens(undefined, 1000000, 950000)).toBe(400000)
  expect(targetTokens(0, 1000000, 950000)).toBe(400000)
  expect(targetTokens(80000, 1000000, 200000)).toBe(80000)
  expect(targetTokens(undefined, 1000000, 300000)).toBe(240000)
  expect(targetTokens(500000, 1000000, 300000)).toBe(240000)
})

test('the gauge is due at first and then after growth of 5% of the target', () => {
  expect(isGaugeDue(1000, undefined, 400000)).toBe(true)
  expect(isGaugeDue(119999, 100000, 400000)).toBe(false)
  expect(isGaugeDue(120000, 100000, 400000)).toBe(true)
})

test('tool results carry the gauge only when it is due, main conversation only', async ($, on) => {
  let tokens = 40000
  on('session.usage', usage(() => tokens))
  on('tool.call', () => ({ result: 'ok' }))

  const sub = await $.tool.call({ tool: 'Bash', command: 'ls', agentId: 'a1' })
  expect(sub.context).toBeUndefined()

  const first = await $.tool.call({ tool: 'Bash', command: 'ls' })
  expect(first.context).toEqual(['[fuel] ctx 40.0k · target 80.0k (50%) · hard limit 160.0k'])

  tokens = 43000
  const soon = await $.tool.call({ tool: 'Bash', command: 'ls' })
  expect(soon.context).toBeUndefined()

  tokens = 44000
  const grown = await $.tool.call({ tool: 'Bash', command: 'ls' })
  expect(grown.context).toEqual(['[fuel] ctx 44.0k · target 80.0k (55%) · hard limit 160.0k'])
})

test('the configured target replaces the default', { options: { target_tokens: 50000 } }, async ($, on) => {
  on('session.usage', usage(() => 60000))
  on('tool.call', () => ({ result: 'ok' }))
  const ran = await $.tool.call({ tool: 'Bash', command: 'ls' })
  expect(ran.context).toEqual(['[fuel] ctx 60.0k · target 50.0k (over by 10.0k) · hard limit 160.0k'])
})

test('each prompt carries the gauge, and counts as shown', async ($, on) => {
  on('session.usage', usage(() => 40000))
  on('tool.call', () => ({ result: 'ok' }))
  const seen: (readonly string[] | undefined)[] = []
  on('prompt.submit', (_, e) => {
    seen.push(e.context)
    return { text: e.text }
  })

  await $.prompt.submit({ text: 'hello' } as never)
  await $.prompt.submit({ text: 'again' } as never)
  expect(seen).toEqual([
    ['[fuel] ctx 40.0k · target 80.0k (50%) · hard limit 160.0k'],
    ['[fuel] ctx 40.0k · target 80.0k (50%) · hard limit 160.0k'],
  ])

  const ran = await $.tool.call({ tool: 'Bash', command: 'ls' })
  expect(ran.context).toBeUndefined()
})

test('a compaction is logged with the reading at the call', async ($, on) => {
  const written: { path: string; text: string }[] = []
  on('session.usage', usage(() => 90000))
  on('session.compact', () => ({ messages: [SUMMARY], tokensBefore: 90000, tokensAfter: 20000 }) as never)
  on('prompt.submit', (_, e) => ({ text: e.text }))
  on('session.state', (_, e) => ({ status: e.status }))
  on('process.hookEnv', () => ({ value: { CLAUDE_PLUGIN_DATA: '/data' } }))
  on('clock.now', () => ({ value: 0 }))
  on('session.id', () => ({ value: 's1' }))
  on('session.cwd', () => ({ value: '/work' }))
  on('fs.read', () => ({ value: 'earlier\n' }))
  on('fs.write', (_, e) => {
    written.push(e as never)
    return { value: undefined }
  })

  await $.tool.run({ tool: TOOL, keep: 'k', next_steps: 'n' } as never)
  await $.session.state({ status: 'idle' })

  expect(written.length).toBe(1)
  const [write] = written
  expect(write?.path).toBe('/data/compactions/s1.jsonl')
  const [earlier, added] = (write?.text ?? '').split('\n')
  expect(earlier).toBe('earlier')
  expect(JSON.parse(added ?? '')).toEqual({
    time: '1970-01-01T00:00:00.000Z',
    sessionId: 's1',
    cwd: '/work',
    outcome: 'compacted',
    attempt: 1,
    tokensAtCall: 90000,
    target: 80000,
    hardLimit: 160000,
    tokensBefore: 90000,
    tokensAfter: 20000,
  })
})

test('no gauge when tokens are unknown', async ($, on) => {
  on('session.usage', () => ({ value: { startedAt: 0, rateLimits: [], context: { window: 200000 } } }))
  on('tool.call', () => ({ result: 'ok' }))
  const ran = await $.tool.call({ tool: 'Bash', command: 'ls' })
  expect(ran.context).toBeUndefined()
})

test('a subagent is denied', async $ => {
  const ran = await $.tool.run({ tool: TOOL, keep: 'k', next_steps: 'n', agentId: 'a1' } as never)
  expect(typeof ran.deny).toBe('string')
})

test('the call queues the request and ends the turn; idle compacts then submits', async ($, on) => {
  const calls: string[] = []
  on('session.compact', (_, e) => {
    calls.push(`compact:${e.instructions}`)
    return { messages: [SUMMARY] } as never
  })
  on('prompt.submit', (_, e) => {
    calls.push(`submit:${e.text}`)
    return { text: e.text }
  })
  on('session.state', (_, e) => ({ status: e.status }))

  const ran = await $.tool.run({ tool: TOOL, keep: 'the goal', next_steps: 'do step 2' } as never)
  expect(ran.isEnd).toBe(true)
  expect(calls).toEqual([])

  await $.session.state({ status: 'idle' })
  expect(calls).toEqual(['compact:the goal', 'submit:do step 2'])

  await $.session.state({ status: 'idle' })
  expect(calls.length).toBe(2)
})

test('a skipped compaction sends no follow-up prompt', async ($, on) => {
  const calls: string[] = []
  on('session.compact', () => ({ skip: 'blocked' }))
  on('prompt.submit', (_, e) => {
    calls.push('submit')
    return { text: e.text }
  })
  on('ui.toast', (_, e) => {
    calls.push(`toast:${(e as { text: string }).text}`)
    return { value: undefined }
  })
  on('session.state', (_, e) => ({ status: e.status }))

  await $.tool.run({ tool: TOOL, keep: 'k', next_steps: 'n' } as never)
  await $.session.state({ status: 'idle' })
  expect(calls.some(c => c === 'submit')).toBe(false)
  expect(calls.some(c => c.startsWith('toast:') && c.includes('skipped'))).toBe(true)
})

test('a rejected compaction retries at the next idle', async ($, on) => {
  let tries = 0
  const submitted: string[] = []
  on('session.compact', () => {
    tries += 1
    if (tries === 1) throw new Error('a turn is running')
    return { messages: [SUMMARY] } as never
  })
  on('prompt.submit', (_, e) => {
    submitted.push(e.text)
    return { text: e.text }
  })
  on('session.state', (_, e) => ({ status: e.status }))

  await $.tool.run({ tool: TOOL, keep: 'k', next_steps: 'go on' } as never)
  await $.session.state({ status: 'idle' })
  expect(submitted).toEqual([])
  await $.session.state({ status: 'idle' })
  expect(tries).toBe(2)
  expect(submitted).toEqual(['go on'])
})

test('aborting the turn drops the request', async ($, on) => {
  let tries = 0
  on('session.compact', () => {
    tries += 1
    return { messages: [SUMMARY] } as never
  })
  on('session.state', (_, e) => ({ status: e.status }))
  on('turn.complete', () => ({ text: '' }))

  await $.tool.run({ tool: TOOL, keep: 'k', next_steps: 'n' } as never)
  await $.turn.complete({ reason: 'aborted', answer: '', durationMs: 1, isAborted: true, turnId: 't1' })
  await $.session.state({ status: 'idle' })
  expect(tries).toBe(0)
})

const NOTE_START = '[compact-thyself] The compaction you asked for did not run'

test('a message that starts a turn first cancels the queued compaction and tells Claude', async ($, on) => {
  let tries = 0
  const written: string[] = []
  const seen: (readonly string[] | undefined)[] = []
  on('session.compact', () => {
    tries += 1
    return { messages: [SUMMARY] } as never
  })
  on('prompt.submit', (_, e) => {
    seen.push(e.context)
    return { text: e.text }
  })
  on('session.state', (_, e) => ({ status: e.status }))
  on('process.hookEnv', () => ({ value: { CLAUDE_PLUGIN_DATA: '/data' } }))
  on('clock.now', () => ({ value: 0 }))
  on('session.id', () => ({ value: 's1' }))
  on('session.cwd', () => ({ value: '/work' }))
  on('fs.read', () => ({ value: '' }))
  on('fs.write', (_, e) => {
    written.push((e as { text: string }).text)
    return { value: undefined }
  })

  await $.tool.run({ tool: TOOL, keep: 'k', next_steps: 'n' } as never)
  await $.prompt.submit({ text: 'a report', origin: { kind: 'task-notification' } } as never)
  expect(seen[0]?.some(c => c.startsWith(NOTE_START))).toBe(true)
  expect(written.map(w => JSON.parse(w)).map(r => [r.outcome, r.reason])).toEqual([
    ['cancelled', 'a new turn started first (task-notification)'],
  ])

  await $.prompt.submit({ text: 'the next message' } as never)
  expect(seen[1]?.some(c => c.startsWith(NOTE_START)) ?? false).toBe(false)
  await $.session.state({ status: 'idle' })
  expect(tries).toBe(0)

  const again = await $.tool.run({ tool: TOOL, keep: 'k', next_steps: 'n' } as never)
  expect(again.isEnd).toBe(true)
})

test('a message delivered into the running turn, or a slash command, leaves the compaction queued', async ($, on) => {
  const submitted: string[] = []
  const seen: (readonly string[] | undefined)[] = []
  on('session.compact', () => ({ messages: [SUMMARY] }) as never)
  on('prompt.submit', (_, e) => {
    submitted.push(e.text)
    seen.push(e.context)
    return { text: e.text }
  })
  on('session.state', (_, e) => ({ status: e.status }))

  await $.tool.run({ tool: TOOL, keep: 'k', next_steps: 'go on' } as never)
  await $.prompt.submit({ text: 'typed over the turn', turnId: 't1' } as never)
  await $.prompt.submit({ text: '/branch', command: { name: 'branch', args: '' } } as never)
  expect(seen.flat().some(c => c?.startsWith(NOTE_START))).toBe(false)
  await $.session.state({ status: 'idle' })
  expect(submitted).toEqual(['typed over the turn', '/branch', 'go on'])
})

test('a turn that starts with no prompt cancels the queued compaction', async ($, on) => {
  let tries = 0
  on('session.compact', () => {
    tries += 1
    return { messages: [SUMMARY] } as never
  })
  on('session.state', (_, e) => ({ status: e.status }))
  on('turn.start', (_, e) => ({ turnId: e.turnId }))

  await $.tool.run({ tool: TOOL, keep: 'k', next_steps: 'n' } as never)
  await $.turn.start({ text: 'x', turnId: 't2', agentId: 'sub' } as never)
  await $.turn.start({ text: 'x', turnId: 't3' } as never)
  await $.session.state({ status: 'idle' })
  expect(tries).toBe(0)
})

test('a compaction refused while a new turn starts is cancelled, not tried again', async ($, on) => {
  let tries = 0
  on('session.compact', async () => {
    tries += 1
    await $.prompt.submit({ text: 'a report', origin: { kind: 'peer' } } as never)
    throw new Error('a turn is in flight')
  })
  on('prompt.submit', (_, e) => ({ text: e.text }))
  on('session.state', (_, e) => ({ status: e.status }))

  await $.tool.run({ tool: TOOL, keep: 'k', next_steps: 'n' } as never)
  await $.session.state({ status: 'idle' })
  await $.session.state({ status: 'idle' })
  expect(tries).toBe(1)
})

const ROW = { plugin: 'compact-thyself', surface: 'terminal', component: 'ToolUse', requestId: 'call-1' } as const
const CALL = { tool_use_id: 'call-1', isRunning: false, isErrored: false, isInterrupted: false }

test('the call row shows keep and next_steps as plain text under their labels', async $ => {
  const keep = 'Goal: do the tickets.\n\nFiles: `__pycache__/` and *flags stay as written.'
  const ui = await $.ui.mount({ ...ROW, props: { ...CALL, tool: TOOL, input: { keep, next_steps: 'Do ticket 2.' } } })

  expect((await ui.find({ type: 'Text', text: /^compact_thyself$/ }))?.text).toBe('compact_thyself')
  expect((await ui.find({ type: 'Text', text: /Goal/ }))?.text).toBe(keep)
  expect((await ui.find({ type: 'Text', text: /ticket 2/ }))?.text).toBe('Do ticket 2.')
  await ui.unmount()
})

test('the row of any other tool is left to Claude Code', async ($, on) => {
  on('ui.render', ($, e) => {
    const { Text } = $.ui.resolve(e)
    return <Text>engine</Text>
  })
  const ui = await $.ui.mount({ ...ROW, props: { ...CALL, tool: 'Bash', input: { command: 'ls' } } })

  expect((await ui.find({ type: 'Text' }))?.text).toBe('engine')
  await ui.unmount()
})

test('the call row shows only the tool name while the call has no text yet', async $ => {
  const ui = await $.ui.mount({ ...ROW, props: { ...CALL, isRunning: true, tool: TOOL, input: {} } })

  expect((await ui.find({ type: 'Text', text: /^compact_thyself$/ }))?.text).toBe('compact_thyself')
  expect(await ui.find({ type: 'Text', text: /^keep$/ })).toBeUndefined()
  await ui.unmount()
})
