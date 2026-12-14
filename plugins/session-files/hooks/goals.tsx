import { atom, read, update } from 'claude-code'
import type { EngineInterface } from 'claude-code'

import type { Goal, GoalScore, ScoredTurn } from '../types'

// Each project keeps its goals in .claude/goals.md (one "## Name" heading per goal, then what helps
// and what hurts it) and the score of every turn in .claude/goals-log.jsonl next to it.
export const GOALS_FILE = '.claude/goals.md'
export const LOG_FILE = '.claude/goals-log.jsonl'
const SCORER = 'haiku'
const KEEP = 200
const TREND = 10
const DIFF_CHARS = 12000

const goals = atom({ plugin: 'session-files', key: 'goals' } as const, [] as Goal[])
const goalsText = atom({ plugin: 'session-files', key: 'goalsText' } as const, '')
const turns = atom({ plugin: 'session-files', key: 'turns' } as const, [] as ScoredTurn[])
const scoring = atom({ plugin: 'session-files', key: 'scoring' } as const, false)

// What the current turn did, gathered as it runs and scored when it ends.
let prompt = ''
let edited = new Set<string>()
let commands: string[] = []

export function parseGoals(md: string): Goal[] {
  const out: Goal[] = []
  for (const block of md.split(/^## /m).slice(1)) {
    const [head = '', ...rest] = block.split('\n')
    const name = head.trim()
    if (name) out.push({ name, detail: rest.join('\n').trim() })
  }
  return out
}

const join = (root: string, rel: string) => root.replace(/[\\/]+$/, '') + '/' + rel

export async function loadGoals($: EngineInterface, root: string) {
  const md = await $.fs.read(join(root, GOALS_FILE)).catch(() => '')
  await update($, goalsText, () => md)
  await update($, goals, () => parseGoals(md))
  const log = await $.fs.read(join(root, LOG_FILE)).catch(() => '')
  const parsed = log
    .split('\n')
    .filter(Boolean)
    .flatMap(line => {
      try {
        return [JSON.parse(line) as ScoredTurn]
      } catch {
        return []
      }
    })
  await update($, turns, () => parsed.slice(-KEEP))
}

/** The goals as a system-prompt section, so Claude steers toward them and asks before working against one. */
export async function goalsSection($: EngineInterface) {
  const md = (await read($, goalsText)).trim()
  if (!(await read($, goals)).length) return undefined
  return {
    id: 'session-files:goals',
    scope: 'session' as const,
    text: [
      '# Project goals',
      `This project defines the goals below (${GOALS_FILE}). Every request is scored against them after it finishes.`,
      '- Prefer the approach that advances these goals when choices are otherwise equal.',
      '- If a request would clearly work against one of these goals, stop before doing any work and ask the user in one line whether to go ahead, naming the goal and why. If they confirm, go ahead: a planned step back is fine.',
      '- Requests that are neutral or unrelated to the goals (housekeeping, questions, small fixes) need no question.',
      '',
      md.slice(0, 6000),
    ].join('\n'),
  }
}

export function notePrompt(text: string) {
  prompt = text
  edited = new Set()
  commands = []
}

export function noteTool(tool: string, args: Record<string, unknown>) {
  const path = (args.file_path ?? args.notebook_path) as string | undefined
  if (path) edited.add(path)
  if (tool === 'Bash' && typeof args.command === 'string') commands.push(args.command.slice(0, 200))
}

function parseScores(text: string, list: Goal[]): GoalScore[] | undefined {
  const json = text.match(/\{[\s\S]*\}/)?.[0]
  if (!json) return undefined
  try {
    const raw = (JSON.parse(json) as { scores?: unknown }).scores
    if (!Array.isArray(raw)) return undefined
    return list.map(g => {
      const hit = raw.find(s => (s as GoalScore)?.goal === g.name) as GoalScore | undefined
      const n = typeof hit?.score === 'number' ? Math.max(-2, Math.min(2, Math.round(hit.score))) : null
      return { goal: g.name, score: n, reason: String(hit?.reason ?? '').slice(0, 140) }
    })
  } catch {
    return undefined
  }
}

/** Scores the finished turn against each goal with a separate model call, so Claude doesn't grade its own work. */
export async function scoreTurn($: EngineInterface, root: string, answer: string) {
  const list = await read($, goals)
  const asked = prompt
  if (!list.length || !asked || !root) return
  const paths = [...edited]
  const ran = commands
  notePrompt('')
  await update($, scoring, () => true)
  try {
    const diff = paths.length
      ? (await $.process.run(['git', 'diff', '-U2', '--', ...paths], { cwd: root })).stdout.slice(0, DIFF_CHARS)
      : ''
    const ask = [
      'Score one finished request against each project goal.',
      '',
      'GOALS:',
      await read($, goalsText),
      '',
      'REQUEST:',
      asked.slice(0, 2000),
      '',
      'FILES CHANGED:',
      paths.join('\n') || '(none)',
      ran.length ? '\nCOMMANDS RUN:\n' + ran.join('\n') : '',
      diff ? '\nDIFF (may be cut short):\n' + diff : '',
      '',
      "ASSISTANT'S FINAL ANSWER (may be cut short):",
      answer.slice(0, 3000),
      '',
      'For each goal give an integer score: 2 strongly advances it, 1 advances it, 0 touches it with no net effect, -1 works against it, -2 strongly works against it. Use null when the request has nothing to do with that goal. Judge what was actually done, not what was promised. Most requests move a goal by 0 or 1; reserve 2 and -2 for clear, substantial effects.',
      'Give one short reason per goal (under 15 words) citing evidence from the change.',
      'Reply with JSON only: {"scores":[{"goal":"<exact goal name>","score":<-2..2 or null>,"reason":"..."}]}',
    ].join('\n')
    const res = await $.model.complete({ model: SCORER, prompt: ask, maxTokens: 600 })
    const scores = res.isAnswered ? parseScores(res.text, list) : undefined
    if (!scores) return
    const entry: ScoredTurn = { at: new Date().toISOString(), prompt: asked.slice(0, 120), scores }
    const all = [...(await read($, turns)), entry].slice(-KEEP)
    await update($, turns, () => all)
    await $.fs.write(join(root, LOG_FILE), all.map(t => JSON.stringify(t)).join('\n') + '\n')
  } finally {
    await update($, scoring, () => false)
  }
}

export const SETUP_PROMPT = [
  `Help me set up this project's goals in ${GOALS_FILE}. These goals are tracked in a panel, and every request is scored against them.`,
  '1. Read the README and any requirements or docs first, and propose 2 to 4 goals that matter most. Fewer is better.',
  '2. Then ask me one question at a time to confirm or refine them, suggesting an answer each time.',
  '3. Each goal needs a short name (2 or 3 words), one sentence saying what it means, a "Helps:" line and a "Hurts:" line with concrete, observable signs a change advances or works against it.',
  `4. Write ${GOALS_FILE} in exactly this shape:`,
  '',
  '# Project goals',
  '',
  '## <Short name>',
  '<One sentence.>',
  '- Helps: <observable signs>',
  '- Hurts: <observable signs>',
].join('\n')

const BARS = '▁▂▃▄▅▆▇█'
function sparkline(values: number[]) {
  const lo = Math.min(...values)
  const hi = Math.max(...values)
  return values.map(v => BARS[hi === lo ? 3 : Math.round(((v - lo) / (hi - lo)) * 7)]).join('')
}

const signed = (n: number) => (n > 0 ? `+${n}` : String(n))
const scoreColor = (n: number | null) => (n === null || n === 0 ? undefined : n > 0 ? 'success' : 'error')

/** The Goals section at the top of the pane. */
export async function GoalsView($: EngineInterface, ui: { Box: any; Text: any }) {
  const { Box, Text } = ui
  const list = await read($, goals)
  const history = await read($, turns)
  const busy = await read($, scoring)
  if (!list.length) {
    return (
      <Box flexDirection="column">
        <Text bold>Goals</Text>
        <Text dimColor>No goals yet. Type /goals to set them up.</Text>
        <Text> </Text>
      </Box>
    )
  }
  const recent = history.slice(-TREND)
  const last = history[history.length - 1]
  // three turns in a row that touched no goal at all
  const drifting =
    recent.length >= 3 && recent.slice(-3).every(t => t.scores.every(s => s.score === null))

  return (
    <Box flexDirection="column">
      <Box flexDirection="row" gap={1}>
        <Text bold>Goals</Text>
        <Text dimColor>{busy ? 'scoring last turn…' : `last ${recent.length} turns`}</Text>
      </Box>
      {list.map(g => {
        const vals = recent.map(t => t.scores.find(s => s.goal === g.name)?.score ?? 0)
        const total = vals.reduce((a, b) => a + b, 0)
        let run = 0
        const cumulative = vals.map(v => (run += v))
        return (
          <Box key={'g:' + g.name} flexDirection="row" gap={1}>
            <Text wrap="truncate-end">{g.name}</Text>
            {vals.length > 1 && <Text color="claude">{sparkline(cumulative)}</Text>}
            <Text color={scoreColor(total)} bold>{signed(total)}</Text>
          </Box>
        )
      })}
      {drifting && <Text color="warning">⚠ Drifting: the last 3 turns touched no goal</Text>}
      {last && (
        <Box flexDirection="column">
          <Text dimColor wrap="truncate-end">Last: “{last.prompt}”</Text>
          {last.scores.map(s => (
            <Box key={'s:' + s.goal} flexDirection="row" gap={1}>
              <Text color={scoreColor(s.score)}>{s.score === null ? ' ·' : signed(s.score).padStart(2)}</Text>
              <Text dimColor wrap="truncate-end">{s.goal}: {s.reason || 'unrelated'}</Text>
            </Box>
          ))}
        </Box>
      )}
      <Text> </Text>
    </Box>
  )
}
