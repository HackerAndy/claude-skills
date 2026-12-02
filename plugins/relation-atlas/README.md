# relation-atlas

A skill that draws how records relate as a **Relation Atlas**: one self-contained HTML page with three linked views.

- **Orbit**: every record on a ring, grouped under coloured bands, with bundled lines to the hub each lives in. Click a band to go inside that group: the ring redraws with only its records, every one named; the breadcrumb or Esc goes back up. Click a hub on the inner ring to see only its records. Pinch or ⌘/Ctrl-scroll zooms.
- **River**: an alluvial flow from group through each facet (module → code → test, service → store). Gaps pool in dashed orange banks. Click a bank to follow it and list what flows through; click a group to go inside (Orbit follows). Switching tabs, the ring unrolls into the left bank.
- **Lens**: one record in the middle, with its parent, dependencies, facets and its rules → examples → tests chain. Click any card to dive.

A shape is a kind, a colour is a state, and missing links are drawn as dashed orange. Only the camera moves.

Install:

```
/plugin install relation-atlas --marketplace HackerAndy/claude-skills
```

Then ask Claude to "map how these relate as a relation atlas", or run `/relation-atlas`.

```
python3 skills/relation-atlas/scripts/build_atlas.py atlas.json out.html [--theme theme.css]
```

See `skills/relation-atlas/references/data-format.md` for the data, and `skills/relation-atlas/examples/demo.html` for a built example (a made-up bike shop).
