# Choosing the honest visual

Read this when picking a visual for a piece of information (SKILL.md step 3).

## By kind of information

| Kind | Best default | Also good | Avoid |
|---|---|---|---|
| **A single key number** | Big number + comparison ("▲ 8% vs last month") + a small trend line | Bullet chart (number vs target) | A gauge/speedometer: uses lots of space to show one number |
| **Compare items** | Horizontal bar chart, sorted largest first | Dot plot; a table when exact values matter | Pie charts for comparing more than 3 items, unsorted bars |
| **Change over time** | Line chart | Column chart for a few periods; small multiples for many series | More than ~5 lines on one chart (use small multiples or highlight one) |
| **Part of a whole** | 100% stacked bar | Pie/donut for 2–3 parts; a treemap for many parts in a hierarchy | Pies with many slices; stacked areas that hide the middle layers |
| **Distribution / spread** | Histogram | Box plot, dot/strip plot | Showing only the average when the spread matters |
| **Relationship between two measures** | Scatter plot | Connected scatter for change over time | Dual-axis line chart (implies a link the reader can't check) |
| **Ranking** | Sorted bar chart or numbered list | Slope chart for rank changes between two points | Word clouds |
| **Target vs actual** | Bullet chart or bar with a target marker | Progress bar for a single goal | Traffic lights alone, with no number |
| **Status of many items** | Table with status icon + label | Grid of small cards; heatmap for item × time | A wall of colored dots with no labels |
| **Process / sequence** | Numbered steps or a simple flow left to right | Timeline; swimlanes if several roles (bpmn-mapper) | Decorative arrows in random directions |
| **Hierarchy** | Indented list or tree | Treemap (sizes), sunburst only for shallow trees | Deep sunbursts |
| **Places** | Map, only when location is the point | Table sorted by region when location is just a label | A map just because the data has a country column |
| **Relationships between records** | Use relation-atlas | Network diagram for small sets | Hairball graphs with hundreds of nodes |
| **Exact values to look up** | Table (aligned, tabular numerals, sortable) | Table with inline bars or sparklines | Forcing a chart where people need to read exact numbers |
| **Text, quotes, findings** | Short callout with a bolded lead-in | Numbered key findings | Paragraphs of prose in an infographic |

When two options fit, pick the one the audience already reads easily. A bar chart beats a clever chart that needs a legend lesson.

## Honesty rules

These don't bend for looks:

1. **Bars and areas start at zero.** Line charts may zoom in on a range, but label the axis clearly.
2. **Size encodes value by area, not by width or height.** A circle twice as wide looks four times as big.
3. **No 3D, no perspective, no shadows on data marks.** They distort size.
4. **Same scale for side-by-side comparisons.** Small multiples share their axes unless clearly labeled otherwise.
5. **Show the full time range that matters.** Don't crop a time series to hide an inconvenient period.
6. **Label incomplete periods.** "This month so far" must not look like a complete drop.
7. **Percent change needs the base.** "+200%" from 1 to 3 is not news; show both numbers.
8. **Averages hide spread.** If the spread matters to the decision, show it.
9. **Cite the source** and the date of the data.

## Small details that make charts readable

- Label lines and bars directly, instead of using a legend when you can.
- Round numbers to what the decision needs (2.4M, not 2,412,337.29).
- Put units in axis titles or next to the number, never only in a footnote.
- Sort categories by value unless they have a natural order (months, stages, sizes).
- Put the one series you're talking about in the emphasis color, and the rest in neutral grey.
- For colors, marks, and the palette validator, defer to the `dataviz` skill.
