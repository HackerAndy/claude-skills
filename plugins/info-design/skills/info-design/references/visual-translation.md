# Translating claims into pictures

Read this when picking the picture for a claim (SKILL.md step 3), or when no block fits.

## Find the relationship, then the picture

| Relationship in the claim | Best picture | Good alternatives | Avoid |
|---|---|---|---|
| **Share of a whole** ("62% of", "most", "a third") | Waffle 10×10 | 100% stacked bar; pie/donut for 2–3 parts | Pies with many slices; a bare "62%" tile |
| **Shares across groups or years** | 100% stacked bars, labelled inside | Small multiples of waffles | Side-by-side pies |
| **Risk, odds, frequency** ("1 in 7", "3% chance") | Icon array of people, affected ones grouped and filled | Two arrays side by side for before/after or with/without | Percent alone; relative risk without the base ("50% less likely" from 2 to 1 in 1,000) |
| **Count of real things** | Pictogram rows: repeated icons, one icon = a round unit, grouped in fives | Bars with an icon at the label | One huge icon scaled up (readers misjudge area); more than ~40 icons per row |
| **Magnitude, "N× bigger", huge vs tiny** | Area-scaled shapes, side by side, with "X is N× Y" | Concrete re-expression ("≈ 400 homes"); a log scale only for analysts | Scaling by width or height (exaggerates); a bar where one value is invisible |
| **Ranking / comparing items** | Horizontal bars, sorted, values at bar ends, one highlighted | Dot plot; a table when exact lookup matters | Unsorted bars; vertical bars with rotated labels |
| **Change over time** | Line, with annotations at the moments that explain it | Column chart for a few periods; small multiples for many series | More than ~5 coloured lines (grey the rest, highlight one) |
| **Before → after for several items** | Slope chart, rising and falling lines coloured by good or bad | Dumbbell (dot-to-dot) bars | Two separate charts the eye must compare |
| **A vs B on many measures** | Mirrored (butterfly) bars, winner coloured | Paired bars | A radar chart |
| **Progress to a goal** | Bullet: bar plus target tick plus three-level status icon | Progress bar for a single goal | Gauges and speedometers (slow to read, lots of space for one number) |
| **Process, sequence, how it works** | Numbered icon steps with arrows | Swimlanes for several roles (bpmn-mapper) | Paragraphs that describe steps |
| **Drop-off / conversion** | Funnel with the biggest drop called out | Bars with "−68%" between them | A list of percentages |
| **History, schedule, roadmap** | Proportional timeline with phases as bands | Gantt bars for overlapping work | Evenly spaced dots that hide real gaps in time |
| **Status of many items** | Heat grid with shape icons (✓ ! ✕) | Table with status icon plus word | A wall of coloured dots with no shapes or labels |
| **One headline number** | Big number + bar against its comparison + trend line | Bullet chart | A number in a box with nothing to compare it to |
| **Distribution / spread** | Histogram or dot strip | Box plot for analysts | The average alone when the spread matters |
| **Relationship between two measures** | Scatter plot with the key points labelled | Connected scatter over time | Dual-axis lines (imply a link the reader can't check) |
| **Place** | Map, only when location is the point | Bars sorted by region | A map just because there's a country column |
| **Links between records** | relation-atlas skill | Small network for a few nodes | Hairballs |
| **A qualitative finding** | Callout: icon + ≤ 25 words | Numbered key findings | Paragraphs |

When two pictures fit, pick the one this audience reads without help. A plain bar beats a clever chart that needs a legend lesson.

## Make it concrete

Abstract or extreme numbers don't land. Re-express them in things the reader already knows:

- **Energy and resources:** homes powered for a year, car trips, phone charges.
- **Size:** football fields, school buses, sheets of paper.
- **Money:** a day's wages, a cup of coffee, the cost of a car.
- **Time:** "every 4 seconds", "a working week".
- **People:** "1 in 7", "a full stadium", "everyone in a town of 20,000".

Put the familiar thing next to the number as a note, or as the second item in a `scale` block. Say "≈" and keep it roughly true. A memorable comparison that is wrong is worse than none.

## Honesty rules

These don't bend for looks:

1. **Bars and areas start at zero.** A line may zoom into a range, but its axis must be labelled.
2. **Area encodes value by area.** A circle twice as wide looks four times as big. Print the values too.
3. **No 3D, no perspective, no shadows on data marks.**
4. **Same scale for side-by-side comparisons.** `versus` is the exception: each row has its own scale, and the block says so.
5. **Show the full time range that matters.** Don't crop away an inconvenient period.
6. **Forecasts and incomplete periods look different:** dashed, labelled "forecast" or "so far".
7. **Percent change needs its base.** "+200%" from 1 to 3 is not news, so show both numbers.
8. **Averages hide spread.** Show the spread when the decision depends on it.
9. **The title must not claim more than the picture shows.** Readers remember the title over the data (Kong et al.).
10. **Cite the source and the date of the data.**

## Small details that make pictures readable

- Round to what the decision needs: 2.4M, not 2,412,337.29. Use one scale per picture (12.4K next to 8.3K, never 12K next to 8,300).
- Every number carries its unit.
- Sort categories by value, unless they have a natural order (months, stages, sizes).
- Status uses three levels (good, watch, act) and an icon shape as well as a color, so a small miss doesn't look like an alarm and the grayscale test passes.
- Colours: neutral for structure, one accent for what matters, status colours only for status, and a categorical palette only for telling categories apart. Palettes and the colour validator: `dataviz` skill.
