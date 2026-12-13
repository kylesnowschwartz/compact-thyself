import type { EngineInterface, Register } from 'claude-code'
import { gaugeLine, isGaugeDue, targetTokens } from './gauge'
import { drawCallRow } from './row'

const TOOL_NAME = 'compact_thyself'
const FULL_NAME = 'mcp__compact-thyself__compact_thyself'
const MAX_ATTEMPTS = 3

const DESCRIPTION = `Compact this conversation yourself, then carry on with no input from the person.

You see a line like "[fuel] ctx 310.0k · target 400.0k (78%) · hard limit 950.0k" from time to time: context tokens in use, the target, and the hard limit. Past the target the line reads "(over by 31.0k)". The target is where a compaction is wanted, not a wall. At the hard limit the conversation is compacted for you, in the middle of whatever you are doing; that should never have to happen.

You decide when to compact:

1. Below the target, keep working.
2. Near or past the target, compact at the next end of a unit of work: all tests passing, the change is committed, notes are written, memory updated, ticket moved to done.
3. Do not break off a unit of work to compact. If it is almost done, finish it first, even past the target.
4. Before starting a new unit of work, compact first if that unit would probably cross the target.

keep: what the summary must preserve (goal, decisions, file paths, open problems, exact identifiers).
next_steps: a self-contained prompt you will receive after compaction. Write it for a reader who has only the summary: what to do next and how to check it.

This call ends your current turn. Send it alone, in a message with no other tool calls, after you have read the results of your earlier calls. The compaction and the follow-up prompt start right after.

A message that is already waiting, such as a background task's report, starts a new turn before the compaction can run. The compaction is then cancelled and you are told so. Handle the message, then call this tool again.`

const CANCELLED_NOTE =
  '[compact-thyself] The compaction you asked for did not run, because this message started a new turn first. Your context is as it was. Handle this message, then call compact_thyself again, with keep and next_steps written for the state at that time.'

type Reading = { tokens: number; target?: number; hardLimit?: number }
type Pending = { keep: string; nextSteps: string; attempts: number; atCall?: Reading }
type Outcome = 'compacted' | 'skipped' | 'failed' | 'cancelled'

const LOG_FOLDER = 'compactions'
const UNKNOWN_SESSION = 'unknown'

let configuredTarget: number | undefined
let pending: Pending | undefined
let isCompacting = false
let hasTurnStartedWhileCompacting = false
let logWrites: Promise<void> = Promise.resolve()
let measured: { window: number; hardLimit: number } | undefined
let shownAt: number | undefined

/**
 * The token count where Claude Code compacts by itself for a model window: the
 * auto-compaction threshold when it is on and lower, else the window. The
 * summary breakdown estimates locally and sends no token-count requests; its
 * answer is kept per window size, so it runs again only when the window changes.
 */
async function hardLimitFor($: EngineInterface, window: number): Promise<number> {
  if (measured?.window === window) return measured.hardLimit
  let hardLimit = window
  try {
    const { context } = await $.session.usage({ breakdown: 'summary' })
    const b = context.breakdown
    if (b?.isAutoCompactEnabled && b.autoCompactThreshold !== undefined && b.autoCompactThreshold > 0) {
      hardLimit = Math.min(window, b.autoCompactThreshold)
    }
  } catch {
    hardLimit = window
  }
  measured = { window, hardLimit }
  return hardLimit
}

async function currentReading($: EngineInterface): Promise<Reading | undefined> {
  const { context } = await $.session.usage()
  if (context.tokens === undefined) return undefined
  if (!Number.isFinite(context.window) || context.window <= 0) return { tokens: context.tokens }
  const hardLimit = await hardLimitFor($, context.window)
  return { tokens: context.tokens, target: targetTokens(configuredTarget, context.window, hardLimit), hardLimit }
}

/**
 * The gauge line for the model, and a note that it was shown. `always` shows
 * it whatever was shown before; otherwise it is shown only when due.
 */
async function gaugeFor($: EngineInterface, always: boolean): Promise<string | undefined> {
  const reading = await currentReading($)
  if (reading === undefined) return undefined
  if (!always && !isGaugeDue(reading.tokens, shownAt, reading.target)) return undefined
  const line = gaugeLine(reading.tokens, reading.target, reading.hardLimit)
  if (line !== undefined) shownAt = reading.tokens
  return line
}

/** The folder that holds one compaction log file per session: in the plugin's data folder, else under the home folder. */
async function logFolder($: EngineInterface): Promise<string | undefined> {
  const dataFolder = await $.process.hookEnv().then(env => env.CLAUDE_PLUGIN_DATA).catch(() => undefined)
  if (dataFolder) return `${dataFolder}/${LOG_FOLDER}`
  const home = await $.env.get('HOME').catch(() => undefined)
  return home ? `${home}/.claude/compact-thyself/${LOG_FOLDER}` : undefined
}

/** The log file name for a session id; characters that cannot sit in a file name become `_`. */
function logFileName(sessionId: string | undefined): string {
  const safe = (sessionId ?? '').replace(/[^A-Za-z0-9._-]/g, '_')
  return safe === '' || safe === '.' || safe === '..' ? `${UNKNOWN_SESSION}.jsonl` : `${safe}.jsonl`
}

/**
 * Appends one JSON line about a compaction to the session's own log file, so
 * sessions compacting at the same moment never rewrite each other's file.
 * Lines are written one at a time, so two written close together both stay.
 * `$.fs.write` creates the folder. A failure here changes nothing else.
 */
function logCompaction(
  $: EngineInterface,
  request: Pending,
  outcome: Outcome,
  detail: { tokensBefore?: number; tokensAfter?: number; reason?: string },
): Promise<void> {
  const attempt = request.attempts + 1
  logWrites = logWrites.then(() => writeLogLine($, request, outcome, attempt, detail))
  return logWrites
}

async function writeLogLine(
  $: EngineInterface,
  request: Pending,
  outcome: Outcome,
  attempt: number,
  detail: { tokensBefore?: number; tokensAfter?: number; reason?: string },
): Promise<void> {
  try {
    const folder = await logFolder($)
    if (folder === undefined) return
    const sessionId = await $.session.id().catch(() => undefined)
    const path = `${folder}/${logFileName(sessionId)}`
    const record = {
      time: new Date(await $.clock.now()).toISOString(),
      sessionId,
      cwd: await $.session.cwd().catch(() => undefined),
      outcome,
      reason: detail.reason,
      attempt,
      tokensAtCall: request.atCall?.tokens,
      target: request.atCall?.target,
      hardLimit: request.atCall?.hardLimit,
      tokensBefore: detail.tokensBefore,
      tokensAfter: detail.tokensAfter,
    }
    const earlier = await $.fs.read(path).catch(() => '')
    await $.fs.write(path, `${earlier}${JSON.stringify(record)}\n`)
  } catch {
    // The log is a record only; the compaction stands without it.
  }
}

/**
 * Cancels the queued compaction because a new turn started before it ran, so
 * a compaction only ever runs at the end of the turn that asked for it. True
 * when it cancelled one. While a compaction call is under way the answer waits
 * for that call: a call that fails is then cancelled, not tried again.
 */
async function cancelPending($: EngineInterface, startedBy: string): Promise<boolean> {
  const request = pending
  if (request === undefined) return false
  if (isCompacting) {
    hasTurnStartedWhileCompacting = true
    return false
  }
  pending = undefined
  await logCompaction($, request, 'cancelled', { reason: `a new turn started first (${startedBy})` })
  return true
}

async function runPending($: EngineInterface): Promise<void> {
  const request = pending
  if (request === undefined || isCompacting) return
  isCompacting = true
  hasTurnStartedWhileCompacting = false
  try {
    const done = await $.session.compact({ instructions: request.keep }).finally(() => {
      isCompacting = false
    })
    pending = undefined
    if (done.skip !== undefined) {
      await logCompaction($, request, 'skipped', { reason: done.skip })
      $.ui.toast(`compact-thyself: compaction was skipped (${done.skip}), so Claude's follow-up prompt was not sent.`)
      return
    }
    measured = undefined
    shownAt = undefined
    await logCompaction($, request, 'compacted', { tokensBefore: done.tokensBefore, tokensAfter: done.tokensAfter })
    await $.prompt.submit({ text: request.nextSteps })
  } catch (error) {
    if (pending !== request) return
    const reason = error instanceof Error ? error.message : String(error)
    if (hasTurnStartedWhileCompacting) {
      pending = undefined
      await logCompaction($, request, 'cancelled', { reason: `a new turn started first (${reason})` })
      return
    }
    const logged = logCompaction($, request, 'failed', { reason })
    request.attempts += 1
    if (request.attempts >= MAX_ATTEMPTS) {
      pending = undefined
      $.ui.toast(`compact-thyself: the compaction Claude asked for could not start after ${MAX_ATTEMPTS} tries and was dropped.`)
    }
    await logged
  }
}

export const register: Register = (on, options) => {
  const configured = Number(options.target_tokens)
  configuredTarget = Number.isFinite(configured) && configured > 0 ? configured : undefined

  on('session.start', async ($, e, next) => {
    shownAt = undefined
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

  on('tool.run', { tool: FULL_NAME }, async ($, e) => {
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
    const atCall = await currentReading($).catch(() => undefined)
    pending = { keep, nextSteps, attempts: 0, atCall }
    return { result: 'Compaction queued. It starts when this turn ends; then you receive your next_steps prompt.', isEnd: true }
  }).catch(($, e, next) =>
    next.called ? next(e) : { deny: 'compact-thyself failed to queue the compaction.' },
  )

  drawCallRow(on, FULL_NAME, TOOL_NAME)

  on('tool.call', async ($, e, next) => {
    const ran = await next(e)
    if (e.agentId !== undefined || ran.deny !== undefined || e.tool === FULL_NAME) return ran
    const line = await gaugeFor($, false).catch(() => undefined)
    if (line === undefined) return ran
    return { ...ran, context: [...(ran.context ?? []), line] }
  }).catch(($, e, next) => next(e))

  on('prompt.submit', async ($, e, next) => {
    if (e.command !== undefined) return next(e)
    const added: string[] = []
    const startsTurn = e.turnId === undefined
    if (startsTurn && (await cancelPending($, e.origin?.kind ?? 'unknown origin').catch(() => false))) added.push(CANCELLED_NOTE)
    const line = await gaugeFor($, true).catch(() => undefined)
    if (line !== undefined) added.push(line)
    if (added.length === 0) return next(e)
    return next({ ...e, context: [...(e.context ?? []), ...added] })
  }).catch(($, e, next) => next(e))

  on('turn.start', async ($, e, next) => {
    if (e.agentId === undefined) await cancelPending($, 'no prompt').catch(() => false)
    return next(e)
  })

  on('session.state', async ($, e, next) => {
    if (e.status === 'idle' && pending !== undefined) await runPending($)
    return next(e)
  })

  on('turn.complete', ($, e, next) => {
    if (e.agentId === undefined && e.reason === 'aborted') pending = undefined
    return next(e)
  })
}
