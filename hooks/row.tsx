import type { Register } from 'claude-code'

const SHORT_VIEW_LINES = 6

type On = Parameters<Register>[0]

/**
 * Draws the tool call's row in the transcript: a status mark and the tool name, then `keep` and
 * `next_steps` as labeled blocks of wrapped plain text. The normal view shows
 * the first lines of each; the full view (ctrl+o) shows all of both. A field
 * with no text yet, as while the call is being written, is left out. A build
 * that refuses the tree draws its own row.
 */
export function drawCallRow(on: On, tool: string, title: string): void {
  on('ui.render', { component: 'ToolUse', props: { tool } }, async ($, e) => {
    const { Box, Text } = $.ui.resolve(e)
    const input = (e.props.input ?? {}) as { keep?: unknown; next_steps?: unknown }
    const maxLines = e.props.isExpanded ? undefined : SHORT_VIEW_LINES
    const field = (label: string, value: unknown, marginTop: number) =>
      typeof value === 'string' && value !== '' ? (
        <Box flexDirection="column" marginTop={marginTop}>
          <Text dimColor>{label}</Text>
          <Box paddingLeft={2}>
            <Text wrap="wrap" maxLines={maxLines}>{value}</Text>
          </Box>
        </Box>
      ) : null
    return (
      <Box flexDirection="column" marginTop={1}>
        <Text>
          <Text color={e.props.isErrored ? 'error' : 'success'}>⏺</Text> <Text bold>{title}</Text>
        </Text>
        <Box flexDirection="column" paddingLeft={2}>
          {field('keep', input.keep, 0)}
          {field('next_steps', input.next_steps, 1)}
        </Box>
      </Box>
    )
  }).catch(($, e, next) => next(e))
}
