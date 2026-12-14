# requirements-gathering

Interviews you about a project, one question at a time, then writes a requirements document (.docx) you can hand to a developer or vendor.

    /plugin install requirements-gathering --marketplace HackerAndy/claude-skills

How the skill works:

1. **Reads what you've already shared** (notes, files, code) and skips questions those answer.
2. **Asks one question at a time,** suggesting a likely answer where it can, reflecting back what it heard, and probing vague answers until they're testable.
3. **Flags contradictions right away** and records every "not sure" as an open question.
4. **Covers seven areas:** foundation and stakeholders, current state, scope, functional requirements, non-functional requirements, data, and delivery and governance.
5. **Writes the Word document** with the `docx` skill: requirements tables with IDs, priorities and acceptance criteria, plus a decision log, open questions and assumptions.

If you already have messy requirements documents to clean up or combine, use `brd-consolidator` instead.

Invoke it directly with `/requirements-gathering:requirements-gathering`.
