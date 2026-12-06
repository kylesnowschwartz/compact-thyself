/** Share of the model window used as the target when no target is configured. */
const DEFAULT_TARGET_SHARE = 0.4
/** Share of the hard limit used as the target when the target would not sit below it. */
const TARGET_SHARE_OF_HARD_LIMIT = 0.8
/** Growth since the last shown line, as a share of the target, that shows a new line. */
const SHOW_STEP_SHARE = 0.05

/** Token count in thousands with one decimal: 41234 -> "41.2k". */
export function kilo(tokens: number): string {
  return `${(tokens / 1000).toFixed(1)}k`
}

function isPositive(n: number | undefined): n is number {
  return n !== undefined && Number.isFinite(n) && n > 0
}

/**
 * The token count where a compaction is wanted: the configured count when one
 * is set, else 40% of the model window. A target at or above the hard limit
 * becomes 80% of the hard limit, so it always sits below it.
 */
export function targetTokens(configured: number | undefined, window: number, hardLimit: number): number {
  const wanted = isPositive(configured) ? configured : window * DEFAULT_TARGET_SHARE
  return Math.round(wanted >= hardLimit ? hardLimit * TARGET_SHARE_OF_HARD_LIMIT : wanted)
}

/**
 * The one-line gauge the model reads. With a target and hard limit:
 * "[fuel] ctx 310.0k · target 400.0k (78%) · hard limit 950.0k", and past the
 * target "(over by 31.0k)" in place of the percent. Without them, the token
 * count alone; undefined when the token count is unknown.
 */
export function gaugeLine(
  tokens: number | undefined,
  target: number | undefined,
  hardLimit: number | undefined,
): string | undefined {
  if (tokens === undefined || !Number.isFinite(tokens)) return undefined
  if (!isPositive(target) || !isPositive(hardLimit)) return `[fuel] ctx ${kilo(tokens)}`
  const standing = tokens > target
    ? `over by ${kilo(tokens - target)}`
    : `${Math.round((tokens / target) * 100)}%`
  return `[fuel] ctx ${kilo(tokens)} · target ${kilo(target)} (${standing}) · hard limit ${kilo(hardLimit)}`
}

/**
 * Whether a tool result carries the gauge: when no line was shown since the
 * session started or was last compacted, or the context grew by at least 5% of
 * the target since the last shown line.
 */
export function isGaugeDue(tokens: number, shownAt: number | undefined, target: number | undefined): boolean {
  if (shownAt === undefined) return true
  if (!isPositive(target)) return tokens !== shownAt
  return tokens - shownAt >= target * SHOW_STEP_SHARE
}
