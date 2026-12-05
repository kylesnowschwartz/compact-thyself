/** Token count in thousands with one decimal: 41234 -> "41.2k". */
export function kilo(tokens: number): string {
  return `${(tokens / 1000).toFixed(1)}k`
}

/**
 * The fuel gauge line the model reads after a tool result, or undefined when
 * the tokens in use are unknown. `limit` is the point the gauge measures
 * against: the auto-compaction threshold when it is lower than the model
 * window, else the window. An unknown limit leaves out the limit and percent.
 */
export function gaugeLine(tokens: number | undefined, limit: number | undefined): string | undefined {
  if (tokens === undefined || !Number.isFinite(tokens)) return undefined
  if (limit === undefined || !Number.isFinite(limit) || limit <= 0) {
    return `[fuel] ctx ${kilo(tokens)}`
  }
  const percent = Math.round((tokens / limit) * 100)
  return `[fuel] ctx ${kilo(tokens)}/${kilo(limit)} (${percent}%)`
}
