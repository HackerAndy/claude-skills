---
name: info-design
description: Turn information into pictures people grasp at a glance, so visuals say what paragraphs would. Works for an infographic or one-pager from notes, a report, or data; a dashboard; or app screens. Turns each claim into the picture that shows it (waffles for shares, icon arrays for odds, pictograms, area scales, annotated trends, funnels, timelines) and non-numeric information into its structure (coverage maps for rules and policies, a walked example for 'first match wins', routing bands, decision tables). Keeps words to labels, builds a self-contained HTML page from a JSON spec, and audits it by script. Use for an infographic, one-pager, visual summary, "make this easy to understand", "visualize this", a visual learner, a dashboard, a text-heavy data UI, or rules, policies or settings that are hard to grasp. Builds on ui-design-principles and dataviz; pairs with ux-usability-review. For record relationships use relation-atlas; for process diagrams, bpmn-mapper or archify.
---

# Info design: show it, don't say it

**The goal:** a reader looks for a few seconds and already knows what minutes of reading would have told them. The pictures carry the message. Words only label the pictures and state the takeaway.

A page of number tiles and paragraphs fails, even if it looks clean. "Revenue $4.2M" in a box is still text. "Revenue $4.2M" next to a taller bar beside last year's shorter one is a picture.

## Why this works (the evidence, in one breath)

- **Words plus pictures beat words alone** by a very large margin: median effect d = 1.35 across 13 experiments (Mayer, 2021).
- **Labels placed on the picture**, not in a caption or paragraph, beat separated text in 9 of 9 tests (d = 0.82, Mayer's spatial contiguity).
- **Highlighting the one thing that matters and saying it in the headline** made viewers about 2.5 times more likely to get the main point than a clean, neutral chart (Ajani et al., 2021).
- **The title is read most and remembered most.** People recall the title's message even over what the chart shows (Borkin et al., 2015; Kong et al., 2018).
- **Icons of real, recognizable things** (people, cars, homes) that *are* the data help memory. Decoration that encodes nothing hurts it (Haroz et al., 2015; Borkin et al., 2013).
- **"Visual learner" isn't a fixed type** (Pashler et al., 2008), but pictures help nearly everyone. So design visuals-first for every reader, and keep the exact numbers one click away.

Sources and design consequences: `references/research.md`.

## The workflow

### 1. Pick the mode

| | **Explain** (infographic, one-pager, briefing) | **Explore / monitor** (dashboard, app screens) |
|---|---|---|
| Headline | The takeaway as a sentence: "Returns fell 18% after the policy change" | A neutral label: "Returns, last 90 days" |
| Order | One reading path, top to bottom | Overview first, then filter, then details on demand |
| Words | Title, short section claims, labels on pictures | Labels, units, status words |

Pick per screen: an executive summary is "explain", the screens under it are "explore". For multi-screen work, read `references/multi-screen.md`.

### 2. Write the message, then list the claims

1. **Who reads it, and what will they do?** Decide, approve, fix, or learn.
2. **Write the takeaway as one sentence** of 16 words or fewer. It becomes the title. If the material supports no clear takeaway, say so rather than inventing one.
3. **List every claim** the reader should come away with, as short sentences: "Most of the budget is salaries." "1 in 7 patients has a side effect." "The data centre uses 400 times what a home does." Keep 3 to 7. Move the rest into the "Numbers" detail or cut it.

### 3. Translate each claim into a picture

This is the core step. Read the claim and find the **relationship** it states. The relationship picks the picture, not the data type and not what looks impressive.

| The claim says... (signal words) | Draw it as | Block |
|---|---|---|
| a share of a whole: "most", "a third", "62% of", "split between" | a 10×10 waffle grid, each square = 1% | `waffle` |
| shares across a few groups or years | 100% stacked bars, labelled in the segments | `stack` |
| odds or risk: "1 in 7", "chance", "rate per person" | an icon array of people with the affected ones filled in; two side by side to compare | `icon_array` |
| a count of real things: people, cars, homes, dollars | rows of repeated icons, one icon = a round number | `pictogram` |
| sheer size: "N times bigger", huge vs tiny, unfamiliar units | shapes sized by area, plus "X is N× Y" and a familiar comparison | `scale` |
| ranking or comparing items: "biggest", "most", "worst" | sorted bars, labelled at the ends, the one that matters highlighted | `bars` |
| change over time: "grew", "since", "dropped after" | a line with the causes written **at the point** they happened | `trend` |
| before → after for several items | a slope chart: rising lines and falling lines are visible at once | `slope` |
| A vs B on several measures | mirrored bars, winner bright and loser grey | `versus` |
| a goal: "on track", "behind", "target" | a bar against a target tick with a three-level status icon | `progress` |
| how something works, steps, a sequence | numbered icon steps with arrows | `flow` |
| drop-off between steps: "conversion", "only X made it" | a funnel with the biggest drop called out | `flow` + `funnel` |
| when things happened, history, roadmap | a proportional timeline with phases | `timeline` |
| the status of many items over time | a grid of status cells with shape icons | `heatgrid` |
| one headline number | the big number **with** a bar against its comparison, and a trend line | `hero` |
| an insight with no data behind it | one icon and at most 25 words, used once or twice per page | `callout` |

**Information without numbers** (rules, policies, permissions, settings, how something works) has a shape too. Name the structure first, then draw it:

| The information is... (signal words) | Draw it as | Block |
|---|---|---|
| what covers what: "applies to", "only for", "except", "everything else", gaps | areas split into sides, each item placed where it applies, nested items inside the one they sit within, catch-alls as fills, gaps hatched | `regions` |
| an order that decides: "priority", "first match wins", "checked in turn", "falls back to" | a track of stops, with one real example walked along it until something takes it | `track` |
| where things go: "routed to", "ends up in", "goes to" | bands from sources to destinations, width = how many | `flowbands` |
| a list of if → then rules the reader still works with | a decision table: one column per condition, type style instead of "contains"/"starts with", outcome in color | `decision_table` |
| steps someone follows | numbered icon steps | `flow` |
| what happens when | a timeline | `timeline` |

**A policy with no counts:** leave `value` out everywhere (the blocks draw no bars then) and skip `flowbands`, which needs amounts; never invent numbers to fill a picture. Leave `date` out when the source has none. Two `track`s are fine when the source names two different order effects that trip people up; keep each stop's text to a few words.

One set of rules usually holds several structures at once. Give each question the reader brings its own picture: "what does this cover?" → `regions`, "why did this happen?" → `track`, "where does it all go?" → `flowbands`, "which rule do I edit?" → `decision_table`. Group by what the reader thinks in (the account, the channel, the team), not by the internal ID. Drawing the structure often reveals what the list hides: a gap no rule covers, a rule that only works because of its order, a rule that never fires. Those findings become the title and the headings.

The full tables, with what to avoid and the honesty rules, are in `references/visual-translation.md`.

**Translation examples:**

- "Salaries are 62% of spending, rent 18%, software 11%" → waffle with three colors. The reader sees "mostly salaries" before reading a number.
- "The drug cuts headaches from 3 in 20 patients to 1 in 20" → two icon arrays of 20 people each. The difference is two filled figures, and anyone can count them.
- "A data centre uses 4,000 MWh a year, a home 10" → two circles by area, plus "A data centre is 400× a home". Add "≈ 400 homes" in a note if the reader needs a familiar anchor.
- "Signups grew after the April ad campaign, dipped with the June price rise" → a trend line with "Ad campaign starts" at April and "Price rise" at June, on the line itself.
- "Rule 10: subject contains 'refund' → Billing. Rule 15: subject contains 'charge' → Billing. Lowest number wins" → a `track` walking "Refund for double charge" past 10 (✓ match) with 15 marked "would match too, never asked". `examples/ticket-routing` shows all four information blocks.

### 4. Compose the page

1. **Title** = the takeaway sentence. A small kicker above it names the topic.
2. **Hero picture first.** The biggest claim gets the largest, top-most picture. Size shows importance.
3. **2 to 4 sections**, each headed by a **claim** ("Most of the money goes to people"), not a topic ("Budget"). Numbered when order matters. A closing "What happens next" section may keep that plain heading; don't invent a claim for it.
4. **Source and date** at the bottom.
5. **Vary the pictures.** Three icon-array pairs in a row read as one repeated picture, and the eye stops looking. When two claims share a comparison (sleep by school, mood by sleep), give the bigger one the picture and the smaller one a different form (a slope, a bar pair, a note).

### 5. Make each picture speak

- **Label on the picture.** Put names and values on or next to the marks. Use a legend only when direct labels won't fit.
- **Focus.** Draw the thing that matters in the accent color and everything else in grey. Use one emphasis color, two at most.
- **Annotate where it happened.** A short phrase (8 words or fewer) at the point on the line beats a sentence under the chart.
- **Pictograms are data, never decoration.** Use the icon of the thing being counted, repeat it rather than enlarging one, and group it in fives. No background images, clip art, or ornamental icons.
- **Make big or strange numbers concrete.** Re-express them in familiar things: homes, football fields, a day's wages.
- **Say it twice, once in each form.** A number next to its picture helps recall. A sentence that only repeats what the picture already shows is clutter, so cut it. Keep words that add *why* or *so what*.
- **Word budget:** title ≤ 16 words, section heading ≤ 12, note or annotation ≤ 25, prose on the whole page ≈ 150–250 words. No paragraphs.

### 6. Stay honest

Bars start at zero. Area encodes value as area, never width. No 3D. Use the same scale wherever things are compared side by side. Show forecasts and incomplete periods differently (dashed). Give percent changes with their base. Cite the source and its date. Details: `references/visual-translation.md`.

### 7. Build it

**A standalone page** (infographic, one-pager, briefing): write a JSON spec and let the builder draw it. Paths below are relative to this skill's folder.

```bash
python3 scripts/build.py spec.json -o page.html   # warns when words exceed budget
python3 scripts/check.py page.html                # reads the HTML: text walls, bare numbers, no pictures, label titles
python3 scripts/qa.py page.html                   # renders it (desktop + phone): overlaps, cut-off text, gaps, blank cards
```

- Every block and field is in `references/blocks.md`.
- `examples/` holds worked specs, each built from a paragraph of text.
- The page is one self-contained HTML file: inline SVG, light and dark, printable. Each picture hides its exact numbers behind a "Numbers" toggle, and has a text alternative for screen readers.
- Fill every grid row: 3 thirds, 2 halves, or 1 full. Side by side, pair blocks of about the same height: two waffles; a waffle and a single 100-icon array; a waffle and a slope or trend with `"height": 260`. An icon array with `compare` is about 150px taller than a waffle, so pair it with another compared array, or give it the full row. Waffles and icon arrays don't stretch, so at full width they leave empty space; keep them at half. The builder warns about part-empty rows, and `qa.py` about blank cards.
- When it's done and the user named no format, publish it as a private artifact (Artifact tool) and give the file path too. If they asked for a file, give the file only.
- Need a picture the blocks don't cover? Hand-write SVG in the same style, with the same rules, and still run `check.py`.

**Redoing a screen of an existing app** (a mockup to compare, before touching its code):
1. Find the message the screen hides. A row of equal number boxes usually buries it: one of them is the problem. If a `ux-usability-review` report exists for the screen, start from its findings: walls of text, dense tables, a concept explained in a paragraph, and a screen whose ask can't be said in one sentence are what this skill redraws.
2. Build the visual part with the builder, in the app's own look: its colours as `palette`, its `font`.
3. Keep what makes it a tool. Tables people act on (Edit, Turn off), search and filters stay. Give them the same treatment: a small bar for each row's size, a flag on rows that need attention. The builder doesn't draw working tables, so write that part by hand in the same style.
4. Don't draw what the tool part already shows. A chart that repeats the table's bars is cut.
5. Use the same made-up or real figures for the before and the after, so the comparison is fair. Two full-width app screens compare better stacked than squeezed side by side.

**Inside an app's codebase:** apply the same translation table with the app's chart library and design system. Port a block's drawing logic from `scripts/build.py` when the library lacks it. Save a rendered screen as HTML and run `check.py` on it; `qa.py` works on any page whose charts are inline SVG with class `viz`.

### 8. Check it, by script and by eye

1. **`check.py` passes.** It needs pictures to outweigh prose, no text block over 30 words, no number dumps, and a sentence title. For dense analyst screens, raise its limits with flags rather than ignoring it.
2. **`qa.py` passes.** It renders the page in headless Chrome at desktop and phone widths and fails on overlapping or cut-off text. It warns about part-empty rows and blank cards. Fix every FAIL. Fix WARNs by re-pairing blocks or changing spans.
3. **Look at it.** Neither script judges meaning: a label that repeats its value, a unit on the wrong number, a picture that tells the wrong story. Build with `--theme light` and again with `--theme dark`, take screenshots (`chrome --headless=new --screenshot=out.png --window-size=1120,3000 file:///…/page.html`, plus a phone check at `--window-size=500,3000`: headless Chrome won't lay out narrower than about 500px, so a 400px shot looks clipped when it isn't), and read them. Then check every number on the page against the source.
4. **Cover-the-words test:** hide everything but the title. Can you still see the story in the shapes? If not, the words are doing the work. Go back to "Translate each claim into a picture".
5. **5-second test:** can you state the takeaway after 5 seconds? For a screen people use, also say its one ask in a plain sentence (what it wants from the reader, and what they need to answer it). If you can't, the layout isn't done. To score a working screen properly, hand it to the `ux-usability-review` skill after the redesign; it judges wording and flow in the context of how the user got there.
6. **Squint test:** blur your eyes. Does the most important thing stand out first?
7. **Grayscale test:** every status and category stays distinguishable (status uses icon shapes as well as color).
8. **Honesty:** zero baselines, area scaling, shared scales, source cited.
9. **Explore mode only:** every summary drills down, and every screen shows its time range, filters, and data freshness. Loading, empty, stale, and error states look deliberate.

## Explaining your design

When you show the result, tie each choice to the claim it serves ("an icon array because '3 in 20' is a risk, and people read risk better as counted figures"), not to an adjective like "clean" or "modern". Mention the takeaway title and anything you cut.

This skill owns the information → picture decisions. `ui-design-principles` owns screens and navigation, and `dataviz` owns chart palettes. Defer to them for those details.
