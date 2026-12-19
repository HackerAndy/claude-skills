# ui-design-principles

A ruleset Claude follows when it designs, wireframes or reviews a web or mobile app's screens.

    /plugin install ui-design-principles --marketplace HackerAndy/claude-skills

What it covers:

1. **14 principles**, each tied to a named psychology law (Hick's, Miller's, Fitts's, Jakob's and others): clarity, focused-not-bare screens, chunking, clear at a glance, wayfinding, visual-first, workflow maps, consistency, error prevention, reversibility, system status, behind-the-scenes visibility, and context and the ask.
2. **Context and the ask:** before wording or laying out a screen, Claude writes its context card: where the user came from and what they clicked, what they already know and entered, what this screen asks of them, what they need to answer, what's missing, and what comes next. The heading, wording and layout come from that card.
3. **A decision checklist** to run on every screen, and **a conflict-resolution order** for when principles disagree.

To review a running app with screenshots and scores, use `ux-usability-review`, which applies the same context card to each step of a real flow.
