# Many screens: enterprise information design

Read this when the information spans more than one screen: dashboards with drill-down, reporting apps, operations consoles, portfolio or program views (SKILL.md step 4, explore mode).

## 1. Write the screen map before any screen

Write it as a short tree. Each level answers more specific questions than the one above it.

```
Overview: "Are we on track this quarter?"
├── By plant: "Which plant is behind, and by how much?"
│   └── Plant detail: "What's driving it: volume, scrap, or downtime?"
│       └── Line / shift record: "What happened on this line on this day?"
└── By product family: "Which products miss margin?"
    └── Product detail ...
```

For each screen, note:

- **The main question** it answers first.
- **Who** uses it: executive, manager, analyst, or operator. Density depends on the role.
- **Where you can go from here:** drill down, go across to a sibling, go back up.

Show the map to the user before building many screens. Moving a box on the map is cheap; rebuilding three screens isn't.

## 2. Overview first, then filter and zoom, then details on demand

1. **Overview:** the few numbers that answer "is everything OK?", each with a comparison, and with problems visibly flagged.
2. **Filter and zoom:** narrow by time, area, or category. Filters apply consistently and stay visible.
3. **Details on demand:** a click on any summary leads to the rows that make it up. The last level is usually a table or a record view.

Every number on a summary screen should be clickable through to its parts. A number that can't be explained gets questioned and then ignored.

**Overview screens are pictures too.** A row of number tiles is the most common dashboard failure: it looks tidy but makes the reader do all the comparing. Give each key number its comparison as a picture: a bar against target or last period, a status icon, and a trend line (the `hero` and `progress` blocks show the pattern). Show many items' status as a grid of shaped status cells (`heatgrid`), not as a list of words. Tables come at the detail level, not the overview.

## 3. One encoding registry for the whole product

Keep a single list (in code, a theme file; in a design, a legend page) and never break it:

- **Colors by role:** neutral, emphasis, status (good / warning / bad / unknown), and a fixed categorical color per recurring category. For example, Plant A is always the same blue on every screen.
- **Status vocabulary:** the same words and icons everywhere. Don't use "At risk" on one screen and "Warning" on another.
- **Metric names and definitions:** one name per metric, defined once, with the same formula everywhere.
- **Number formats:** the same rounding, units, and date format everywhere.

If a new screen needs a new color or term, add it to the registry first.

## 4. Global context, always visible, always in the same place

- **The time range** in effect.
- **Active filters,** with a one-click clear.
- **Data freshness:** "Updated 10:42", plus a visible warning when the data is stale.
- **Where you are:** the page title and breadcrumb (see ui-design-principles, Wayfinding).

When a user drills down, carry the context with them. Drilling into "Plant B" from the Q3 view opens Plant B **for Q3**, not for "all time".

## 5. Density by role

| Role | Typical needs | Density |
|---|---|---|
| Executive | Status, trend, exceptions | Low: 3–6 key numbers, big type, exceptions highlighted |
| Manager | Compare their areas, spot outliers, act | Medium: a summary row plus a breakdown chart or table |
| Analyst | Slice, compare, export | High: filters, tables, small multiples, export |
| Operator | Monitor live, react fast | High but fixed: stable positions, alarms that stand out, no layout shifts |

Don't force executive-style white space on operator screens, or analyst density on executives. If one screen serves several roles, rank for the most frequent user and put the rest one step away.

## 6. Tables done right

In enterprise UI the table is usually the most-used visual. Treat it as one:

- Right-align numbers, use tabular numerals, and use the same decimals within a column.
- Put units in the header, not in every cell.
- Keep the header row and the first column fixed when scrolling.
- Allow sorting, and show which column it's sorted by.
- Add inline bars, sparklines, or status icons with labels where they speed up scanning.
- Use subtle row separators. Zebra stripes only help on very wide tables.
- Don't make people scroll sideways for the columns that matter most; let them choose columns.
- Large result sets: show the total count, and paginate or use a virtual scroll. Never silently truncate.

## 7. States for every data view

| State | What it should show |
|---|---|
| Loading | A skeleton of the layout, not a blank screen or a spinner in a void |
| Empty | Why it's empty and what to do ("No orders this week. Change the date range?") |
| Partial | Which part is missing ("2 of 5 plants reporting") |
| Stale | The age, plus a visible warning past a threshold |
| Error | What failed, in plain words, plus a retry. Keep the last good data visible but clearly marked |
| No permission | That data exists but this user can't see it, and who to ask |

None of these states should look like real data. A zero that means "no data" must not look like a real zero.

## 8. Alerts and exceptions

- Flag exceptions on the overview, so users don't have to hunt for them.
- Rank them by impact, not by time.
- Each alert links straight to the screen that explains it.
- If everything is flagged, nothing is. Tune the thresholds with the user.

## 9. Export, print, and share

Enterprise information gets passed on, so plan for it:

- Every chart can export its data (CSV) and an image.
- Printed or exported views keep the title, filters, time range, source, and freshness.
- Share links preserve the current filters and drill-down position.
