# idea-backlog

Capture ideas without derailing the work in progress.

    /plugin install idea-backlog --marketplace HackerAndy/claude-skills

Open a second Claude session in the same project, next to the one doing the work, and type:

    /idea add a dark mode toggle to the settings page

1. Claude reads just enough of the repo to understand the idea.
2. It asks up to three clarifying questions, all at once, each with a recommended answer.
3. It writes a short spec (what, why, how to test, out of scope) to `IDEAS.md` at the repo root.

It never edits code, runs builds, or commits, so the working session is not disturbed.

- `/idea` with no text lists the backlog.
- `/idea pick` helps choose the one idea to do next.
- `/idea done <number>` or `/idea drop <number>` updates an idea's status.

The rule it encourages: finish and test the current change before taking anything off the backlog.
