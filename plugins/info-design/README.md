# info-design

Turns information into visuals people understand at a glance. It works for a one-page infographic, a dashboard, or enterprise data across many drill-down screens.

    /plugin install info-design --marketplace HackerAndy/claude-skills

How the skill works:

1. **Picks the mode.** "Explain" is a one-page infographic that tells one story. "Explore" is a dashboard or app screen that the reader comes back to with their own questions.
2. **Finds the message.** It works out the audience, their questions, and the takeaway.
3. **Ranks everything into must see, should see, and can see.** Every number gets a "compared to what?".
4. **Picks an honest visual for each kind of information** (`references/visual-choice.md`).
5. **Structures the page, or maps the screens before building them** (`references/multi-screen.md`): overview, then drill-down, with one shared set of colors and names, filters always visible, and density matched to each role.
6. **Applies a visual system, then checks the result** with the 5-second, squint, grayscale, honesty, and states tests.

A standalone request produces a self-contained HTML page. Inside an app's codebase, it applies the same rules to that app's UI.

It builds on two other skills: `ui-design-principles` for screens and navigation, and `dataviz` for chart colors and marks.

Invoke it directly with `/info-design:info-design`.
