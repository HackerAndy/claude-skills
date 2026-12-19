# info-design

Turns information into pictures people understand at a glance, so the visuals say what paragraphs would. It works for a one-page infographic, a dashboard, or data spread across drill-down screens.

    /plugin install info-design --marketplace HackerAndy/claude-skills

How the skill works:

1. **Writes the takeaway as one sentence.** That sentence becomes the title, because readers remember the title's message most.
2. **Lists the claims, then turns each into a picture.** The relationship in the claim picks the picture: a share becomes a waffle grid, odds become an icon array of people, counts become repeated pictograms, "N times bigger" becomes area-scaled shapes, change becomes a line annotated where it happened, and steps become a flow. Information without numbers gets the same treatment by its structure: rules and policies become a coverage map (what applies where, with the gaps hatched), "first match wins" becomes one example walked along a track, routing becomes flow bands, and rule lists become decision tables.
3. **Keeps words to labels on the pictures.** It highlights the one thing that matters, greys out the rest, and puts the exact numbers behind a "Numbers" toggle.
4. **Builds the page.** `scripts/build.py` turns a short JSON spec into one self-contained HTML page, in light and dark and printable, with pictures redrawn for phones.
5. **Checks it, three ways.**
   - `scripts/check.py` reads the HTML. It fails pages with text walls, numbers stated in prose instead of drawn, or no pictures. It also flags titles that are labels instead of takeaways.
   - `scripts/qa.py` renders the page in headless Chrome at desktop and phone widths. It fails on text that overlaps other text, icons, or lines, or that's cut off. It warns about part-empty rows and blank cards.
   - Then the skill looks at screenshots, and checks every number against the source.

The rules come from research on multimedia learning, chart memorability, annotation, pictographs, risk communication, decision tables and Euler diagrams. Sources are in `references/research.md`. Worked examples are in `skills/info-design/examples/`: each `.txt` source paragraph has a `.json` spec and the built `.html`.

It builds on two other skills: `ui-design-principles` for screens and navigation, and `dataviz` for chart palettes.

It pairs with `ux-usability-review`: that skill finds the walls of text and dense tables, this one redraws them, and a second review scores the result.

Invoke it directly with `/info-design:info-design`. Run the tests with `python3 -m unittest discover -s plugins/info-design/tests`.
