---
name: relation-atlas
description: >-
  Draw how records relate as a Relation Atlas: one self-contained HTML page with three linked, drill-down views
  (Orbit, a radial edge-bundled ring; River, an alluvial flow from start to finish; Lens, one record in the
  middle with everything it touches) in a glyph-coded visual language where a shape is a kind and a colour is a state,
  and missing links show as dashed orange gaps. Use when the user asks to visualize, map or explore relationships,
  links, dependencies, traceability, lineage, coverage or "how everything connects" across records, files, specs,
  requirements, stories, services, tickets, tables, people or any entries that point at each other; when they ask for
  "the relation atlas", "orbit/river/lens", "that relationship map style", or to apply this look to a new dataset.
---

# Relation Atlas

A Relation Atlas shows a set of linked records three ways on one page, each a click away from the others:

| View | Picture | Answers |
|---|---|---|
| **Orbit** | Every record on a ring, grouped under coloured bands; bundled lines carry each to the hub it belongs to (inner ring). Click a band to go inside: the ring redraws with only that group (its sub-groups become the bands, links that leave it wait as dashed stops at the bottom), every record named; breadcrumb or Esc goes up. Pinch, ⌘/Ctrl-scroll, double-click or + / − / Fit zoom; drag empty space to pan. Double-click a dot opens it in the Lens. Click a hub (inner ring) to see only the records that use it. Click the middle for a list of everything in view; a record's name is as clickable as its dot. The legend shows only what Orbit draws, and lights up the shape, state and hub of what you point at. Hover: its dependencies arc across the middle. | What is there, how is it grouped, where does it live |
| **River** | Alluvial (Sankey) flow: each record is one unit of water from its group through each facet column. Missing links pool in dashed orange "no X yet" banks. The left bank is the groups Orbit is showing (one place shared by both: go inside a group in either and both follow). Click a group to go inside; click any other bank to follow it and open a panel of what flows through, where it comes from and goes on to; click a stream for the records in it. Esc, breadcrumb, pinch / ⌘-scroll zoom as in Orbit. Switching tabs, Orbit's ring unrolls into the left bank and rolls back up. | Where does each group end up, and where are the gaps |
| **Lens** | One record as a big page card. Above: its parent. Left: what it needs first and what needs it. Right: its facets as chips. Below: its chain (e.g. rules → examples → tests) as index cards → tickets → rosettes, joined by lines. Click any card to dive. | Everything about one record, down to proof |

Orbit and River open a detail drawer with "Open in the Lens". Every view has an address (`#orbit-2` inside group 2, `#orbit-s2` only group 2's own records, `#river`, `#lens-<id>`).

## The look (keep all of it)

Read `references/design-language.md` before changing anything visual. The essentials:

1. **A shape is a kind.** Each kind of record has one glyph (flag, person, page, card, ticket, rosette, cube, window, drum, ...), the same everywhere: legend, ring, chips, cards.
2. **A colour is a state** (idea → proven on a fixed scale). **A hue is a group** (muted categorical palette). Never mix the two roles.
3. **Missing is drawn, not listed:** dashed orange outline on a soft orange fill. A gap is visible without reading.
4. **Only the camera moves.** No idle motion, pulsing or particles. Transitions run only on a click (ring turn, river re-flow, Lens dive), and are instant under reduced motion.
5. **Real data only.** Every shape is a real record and every line a real link. Never pad with invented records.
6. Text is a label, not the message. Counts sit next to shapes; tooltips carry the rest.

## How to make one

1. **Find the records and their links.** Read the source (files, a database export, a spec folder, an API). Decide:
   - the **items** (the records at the centre: requirements, stories, services, tables, people)
   - their **kinds** (a glyph each; mark grouping kinds such as epics `"umbrella": true`)
   - **groups** (6–12 at most: parts, journeys, teams, domains)
   - **states** (an ordered scale; or reuse idea/sketch/buildable/settled/proven)
   - **facets** (things each item points at, in flow order: module → code file → test; service → data store). The first facet is Orbit's inner ring.
   - an optional **chain** per item (up to 3 levels that link level to level, e.g. rules → examples → tests).
2. **Write an extractor script** in the user's project (for example `design/atlas/extract.py`) that reads the real source and writes `atlas.json` in the format in `references/data-format.md`. Keep it re-runnable, so the page can be rebuilt as the data changes. Don't hand-type the data.
3. **Build:** `python3 <this skill>/scripts/build_atlas.py atlas.json out.html [--theme theme.css]`. It checks the data first (unique ids, links that exist, known glyphs) and lists problems in plain words.
4. **Fit the project's look.** If the project has its own colours and fonts (a tokens file, CSS variables, a report template), write a `theme.css` that sets the same token names (`--paper`, `--surface`, `--ink`, `--muted`, `--line`, `--accent`, `--warn`, `--s1`..`--s5`, `--p1`..`--p12`, `--f-display`, `--f-body`, `--f-mono`) for light and dark, and pass `--theme`. Otherwise keep the defaults.
5. **Look once.** Screenshot `#orbit`, `#orbit-1`, `#river` and `#lens-<a rich record>` in headless Chrome (`--force-prefers-reduced-motion --virtual-time-budget=3000 --screenshot`), and read the console (`--enable-logging=stderr --dump-dom`, grep `CONSOLE`). Fix clipped labels or empty views; check one light-mode shot (`--blink-settings=preferredColorScheme=1`).
6. **Deliver.** Save the HTML where the project keeps such pages. Publish it as an artifact when the user wants a link. Tell the user, in plain words, what each view shows for *their* data and the biggest gaps the River reveals.

`examples/demo.json` (made by `examples/make_demo.py`, a made-up bike shop) shows every field in use; `examples/demo.html` is its built page.

## Fixing from the page

When the person wants to correct records on the picture (move one to another group, change what it needs first), serve
the built page from a small local server that implements the two endpoints in `references/data-format.md` ("Fixing
from the page"). Rules: every change is previewed as the file and line before and after, nothing is written until the
person presses "Write it", each write is done by the project's own tool where it has one (not by hand-editing in the
server), the page is rebuilt from the changed files, and Undo is offered. Work on a copy first when the source is
someone's real project, and say so on the page (`"where"`).

## Sizing

- Up to ~400 items and ~40 nodes per River column read well. Beyond that, split by group or pre-filter.
- Keep group names short (they ride on the ring band). Use `"short": "basename"` on a facet whose values are paths.
- Labels truncate to fit; full text is always in the tooltip, drawer and Lens.
- The data is inlined so the page opens by double-click. Over ~2 MB of data, trim long text fields first.

## Don't

- Don't swap in a generic chart library or a force-directed hairball; the three views are the design.
- Don't add views that need prose to explain; if a picture needs a paragraph, change the picture.
- Don't colour by kind or put state in a shape; that breaks the shape/colour contract.
