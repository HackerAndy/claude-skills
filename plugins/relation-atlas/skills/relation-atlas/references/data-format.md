# atlas.json

One JSON object. Only `groups` and `items` are required; everything else makes the atlas richer.

```json
{
  "title": "Bike Shop Atlas",
  "subtitle": "One line under the title: what these records are.",
  "footer": "Where the data came from.",
  "start": "ST-08",
  "groupLabel": "Journey",
  "words": { "items": "stories", "item": "story", "parent": "Part of", "needs": "Needs first",
             "by": "Needed by", "kids": "Stories in this epic:", "none": "none yet", "standalone": "Stands on its own" },
  "lede": { "orbit": "...", "river": "...", "lens": "..." },

  "kinds": {
    "epic":  { "label": "epic",  "plural": "epics",   "glyph": "star", "umbrella": true },
    "story": { "label": "story", "plural": "stories", "glyph": "page", "round": true }
  },
  "states": [ { "id": "idea", "label": "idea" }, { "id": "proven", "label": "proven", "color": "var(--s5)" } ],
  "groups": [ { "id": "Browse" }, { "id": "Buy", "label": "Buy", "color": "#7A5FBF" } ],

  "facets": [
    { "key": "service", "label": "Runs in service", "noun": "service", "plural": "services", "glyph": "cube",
      "missing": "no service yet", "groups": { "Cart": "core", "Storefront": "web" }, "info": { "Cart": "src/cart/**" } },
    { "key": "store", "label": "Keeps data in", "noun": "data store", "plural": "stores", "glyph": "drum",
      "missing": "stores nothing yet", "short": "basename" }
  ],
  "chain": { "levels": [
    { "label": "rule",     "plural": "rules",     "glyph": "card",    "shape": "card" },
    { "label": "scenario", "plural": "scenarios", "glyph": "ticket",  "shape": "ticket", "missing": "no scenarios yet" },
    { "label": "check",    "plural": "checks",    "glyph": "rosette", "shape": "badge" }
  ] },

  "items": [
    { "id": "ST-08", "label": "Pay with a card", "kind": "story", "group": "Buy", "state": "proven",
      "summary": "One or two sentences shown on the Lens card and drawer.",
      "parent": "EP-2", "needs": ["ST-07"],
      "facets": { "service": ["Payments", "Orders"], "store": ["orders db"] },
      "progress": { "done": 6, "total": 7, "label": "scenarios automated" },
      "chain": [
        [ { "id": "R1", "text": "Nothing is charged until the rider confirms", "tag": "Payments" } ],
        [ { "id": "S1", "from": ["R1"] }, { "id": "S2", "from": ["R1"], "missing": true } ],
        [ { "id": "pay_spec", "label": "pay_spec.ts", "from": ["S1"], "note": "1 scenario" } ]
      ] }
  ]
}
```

## Fields

**Top level**
- `groups`: ordered; the ring bands, River's first column and the Lens strip. 6–12 reads best. A string or `{id, label?, color?}`. A group with `"parent"` sits inside that group: Orbit's top bands are the top groups, and clicking one goes inside to its sub-groups (a thin stripe under each band shows them).
- `kinds`: kind id → `{label, plural, glyph, round?, umbrella?}`. `round` draws the item as a dot on the ring (otherwise a diamond). `umbrella` marks a kind that groups others (epic, stakeholder need): it is left out of the River and an empty facet on it is not shown as missing.
- `states`: ordered scale. Without `color` they take `--s1`..`--s5` spread over the scale. Default: idea, sketch, buildable, settled, proven.
- `facets`: ordered as the work flows (River columns left to right). `"river": false` keeps a facet out of the River (shown in the Lens and drawer only), for links that are not part of the flow, such as screens or journeys. The first facet is Orbit's inner ring of hubs (inside a group, only the hubs its records use); its `groups` map clusters hubs under labelled arcs, and `info` adds a line to a hub's tooltip.
- `chain.levels`: up to 3 levels drawn below the Lens card. `shape`: `card` (text, ruled index card), `ticket` (compact id), `badge` (glyph with a label).
- `start`: the record the Lens opens on.

**Item**
- `id`, `label`, `group`: required. `kind` must be in `kinds` when `kinds` is given; `state` must be in `states`.
- `parent`: one item id (drawn above in the Lens; children listed below when the item has no chain).
- `needs`: item ids that must come first (arrows on hover in Orbit, left column in the Lens).
- `facets`: facet key → list of values (strings). An empty or absent list is drawn as missing.
- `progress`: `{done, total, label}`: the green/orange bar on cards and in the drawer.
- `chain`: a list per level. Nodes: `id`, `text?`, `label?`, `tag?`, `note?`, `from: [ids on the level above]`, `missing?: true`.

## Glyph library

flag, person, people, page, card, ticket, rosette, window, cube, monitor, drum, gear, bolt, clock, folder, lock, chat,
cloud, pin, star, box. Suggested meanings: page = a written record, person = someone's need, card = a rule,
ticket = an example/case, rosette = a test or proof, cube = a module/service, window = a code file, monitor = a screen,
drum = a data store, bolt = an event, clock = a schedule, people = a team, lock = a permission, chat = a conversation.
To add one, add a 24×24 `<symbol id="g-NAME">` to `assets/atlas.html`, filled with `currentColor` (details in
`var(--surface)`).

## Fixing from the page

Built pages are read-only. A server that can change the source may serve the page with fixing turned on, by
replacing `/*__EDIT__*/null` in the built HTML with `{"api": "/api", "token": "<secret>", "where": "what is being changed"}`.
The page then shows **Move to another group** (Lens button, or drag a dot onto another band in Orbit) and **+ Add / ×**
on "needs first", and talks to two endpoints, each a JSON POST with the header `X-Atlas-Token: <token>`:

- `POST {api}/preview` with a change → `{"lines": [{"file", "key", "old", "new"}], "problems": ["..."]}`. Nothing is
  written. The page shows the lines as before/after and enables "Write it" only with lines and no problems.
- `POST {api}/apply` with the same change → `{"message", "undo": <a change that puts it back, or null>}`. The server
  writes, rebuilds the page and answers; the page reloads, says what changed and offers Undo.

A change is `{"id", "group"}` (move into a group), `{"id", "needs": [ids]}` (what it needs first, the whole list) or
`{"id", "under": id}` (what it comes from; used for Undo). Umbrella kinds have no Move. The server decides what each
change means in its own files and must refuse what it cannot do in `problems`; keep the page free of file logic.

## Layers and Data (optional views)

- **Layers** appears when groups carry `"parent"`: the groups drawn as nested rings, top layers outermost (a single
  root that holds the rest is the product, shown in the middle). With fixing on, dragging a layer onto another sends
  `{"layer", "inside"}`; dropping it in the middle makes it a top layer.
- **Data** appears with a `"data"` object: `steps` (ordered `{id, label, module}`; `module: null` is a step nothing
  builds yet), `users` (`{id, label, steps: [step ids]}`, drawn above and joined to the steps they use), `tiers`
  (ordered `{id, label, note}`, coloured `--t1`..`--t3`), `stores` (`{id, label, tier, table, note}`; no tier goes in
  the `untiered` drum) and `links` (`module → {writes: [store ids], reads: [store ids]}`). With fixing on, dragging a
  step onto a store asks "writes or reads" and sends `{"module", "writes": [..]}` or `{"module", "reads": [..]}` (the
  whole list); clicking an arrow removes it.

## Architecture (optional, replaces Layers and Data in the tabs)

Drawn as an exploded building: one isometric floor per box (datastore at the bottom, frontend on top), each module a
block on its floor (height = its requirements, a dashed ghost when planned), the agent orchestrator's modules on a
raised plate. One click rule everywhere: a floor or the orchestrator goes inside; anything else opens its details on
the right, where every item is clickable; the breadcrumb or Esc goes back up. Modules carry `count`, `description`,
`paths`, `talks` (outside systems), `reqs` (`[{id, label}]`), `planned` and `agents` (true for the orchestrator's own).

`"architecture"` draws three levels, a click apart, with a breadcrumb back up:
1. **The platform:** `platform {label, note, values: [{id, label, note}]}` (values that hold everywhere) around
   `boxes` (`{id, label, kind: frontend|backend|datastore, tech, count, values, modules: [{name, planned}]}`, drawn in
   order with arrows), and `outside` (`{id, label, note}`, what it talks to).
2. **Inside one box:** `inner {box, label, note, rules, parts: [{key, label, glyph}], agents: [{id, label, domain,
   pack: {<part key>: [items]}, file}], planned: [{label, glyph, note}]}`: the rules every agent follows, one card per
   agent showing how many of each part its pack holds (none is a dashed gap), an empty "new agent" slot, and what is
   suggested but not decided.
3. **One agent's work:** the Data picture (`"data"`), with that agent's lines lit. Agent ids match `data.users` ids.

A value or rule with a record id opens that record in the Lens. Addresses: `#arch`, `#arch-agents`, `#arch-agent-<n>`,
`#arch-box-<n>`.
