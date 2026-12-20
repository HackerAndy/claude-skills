---
name: idea
description: Capture a new idea for the project as a short, build-ready spec in the repo's IDEAS.md backlog, after at most three clarifying questions, without touching any code. Use when the user types /idea, or says "idea:", "add to the backlog", "note this idea for later", "park this", or "save this for later" about a feature or change. Also lists the backlog (/idea with no text), helps pick the next idea (/idea pick), and marks ideas done or dropped.
argument-hint: "<rough idea> | pick | done <n> | drop <n>"
allowed-tools: Read, Grep, Glob, Edit, Write, AskUserQuestion, Bash(git rev-parse:*), Bash(git log:*), Bash(git status:*), Bash(date:*)
---

# idea

The user gets ideas faster than they can finish and test the current work. This skill lets them park an idea properly, shaped well enough that Claude can build it later without more back and forth, while the main work carries on in another session.

Arguments: `$ARGUMENTS`

## Hard rules

- **Never change code.** The only file you may create or edit is `IDEAS.md` at the repo root. No other edits, no builds, no tests, no installs, no `git add` or commit. Another session may be working in this same folder.
- **At most three questions, in one batch.** Clarifying must not turn into a new project. If the idea is already clear, ask none.
- **Don't start building**, even if the user says "and go ahead". Reply that it's saved, and that it should be built after the current change is tested and committed.

## Find the backlog

Run `git rev-parse --show-toplevel` and use `IDEAS.md` there. If not in a git repo, use the current folder. If the file doesn't exist, create it with:

```markdown
# Ideas backlog

Parked ideas, written so Claude can build them later. Finish and test the current change before taking one off this list.
```

## What to do, by argument

### A rough idea (any other text)

1. **Ground it (quickly).** Read IDEAS.md for duplicates or overlaps. Skim only the code the idea touches (a few Grep/Glob/Read calls), so the spec names the real files and terms. If it duplicates an existing idea, say so and offer to merge into that entry instead.
2. **Find the gaps** that would block a clean build later: what exactly it should do, where in the app, how we'd know it works, what it should not do. Ignore anything you can decide yourself from the code.
3. **Ask** the gaps that matter, max three, in a single AskUserQuestion call, each with your recommended answer first. If AskUserQuestion isn't available, ask them in one short numbered message with recommendations and wait.
4. **Write the entry**, appended to IDEAS.md, numbered one higher than the highest existing number:

```markdown
## 7. Dark mode toggle in settings
- **Status:** new · **Added:** 2026-12-20 · **Size:** S | M | L
- **Why:** one line on the problem or benefit.
- **What to build:** 2–5 bullets, concrete, naming real files, routes or components.
- **Done when:** checks a person could run to confirm it works (these become the test).
- **Not in scope:** what to leave out.
- **Notes:** anything learned from the code, dependencies on other ideas, or risks. Omit if none.
```

   Size: S is under an hour of work, M a session, L more (suggest splitting L ideas).
5. **Confirm** in two lines: the idea's number and title, and "Saved to IDEAS.md. Back to the current work." Nothing more.

### No argument

Show the backlog as a short table: number, title, status, size. Skip done and dropped ones, and say how many were skipped.

### `pick`

Help choose one idea to do next. Read the open ideas, then recommend one with a single-sentence reason (small, unblocks others, or most value). Ask the user to confirm in one question. On yes, set its status to `next`. Only one idea may be `next` at a time; set any other back to `new`. Do not start building it.

### `done <n>` / `drop <n>`

Set that idea's status to `done` or `dropped`, add today's date, and confirm in one line.
