# level-set

Makes Claude a thinking partner instead of a yes-machine.

    /plugin install level-set --marketplace HackerAndy/claude-skills

- **Always on:** at session start, short rules are added to Claude's context (`hooks/rules.md`). Before acting, Claude checks each request for conflicts, duplicates, concerns, and fuzzy terms. Then it applies a confidence gate: if the request is clear and low-risk, it just does it. If something would change what gets built, it gives its opinion with evidence and asks one batched round of questions, each with a recommended answer.
- **For new ideas and plans:** the `level-set` skill runs the full check. It gathers evidence from the conversation, repo, CLAUDE.md, memory, and installed plugins, forms an opinion, and uses a short "My take → findings → questions" format.

Invoke it directly with `/level-set:level-set`. For an exhaustive design interrogation, use `grill-me`.
