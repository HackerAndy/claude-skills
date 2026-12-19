# Spec reference for `scripts/build.py`

The builder turns a JSON spec into one self-contained HTML page. Run it, then check the result:

```bash
python3 scripts/build.py spec.json -o page.html [--strict] [--theme light|dark]
python3 scripts/check.py page.html   # the HTML: prose, numbers, pictures, title
python3 scripts/qa.py page.html      # the rendered page: overlaps, cut-off text, gaps, blank cards
```

The builder prints a warning when a word budget is exceeded, a hero number has nothing to compare against, a grid row is left part-empty, the page has only number tiles, or there's no source. `--strict` turns warnings into a failing exit code.

Full-width pictures are drawn twice, wide and narrow, and CSS shows the right one, so on a phone each picture is laid out for the phone rather than shrunk. `check.py` counts each picture once.

## Page

```json
{
  "title": "Takeaway as a sentence, 16 words or fewer",
  "kicker": "Topic label (optional)",
  "subtitle": "One line of context, 30 words or fewer (optional)",
  "source": "Where the data comes from",
  "date": "Dec 2026",
  "theme": "auto | light | dark",
  "palette": {"bg": "#0d1222", "card": "#161c31", "ink": "#e8ebf7", "accent": "#41d1ff", "c1": "#1f7bff"},
  "font": "Poppins",
  "font_url": "https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700",
  "sections": [ { "heading": "A claim, 12 words or fewer", "blocks": [ ... ] } ]
}
```

Leave `date` out when the source has no data date (a policy, a handbook); the footer then prints only the source.

`palette`, `font` and `font_url` are for redoing a screen of an existing app in its own look (all optional). Map the app's colours onto the page's: `bg` page, `card` card, `line` borders, `ink` text, `muted` secondary text, `faint` empty cells and tracks, `base` unhighlighted marks, `accent` the highlight, `good`/`watch`/`act` status, `c1`–`c5` categories. With a palette the page has one look, so the light/dark switch goes away.

Use `"blocks": [...]` at the top level instead of `sections` for a single run. Sections are numbered when there is more than one; set `"numbered": false` to turn that off.

Category colors: `c1` blue, `c2` teal, `c3` amber, `c4` purple, `c5` pink, plus `base` grey for a neutral category (a manual queue, "other"). `c3` shares its hue with the amber "needs you" flags (`watch`, dead items, table flags), so the builder warns when a page uses both. Colors picked automatically go c1, c2, c4, c5 and then c3, so amber only appears with five categories.

## Fields every block takes

| Field | Meaning |
|---|---|
| `type` | One of the block types below |
| `span` | `full`, `half`, or `third`. Defaults: `hero` third; `waffle`, `icon_array`, `scale` half; the rest full. Fill each row: 3 thirds, 2 halves, or 1 full. A lone half leaves a gap. |
| `title` | A short heading on the card, 10 words or fewer |
| `note` | One annotation under the picture, 25 words or fewer. Use it for *why* or *so what*, never to repeat what the picture shows. |
| `highlight` | Set on rows, items, events, series, or steps: the highlighted ones get the accent color and the rest turn grey. Without a highlight, all use the accent. |

Units: `"unit": "$"` (also `€`, `£`) goes before the number. `%`, `x`, `×`, and `°…` go straight after it. Anything else follows after a space (`"cars"`, `"min"`, `"MWh"`). Within one picture, numbers share one scale: 12.4K next to 8.3K.

Icons (`icon` fields): bank, battery, bed, bolt, book, box, bug, building, calendar, car, card, cart, chart-down, chart-up, chat, check, child, chip, clock, cloud, coin, cross, doc, dot, drop, factory, flag, food, fridge, globe, heart, home, hourglass, info, laptop, leaf, lock, mail, money, people, person, phone, pill, plane, rocket, school, server, shield, ship, square, star, sun, target, tree, truck, warning, wrench.

## Blocks

### `hero`: one headline number, always with a comparison
```json
{"type": "hero", "value": 1240, "unit": "orders", "label": "Orders this week", "icon": "cart",
 "compare": {"value": 1350, "label": "target"}, "better": "up", "spark": [980, 1100, 1240]}
```
Draws the number, a status chip (▲/▼ %, plus On track / Watch / Act now), two bars on one scale, and an optional trend line. `better: "down"` is for costs, waits, and errors. `watch` (default 0.95) is the ratio of the comparison below which the status turns from Watch to Act. When `unit` is `%`, the chip gives the change in points (46% → 18% is "▼ 28 points", never "▼ 61%"). `"status": false` drops the status word (On track / Act now), which suits explainers more than dashboards.

`refs` adds more reference bars on the same scale: `"refs": [{"value": 430000, "label": "2019 record"}]` shows "nearly back to the record" as a picture.

`compare` must be **the same measure** at another time, a target, or a peer. Never a part of the number: "$310K failed vs $90K never recovered" makes a meaningless "▲ 244%". Use `bars` for part-and-whole amounts.

### `waffle`: a share of a whole
```json
{"type": "waffle", "parts": [{"label": "Salaries", "value": 4200000}, {"label": "Rent", "value": 1200000}],
 "total": 6800000, "unit": "$"}
```
A 10×10 grid where each cell is 1%. Shares are computed from the values; leftover (`total` minus the parts) is drawn faint and unlabelled, so a single part with `"total": 100` shows "61% of students" against the rest. Add a part if the rest needs a name. `unit` labels each part's own value under its share ($4.2M), so leave it out when the values are already percentages, or the page will print "$64". Use `icon` to draw cells as icons. Up to 5 parts; per-part `color` takes c1–c5, good, watch, or act.

### `icon_array`: odds and risk ("N in M")
```json
{"type": "icon_array", "count": 3, "of": 20, "icon": "person", "label": "get a headache",
 "panel_title": "With the drug", "compare": {"count": 1, "panel_title": "Without", "label": "get a headache"}}
```
Affected figures are filled and grouped first. `of` works best at 10, 20, 50, 100, or 1,000. Above 100 the array is drawn in blocks of 10×10 that fill one at a time, so "140 in 1,000" reads as one full block and a bit. Use icon `dot` above 200. `compare` draws a second array of the same size beside the first; give it a list for more groups (`"compare": [{...}, {...}]`, up to about 4 at full width). Every panel needs a `panel_title`. There is no `highlight`; the filled figures are the emphasis.

### `pictogram`: counts of real things
```json
{"type": "pictogram", "icon": "car", "unit": "cars", "per_icon": 1000,
 "rows": [{"label": "North", "value": 12400}, {"label": "South", "value": 8300, "highlight": true}]}
```
Icons repeat, grouped in fives, and the last one is clipped to show a fraction. `per_icon` defaults to a round number that keeps the longest row at 20 icons or fewer. A key ("🚗 = 1,000 cars") is drawn underneath. Rows can set their own `icon`.

### `scale`: sheer size, "N× bigger"
```json
{"type": "scale", "unit": "MWh", "items": [{"label": "A home", "value": 10, "icon": "home"},
 {"label": "A data centre", "value": 4000, "icon": "server"}], "note": "≈ 400 homes for a year"}
```
Circles sized by area, with values and labels underneath and "X: N× as much as Y" when the ratio is 2 or more. `ratio_text` replaces that sentence with a better one ("The old fridge uses 600× what phone charging does"). Below 2× it says "Y = N% of X" instead. To phrase a bigger gap as a share ("Refunds equal 31% of the budget"), set `ratio_text`. Add the familiar comparison in `note`.

### `bars`: ranking and comparing items
```json
{"type": "bars", "unit": "", "rows": [{"label": "Billing", "value": 420, "highlight": true, "icon": "money"}],
 "target": {"value": 300, "label": "limit"}, "sort": true}
```
Horizontal bars, sorted largest first (unless `sort: false`), with values at the bar ends and an optional dashed target line. The target's value is printed after its label, so write `"label": "city average"`, not "city average 34%". The target line sits behind the bars, and a value label that would land on it moves just past it.

### `trend`: change over time, explained at the point
```json
{"type": "trend", "x": ["Jan", "Feb", "Mar"], "unit": "%",
 "series": [{"name": "Signups", "values": [120, 135, 190], "highlight": true}],
 "annotations": [{"x": "Mar", "text": "Ad campaign starts", "series": 0, "place": "above"}],
 "forecast_from": 2, "target": {"value": 200, "label": "goal"}, "zero": true, "height": 300}
```
Lines are labelled at their ends, with no legend. A single series gets a soft area fill. Points after `forecast_from` (an index) are dashed. Annotations are 8 words or fewer, pinned to the point. `zero: false` zooms the y axis, which is honest for lines when labelled; never do it for areas. `"label_start": true` also labels each line's first value. An annotation's `place` is followed exactly when given; without it, the builder picks the side with room.

### `slope`: before → after for several items
```json
{"type": "slope", "left": "2025", "right": "2026", "unit": "%", "better": "up",
 "rows": [{"label": "App", "from": 61, "to": 78}, {"label": "Phone", "from": 70, "to": 64}]}
```
Lines that improve are green and lines that worsen are red. With a `highlight`, only the highlighted rows get color. The scale starts at zero (a slope has no axis, so a zoomed one silently exaggerates); `"zero": false` zooms in, for when every value sits far from zero and the labels carry it. A single row ("46% → 18% after the policy") is the clearest picture of one before-and-after change.

### `versus`: A vs B across measures
```json
{"type": "versus", "a": "Old", "b": "New",
 "rows": [{"label": "Conversion", "a": 2.1, "b": 3.4, "unit": "%"}, {"label": "Errors", "a": 12, "b": 3, "better": "down"}]}
```
Mirrored bars, with the winner colored and the loser grey. Each row has its own scale, and the block says so.

### `progress`: goals against targets
```json
{"type": "progress", "unit": "", "better": "up", "watch": 0.9,
 "rows": [{"label": "Hiring", "value": 18, "target": 20}, {"label": "Churn", "value": 2.1, "target": 3, "better": "down", "unit": "%"}]}
```
A bar against a target tick, plus a status icon and word (✓ On track / ⚠ Watch / ✕ Act now). Row `max` sets the track length.

### `flow`: steps, or a funnel
```json
{"type": "flow", "steps": [{"label": "Order", "icon": "cart", "detail": "Day 0"}, {"label": "Door", "icon": "home", "highlight": true}]}
{"type": "flow", "funnel": true, "steps": [{"label": "Visit", "value": 10000, "icon": "person"}, {"label": "Pay", "value": 900}]}
```
Steps mode draws numbered icon circles joined by arrows, wrapping past about 6 per row. `detail` takes 6 words or fewer. A step's `status` (`good`, `watch`, `act`) colors its circle and detail, which suits action lists ("Done", "In progress", "Not started"). `"arrows": false` drops the arrows when the steps aren't a sequence. Funnel mode draws centered bars sized by value, with "▼ N% drop off" between them; the worst drop is red.

### `timeline`: when things happened
```json
{"type": "timeline", "events": [{"date": "2025-01", "label": "Kickoff", "icon": "flag"},
 {"date": "2025-09-14", "label": "Launch", "highlight": true, "when": "Launch day"}],
 "spans": [{"from": "2025-01", "to": "2025-09", "label": "Build", "color": "c2"}]}
```
Spacing is proportional in time. Events alternate above and below the axis and move further out only when they would collide; `"place": "above"` or `"below"` on an event overrides that. Phases (`spans`) get their own lane under the axis. Dates can be `YYYY`, `YYYY-MM`, `YYYY-MM-DD`, or a number. `when` overrides the printed date.

### `stack`: shares across groups
```json
{"type": "stack", "parts": ["Phone", "Desktop", "Tablet"],
 "rows": [{"label": "2024", "values": [48, 44, 8]}, {"label": "2026", "values": [67, 28, 5]}]}
```
Each row is normalized to 100%, with percentages printed inside the segments that fit them, and a legend once on top.

### `heatgrid`: status of many items over time
```json
{"type": "heatgrid", "rows": ["Plant A", "Plant B"], "cols": ["W1", "W2"],
 "values": [["good", "watch"], ["act", null]]}
```
Cells take `good`, `watch`, `act` (colored, with ✓ ! ✕ shapes), a number (accent shade by size), or `null` (faint, meaning no data).

### `regions`: what covers what
```json
{"type": "regions", "gap_label": "No rule: Unassigned", "gap_detail": "about 210 last month", "unit": "",
 "areas": [{"label": "Email", "note": "6 rules", "split": ["Free plan", "Paying"],
   "items": [{"badge": 15, "label": "…charge…", "detail": "Billing", "side": "both", "color": "c1", "value": 60, "id": "15"},
             {"badge": 12, "label": "…invoice…", "detail": "Billing", "side": 1, "color": "c1", "value": 95},
             {"badge": 40, "label": "…Admin Fee…", "detail": "Fees", "inside": "15", "color": "act", "value": 18}],
   "rest": [{"side": 1, "badge": 90, "label": "Anything else, paying", "detail": "Tech support", "value": 310, "color": "c2"}]}]}
```
Each area is a box (an account, a channel, a team). `split` divides it into sides (up to 2), and each item sits on `side` 0, 1 or `"both"` (drawn straddling the line). An item with `inside` is drawn nested within the item whose `id` (or `badge`) it names. Use that when one rule's matches are a subset of another's and order keeps them apart. `rest` is a catch-all for a side (`"side": 0/1`) or the whole area (`"side": "all"`), drawn as that side's fill with its label at the bottom. A side with no `rest` is hatched and labelled `gap_label`: the gap the reader must see. An item with `value: 0` or `dead: true` is drawn dashed in amber; without a `value` it says `dead_label` (default "unused") instead of an invented 0. Labels should be short (pattern-style "…refund…"); the builder warns when one is too long for its box. On phones, each area becomes a list grouped by side.

### `track`: checked in order, first match wins
```json
{"type": "track", "item": {"label": "A new email", "text": "“Refund for double charge”", "detail": "Free plan"},
 "stops": [{"label": "10", "state": "hit"}, {"label": "12"}, {"label": "15", "state": "skip", "text": "would match too, never asked"}],
 "result": {"label": "Billing team · refunds", "color": "c1"}}
```
One concrete example walks along the stops in order. `state`: `miss` (✗ no match), `hit` (✓ match, the result box drops from it), `skip` (dashed, for a stop that would also have matched; say so in `text`, which goes above the dot), or none (not reached, faded). Other stops' text goes below. Keep it to a few words ("never asked"); the builder warns past three lines. Use it for precedence, fallbacks, approval chains, anything where order decides. On phones the track runs down the page.

### `flowbands`: where things go
```json
{"type": "flowbands", "links": [{"from": "Email", "to": "Billing", "value": 295}, {"from": "Chat", "to": "Sales", "value": 75}],
 "order": ["Billing", "Sales"], "colors": {"Billing": "c1", "Sales": "c4"}, "notes": {"Billing": "rules 10, 12, 15"}, "unit": ""}
```
Sources on the left, destinations on the right, band width = value. Bands take the destination's color (`"color_by": "from"` for the source's). `order` sets the destinations top to bottom; `notes` add a short muted line after a destination (dropped on phones). Keep it to one step (source → destination); more columns stop being readable.

### `decision_table`: if → then rules people work with
```json
{"type": "decision_table", "columns": ["Plan", "Subject"], "outcome": "Goes to", "measure": "Last month",
 "groups": [{"label": "Email", "note": "6 rules", "rows": [
   {"id": 10, "when": ["any", {"contains": "refund"}], "then": {"label": "Billing", "detail": "refunds", "color": "c1"}, "value": 140},
   {"id": 20, "when": ["any", {"starts": "Password reset"}], "then": {"label": "Account", "color": "c3"}, "value": 0, "flag": "routes nothing"},
   {"id": 90, "when": ["paying", {"any": true}], "then": {"label": "Tech support", "color": "c2"}, "value": 310}]}]}
```
One column per condition, one row per rule, grouped (`groups`, or plain `rows`). A condition is plain text or a match: `{"contains": x}` → `…x…`, `{"starts": x}` → `x…`, `{"ends": x}` → `…x`, `{"equals": x}` → `x`, `{"any": true}` → *anything*, `{"implied": x}` → grey italic x, for a condition that holds only because earlier rules took the rest (rows after "no receipt → Finance" all have a receipt). A key under the table explains the styles used. The outcome is a colored label plus detail; `value` adds a small bar, and `value: 0` or `flag` marks the row in amber. Full width; it scrolls sideways on small phones rather than squeezing.

### `callout`: one insight with no data behind it
```json
{"type": "callout", "icon": "warning", "tone": "act", "big": "2 of 3 plants", "text": "missed their safety audit in week 2."}
```
`big` is a short bold lead and `text` is 25 words or fewer. `tone` is accent, good, watch, or act. Use one or two per page; more means the page is drifting back into text.
