# The Relation Atlas design language

What makes it read without words. Keep every rule when adapting the template.

## Encoding

| Channel | Means | Never means |
|---|---|---|
| Glyph shape | kind of record (one glyph per kind, the same in every view) | state, group |
| Fill colour of a record | its state, on one ordered scale (cool grey → amber → blue → green) | group |
| Hue of a band, ribbon or edge | its group (muted categorical palette `--p1`..`--p12`) | state |
| Dashed orange outline + soft orange fill | something that should exist and doesn't | decoration |
| Dashed line with an arrow | "needs first" (accent) or "needed by" (muted) | ownership |
| Solid thin line | belongs to / lives in / proven by | order |
| Diamond vs dot on the ring | umbrella kind vs leaf kind | state |
| Folded page corner in the state colour | the record's state on a card | anything else |
| Red line under an index card's header | it is a rule | — |

## Composition

- **Orbit:** items on a circle (r 372), group bands just outside (r 398–418) with the name riding the band, hubs on an
  inner ring (r 200) with their names pointing inward, hub clusters as grey arcs. Edges are cubic curves whose control
  points sit at r 290 / 262 along each end's angle, which bundles them through the annulus. The centre disc (r 86)
  shows totals at rest, the hovered record or hub otherwise.
- **Opening a group:** that group takes 20–42 % of the ring, centred at 3 o'clock; the rest squeeze to share the
  remainder; record labels fan out radially on the right. The camera pans right with it.
- **River:** columns at even spacing, 14 px node bars, ribbons in the source group's hue at 50 % opacity, weights
  split evenly so each record is exactly one unit in every column (conserved flow). Missing banks sort to the bottom.
- **Lens:** a 360×190 page card in the middle; parent above with an arrow down; left column of record cards; right
  column of pill chips; a dotted divider; the chain in rows, each node joined to the nodes it comes from.

## Motion

- Only the camera moves, and only after a click: ring turn and pan (650 ms), river re-flow (600 ms), Lens dive in
  (320 ms zoom to the clicked card, swap, 420 ms zoom out from the new centre). Ease in-out cubic.
- Hover only fades unrelated things (to 5–30 % opacity) and lights related ones. Nothing bobs, pulses or drifts.
- `prefers-reduced-motion`: every transition is instant.

## Type and colour

- Display face for names and counts (semi-bold), body face for labels, mono for ids and file names.
- Uppercase, letter-spaced 10.5 px section heads with a glyph in front ("NEEDS FIRST", "LIVES IN").
- Text on ribbons gets a halo in the surface colour so it stays readable over any hue.
- Every colour is a token; light and dark are both designed. When a project has its own palette and fonts, map them
  onto the same tokens rather than restyling components.

## Interaction contract

- Hover = preview (tooltip + highlight). Click = commit (drawer, filter, focus, dive). Esc-free: every committed
  state shows as a removable chip above the picture.
- Every view is addressable by hash. Every record is reachable in two clicks from any view.
