---
name: info-design
description: Turn information into visuals people understand at a glance: a one-page infographic from notes, a report, or a dataset; a KPI dashboard; or complex enterprise data spread across one to many drill-down screens. Decides what matters most, picks the honest visual for each piece of data, structures the page or screen hierarchy, and checks the result. Use whenever the user asks for an infographic, a one-pager, a visual summary, "make this easy to understand", "visualize this", a dashboard or reporting screen, a data-heavy app screen, an executive or status view, or asks to redesign a cluttered data UI, even if they don't say "infographic". Builds on ui-design-principles (screens, navigation) and dataviz (chart colors and marks). For relationship maps between records use relation-atlas; for process diagrams use bpmn-mapper or archify.
---

# Info design

The job is to turn information into something a person understands faster than they could by reading it. That's true for a single infographic and for a 20-screen enterprise app. The craft is the same: **decide what matters, show it in the most honest visual, and put the rest one step away.** Every rule below comes from that.

This skill owns the **information → visual structure** decisions. Two other skills own the details, so load them too and don't duplicate them:

- **`ui-design-principles`**: screens, navigation and wayfinding, clarity, consistency, system status. Its conflict-resolution order applies here too.
- **`dataviz`**: chart colors, palettes, marks, axes, tooltips, legends, and its color validator.

If either isn't available, use the short versions in this file.

## 0. Pick the mode first

Most bad data UI comes from using the wrong mode. Decide which one you're in before designing anything:

| | **Explain** (infographic, one-pager, briefing) | **Explore / monitor** (dashboard, app screens, enterprise views) |
|---|---|---|
| Who drives | The author: one story, read once | The reader: comes back repeatedly with their own questions |
| Headline | A sentence stating the takeaway ("Returns fell 18% after the policy change") | A neutral label for what's shown ("Returns, last 90 days") |
| Order | A fixed reading path, top to bottom | Overview first, then filter, zoom, and details on demand |
| Density | Low: few numbers, each one earns its place | Fits the user: executives get few, analysts and operators often need dense tables |
| Interaction | None, or very little | Filters, time range, drill-down, sorting, export |
| Done when | The reader can repeat the takeaway after 5 seconds | The user can answer their recurring questions without help |

Some work is both. An executive summary screen at the top of an app is "explain"; the screens under it are "explore". Pick the mode per screen, not per project.

## 1. Find the message

Before any layout:

1. **Who is it for, and what will they do with it?** Decide, approve, fix, monitor, learn. The action shapes everything.
2. **What questions do they bring?** Explain mode: the one takeaway, plus at most a few supporting points. Explore mode: list the 3–7 questions users ask again and again ("Are we on track this month?", "Which plant is behind?", "Why did X spike?"). Each screen answers some of them.
3. **Inventory the information.** For each piece, note what kind it is: a single number, a comparison, a change over time, a part of a whole, a distribution, a relationship, a place, a process, a hierarchy, or plain text. The kind decides the visual (step 3).
4. **Cut what doesn't serve the questions.** Keep it in an appendix, a detail view, or a download. Don't delete it unless it's truly useless ("focused, not bare").

If the source material doesn't support a clear takeaway, say so. Don't invent a story the data doesn't tell.

## 2. Rank everything into three levels

- **Must see:** the answer to the main question. Hero numbers, the main status, the key chart. Visible at once, without scrolling, hovering, or clicking.
- **Should see:** what makes the answer trustworthy and useful: trends, breakdowns, comparisons, the main controls. Next to or right under the must-see items.
- **Can see:** method, footnotes, raw rows, definitions, logs. One step away: a tooltip, an expandable section, a detail screen, a footnote.

**Every number needs a "compared to what?"** Target, last period, average, peers, or threshold. "1,240 orders" means nothing alone; "1,240 orders, 8% under target" is information. Put the comparison right next to the number, never on another screen.

## 3. Pick the honest visual

Match the visual to the **kind** of information from step 1, not to what looks impressive. See `references/visual-choice.md` for the full table and honesty rules. The short version:

- Single number → big number + comparison + small trend line
- Comparison → bar chart (sorted, starting at zero)
- Change over time → line chart
- Part of a whole → stacked bar, or a pie/donut only for 2–3 parts
- Distribution → histogram, box plot, or dot plot
- Relationship between two measures → scatter plot
- Process or sequence → numbered steps or a flow
- Hierarchy → tree, indented list, or treemap
- Exact values that people look up → a table. Tables are a visual too, often the best one.

**Honesty is never negotiable:** bars start at zero, areas scale by area, no 3D, no dual axes that imply a link that isn't there, no truncated axes without saying so, and the same scale wherever readers will compare side by side.

## 4. Structure the page or the screens

**One page (explain mode):**

1. Takeaway headline → hero number(s) → supporting visuals → details and source.
2. Use a single reading path: top to bottom, or numbered sections. The eye should never have to guess where to go next.
3. Group related items in one container, and style repeated items identically so the pattern reads at a glance.

**Many screens (explore mode).** See `references/multi-screen.md`. In short:

1. **Draw the screen map first.** Overview → area → item → record, each level answering more specific questions. Write it as a short tree before building any screen.
2. **Each screen has one main question** it answers first. Other content is allowed, but it ranks below that.
3. **Keep encodings consistent across every screen.** The same color, icon, and name always mean the same thing. Keep one registry and stick to it.
4. **Global context stays visible:** the time range, filters, and the data's freshness, on every screen, in the same place.
5. **Every summary number can be clicked through** to what makes it up. A number you can't drill into gets questioned and then ignored.
6. Wayfinding, breadcrumbs, back paths, and system status follow `ui-design-principles`.

## 5. Visual system

Hierarchy comes from **size, weight, position, and contrast**, in that order. If everything is bold, nothing is.

- **Type:** one clean typeface, two at most. Three or four clear size steps (hero, section, body, small), each visibly different. Use tabular numerals for any numbers that line up in columns or update live.
- **Color by job, not by count:**
  - neutrals for structure and most text
  - one emphasis color for what matters most on that screen
  - status colors (good / warning / bad) used only for status
  - a categorical palette only when you're telling categories apart

  Get the actual palettes from `dataviz`.
- **Status needs a middle step.** Use three levels: good, watch, and act. Two levels (met / missed) turn small misses into alarms. Put the status color on the number's icon and label, not on whole cell or card backgrounds. If many cells would be flagged, flag the row or the item once, and let the worst problem lead. A screen that's mostly red teaches people to ignore red. Before adding a color, ask what job it does. If you can't name one, it's decoration.
- **Never use color alone** to carry meaning. Pair it with a label, icon, position, or pattern. Text contrast meets WCAG AA at minimum (4.5:1 for body text).
- **Icons:** one set, one style. Use an icon only if it makes meaning faster to grasp. If an icon needs a label to be understood, keep the label.
- **Spacing:** use a consistent spacing scale, more space between groups than within them. How much space depends on the mode: roomy for explain, tighter for dense operator screens, but always enough that groups read as groups.
- **Words:** short labels, plain language, units on every number, and no unexplained abbreviations. A sentence is fine when it's the takeaway.
- **Light and dark:** if the medium supports both, check both.

## 6. Trust and states

Enterprise users stop trusting a screen the first time it quietly shows wrong or old data. Design these in from the start, not at the end:

- **Source and freshness:** where the data comes from and when it was last updated, visible (small, but there).
- **Units and time range** on every chart and number.
- **States:** loading, empty ("No orders yet this week" plus what to do), partial, stale, and error. None of them should look like real data.
- **Uncertainty:** estimates, forecasts, and incomplete periods look different from actuals (dashed lines, ranges, "est.").
- **Definitions:** any metric that someone could compute two ways gets a one-line definition one step away.

## 7. Check before showing it

Run these tests on every page or screen:

- [ ] **5-second test:** could someone state the main point, or find the answer to the main question, in 5 seconds?
- [ ] **Squint test:** blur your eyes. Does the most important thing still stand out first?
- [ ] **Compared to what?** Does every key number have a comparison next to it?
- [ ] **Honesty:** zero baselines on bars, no 3D, consistent scales, nothing distorted.
- [ ] **Grayscale test:** with color removed, can you still tell every status and category apart?
- [ ] **Contrast and alt text:** text passes WCAG AA, and every chart has a text alternative (a summary sentence or a data table).
- [ ] **Every summary drills down**, and every screen shows its time range, filters, and freshness (explore mode).
- [ ] **States:** loading, empty, stale, and error each look deliberate.
- [ ] **Nothing decorative left** that doesn't carry meaning, and **nothing needed removed**.

If you can view the result (a browser or screenshot), look at it before calling it done. Most hierarchy problems only show up when rendered.

## Output

- **Standalone request** ("turn these notes into an infographic", "make a one-pager of this"): build one self-contained HTML page and publish it as a private artifact. Follow the Artifact tool's quickstart and the `artifact-design` skill. Unless asked otherwise, keep it printable and make it work in light and dark.
- **Inside an app's codebase:** apply these rules to that app's components and framework. Use its design system before inventing styles. If there's no design system, set up the type scale, spacing scale, and color roles once and reuse them.
- **Multi-screen work:** show the screen map (step 4) and get a nod on it before building many screens. It's the cheapest moment to fix the structure.

When you explain the design to the user, tie each choice to a reason ("a line chart because this is a change over time"), not to an adjective like "clean" or "modern".
