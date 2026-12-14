export type GitMark = 'M' | 'A' | 'D' | 'R' | 'U' | '?'

export type Snapshot = {
  root: string
  isGit: boolean
  files: string[]
  git: Record<string, GitMark>
}

export type ViewMode = 'all' | 'changed'

/** A file Claude edited outside the project: its slash-separated path, the short label it is grouped under, its file name. */
export type Outside = { path: string; label: string; name: string }

/** One project goal from .claude/goals.md: its heading and the text under it. */
export type Goal = { name: string; detail: string }

/** A goal's score for one turn: -2..2, or null when the turn had nothing to do with it. */
export type GoalScore = { goal: string; score: number | null; reason: string }

/** One scored turn, as a line of .claude/goals-log.jsonl. */
export type ScoredTurn = { at: string; prompt: string; scores: GoalScore[] }

declare module 'claude-code' {
  interface PluginState {
    'session-files': {
      snapshot: Snapshot
      touched: string[]
      elsewhere: Outside[]
      collapsed: string[]
      mode: ViewMode
      goals: Goal[]
      goalsText: string
      turns: ScoredTurn[]
      scoring: boolean
    }
  }
}
