import type { EngineInterface, Register } from 'claude-code'
import { gaugeLine } from './gauge'

const TOOL_NAME = 'compact_thyself'
const FULL_NAME = 'mcp__compact-thyself__compact_thyself'
const MAX_ATTEMPTS = 3

const DESCRIPTION = `Compact this conversation yourself, then carry on with no input from the person.

After each tool result you see a line like "[fuel] ctx 41.2k/160.0k (26%)": context tokens in use, out of the point where automatic compaction would fire (or the model window). Automatic compaction is only a late backstop; you decide when to compact.

Good moments: a sub-task just finished, before a large read or search, or the gauge is high (around 60% or more). Bad moments: in the middle of an edit, or while facts you need are not yet written to a file or stated.

keep: what the summary must preserve (goal, decisions, file paths, open problems, exact identifiers).
next_steps: a self-contained prompt you will receive after compaction. Write it for a reader who has only the summary: what to do next and how to check it.

This call ends your current turn, so make it your last action. The compaction and the follow-up prompt start right after.`

type Pending = { keep: string; nextSteps: string; attempts: number }

let pending: Pending | undefined
let isCompacting = false
let measured: { window: number; limit: number } | undefined

/**
 * The point the gauge measures against for a model window: the auto-compaction
 * threshold when it is on and lower, else the window. The summary breakdown
 * estimates locally and sends no token-count requests; its answer is kept per
 * window size, so it runs again only when the window changes.
 */
async function gaugeLimit($: EngineInterface, window: number): Promise<number> {
  if (measured?.window === window) return measured.limit
  let limit = window
  try {
    const { context } = await $.session.usage({ breakdown: 'summary' })
    const b = context.breakdown
    if (b?.isAutoCompactEnabled && b.autoCompactThreshold !== undefined && b.autoCompactThreshold > 0) {
      limit = Math.min(window, b.autoCompactThreshold)
    }
  } catch {
    limit = window
  }
  measured = { window, limit }
  return limit
}

async function currentGauge($: EngineInterface): Promise<string | undefined> {
  const { context } = await $.session.usage()
  if (context.tokens === undefined) return undefined
  const limit = Number.isFinite(context.window) && context.window > 0
    ? await gaugeLimit($, context.window)
    : undefined
  return gaugeLine(context.tokens, limit)
}

async function runPending($: EngineInterface): Promise<void> {
  const request = pending
  if (request === undefined || isCompacting) return
  isCompacting = true
  try {
    const done = await $.session.compact({ instructions: request.keep })
    pending = undefined
    if (done.skip !== undefined) {
      $.ui.toast(`compact-thyself: compaction was skipped (${done.skip}), so Claude's follow-up prompt was not sent.`)
      return
    }
    measured = undefined
    await $.prompt.submit({ text: request.nextSteps })
  } catch {
    if (pending !== request) return
    request.attempts += 1
    if (request.attempts >= MAX_ATTEMPTS) {
      pending = undefined
      $.ui.toast(`compact-thyself: the compaction Claude asked for could not start after ${MAX_ATTEMPTS} tries and was dropped.`)
    }
  } finally {
    isCompacting = false
  }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.tool.register({
      name: TOOL_NAME,
      description: DESCRIPTION,
      inputSchema: {
        type: 'object',
        properties: {
          keep: { type: 'string', description: 'What the compaction summary must keep.' },
          next_steps: { type: 'string', description: 'Self-contained prompt you receive after the compaction.' },
        },
        required: ['keep', 'next_steps'],
      },
      isDeferred: false,
    })
    return next(e)
  })

  on('tool.run', { tool: FULL_NAME }, ($, e) => {
    if (e.agentId !== undefined) {
      return { deny: 'Only the main conversation can compact itself. A subagent cannot use this tool; finish your task and report back instead.' }
    }
    if (pending !== undefined) {
      return { deny: 'A compaction is already queued. End your turn now; it starts as soon as the turn ends.' }
    }
    const input = e as unknown as { keep?: unknown; next_steps?: unknown }
    const keep = typeof input.keep === 'string' ? input.keep : ''
    const nextSteps = typeof input.next_steps === 'string' ? input.next_steps : ''
    if (nextSteps.trim() === '') {
      return { deny: 'next_steps is empty. Give the prompt you want to receive after the compaction.' }
    }
    pending = { keep, nextSteps, attempts: 0 }
    return { result: 'Compaction queued. It starts when this turn ends; then you receive your next_steps prompt.', isEnd: true }
  }).catch(($, e, next) =>
    next.called ? next(e) : { deny: 'compact-thyself failed to queue the compaction.' },
  )

  on('tool.call', async ($, e, next) => {
    const ran = await next(e)
    if (e.agentId !== undefined || ran.deny !== undefined || e.tool === FULL_NAME) return ran
    const line = await currentGauge($).catch(() => undefined)
    if (line === undefined) return ran
    return { ...ran, context: [...(ran.context ?? []), line] }
  }).catch(($, e, next) => next(e))

  on('session.state', async ($, e, next) => {
    if (e.status === 'idle' && pending !== undefined) await runPending($)
    return next(e)
  })

  on('turn.complete', ($, e, next) => {
    if (e.agentId === undefined && e.reason === 'aborted') pending = undefined
    return next(e)
  })
}
