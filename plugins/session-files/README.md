# session-files

A Claude Code mod that adds a **Project** pane beside the chat. At the top it tracks the project's goals; below that is the file tree.

## Goals

Each project lists 2 to 4 goals in `.claude/goals.md`: one `## Name` heading per goal, a sentence on what it means, and `- Helps:` / `- Hurts:` lines with concrete signs. `/goals` sets them up with a short interview when the file doesn't exist yet.

- **Steering:** Claude sees the goals on every request. If a request would clearly work against a goal, it asks you before doing any work.
- **Scoring:** after each turn a separate, small model call (Haiku) scores what was actually changed against every goal: -2 to +2, or `·` when the turn had nothing to do with it, with a one-line reason. Claude doesn't grade its own work.
- **Trend:** the pane shows each goal's total over the last 10 turns with a sparkline of the running sum, so one planned step back doesn't read as a failure. Three turns in a row that touch no goal show a drift warning.
- **History:** every score is kept in `.claude/goals-log.jsonl` (last 200 turns), so the trend survives between sessions.

## Files

The file tree highlights:

- **●** files Claude edited in this session (bold, in Claude's color)
- git status for each file: **M** modified · **U** new · **A** added · **R** renamed · **D** deleted · **!** conflict
- a dot on any folder with changes inside

The pane opens when a session starts and refreshes every few seconds and after each edit or shell command. Press **v** to show only changed files, **r** to refresh, and click a folder to collapse it. `/files` reopens the pane if you close it. Outside a git repo it lists the folder's files and highlights only Claude's edits.

Files Claude edits outside the project (settings, a temp folder, another repository) are listed at the bottom under a short folder label such as `.claude/` or `Temp/`, with just the file name, never the full path. Windows paths (backslashes, drive letters) are handled.

## Install

At the prompt of a Claude Code terminal session:

```
/plugin install session-files --marketplace HackerAndy/claude-skills
```

Answer `y` to add the marketplace, then pick a scope (user scope loads it in every session).

From a shell:

```bash
claude plugin install session-files --marketplace HackerAndy/claude-skills
```

In the Claude desktop app, where `/plugin` doesn't run: click **+** next to the prompt box, then **Plugins** → **Add marketplace** with `HackerAndy/claude-skills`, then **Add plugin**. A mod installed at user scope from a terminal also loads in the desktop app.

## Develop

```bash
claude plugin validate plugins/session-files
claude plugin test plugins/session-files
```
