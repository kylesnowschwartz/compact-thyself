import { expect, test } from 'claude-code/testing'
import { gaugeLine } from '../hooks/gauge'

const TOOL = 'mcp__compact-thyself__compact_thyself'
const SUMMARY = { role: 'user', text: 'summary', toolUses: [] }

test('gauge line formats known and unknown figures', () => {
  expect(gaugeLine(41234, 200000)).toBe('[fuel] ctx 41.2k/200.0k (21%)')
  expect(gaugeLine(41234, undefined)).toBe('[fuel] ctx 41.2k')
  expect(gaugeLine(undefined, 200000)).toBeUndefined()
})

test('main-conversation tool results carry the gauge, against the auto-compact point', async ($, on) => {
  on('session.usage', (_, e) => ({
    value: {
      startedAt: 0,
      rateLimits: [],
      context: {
        tokens: 80000,
        window: 200000,
        percent: 40,
        breakdown: (e as { breakdown?: string }).breakdown
          ? ({ isAutoCompactEnabled: true, autoCompactThreshold: 160000 } as never)
          : undefined,
      },
    },
  }))
  on('tool.call', () => ({ result: 'ok' }))

  const main = await $.tool.call({ tool: 'Bash', command: 'ls' })
  expect(main.context).toEqual(['[fuel] ctx 80.0k/160.0k (50%)'])

  const sub = await $.tool.call({ tool: 'Bash', command: 'ls', agentId: 'a1' })
  expect(sub.context).toBeUndefined()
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
