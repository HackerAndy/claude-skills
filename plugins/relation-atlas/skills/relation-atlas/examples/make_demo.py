#!/usr/bin/env python3
"""Write demo.json: a made-up online bike shop, to show the atlas on something that is not a spec kit.
Epics and stories (items) in five journeys (groups), the services and data stores they use (facets), and each
story's acceptance rules -> scenarios -> automated checks (chain). Deterministic, so the demo never changes."""
import json, pathlib, random

rnd = random.Random(7)
journeys = ["Browse", "Buy", "Deliver", "Support", "Account"]
services = {"Storefront": "web", "Catalog": "core", "Search": "core", "Cart": "core", "Payments": "core",
            "Orders": "core", "Shipping": "core", "Helpdesk": "edge", "Identity": "edge", "Notify": "edge"}
stores = ["products db", "orders db", "users db", "search index", "event bus"]
stories = {
    "Browse": ["Filter bikes by frame size", "Compare two bikes side by side", "See stock at my nearest shop",
               "Read rider reviews", "Search by part number", "Save a bike to a wishlist"],
    "Buy": ["Add accessories to a bike", "Pay with a card", "Pay in instalments", "Apply a gift card",
            "See the full price before paying", "Get a receipt by email", "Reserve a test ride"],
    "Deliver": ["Choose a delivery slot", "Track my parcel", "Collect from a shop", "Book assembly at home",
                "Change the address after ordering"],
    "Support": ["Start a return", "Chat with a mechanic", "Report a damaged delivery", "Find a manual",
                "Book a service"],
    "Account": ["Sign in with a passkey", "Keep my bike's service history", "Choose what emails I get",
                "Delete my account"],
}
uses = {"Browse": ["Storefront", "Catalog", "Search"], "Buy": ["Storefront", "Cart", "Payments", "Orders"],
        "Deliver": ["Orders", "Shipping", "Notify"], "Support": ["Helpdesk", "Orders", "Notify"],
        "Account": ["Identity", "Notify", "Storefront"]}
store_of = {"Catalog": "products db", "Search": "search index", "Cart": "orders db", "Payments": "orders db",
            "Orders": "orders db", "Shipping": "event bus", "Helpdesk": "event bus", "Identity": "users db",
            "Notify": "event bus", "Storefront": None}
states = ["idea", "sketch", "buildable", "settled", "proven"]
items, n = [], 1
for j in journeys:
    epic = f"EP-{journeys.index(j) + 1}"
    items.append({"id": epic, "label": f"Riders can {j.lower()} without help", "kind": "epic", "group": j, "state": "settled",
                  "summary": f"Everything a rider needs to {j.lower()}, from the first click to done."})
    for s in stories[j]:
        sid = f"ST-{n:02d}"; n += 1
        svc = rnd.sample(uses[j], k=rnd.choice([1, 1, 2, 2, 3]))
        st = rnd.choices(states, weights=[1, 2, 3, 4, 6])[0]
        k = 0 if st in ("idea",) else rnd.randint(2, 5)
        rules = [{"id": f"R{i + 1}", "text": t, "tag": rnd.choice(svc)} for i, t in enumerate(rnd.sample([
            "The rider sees the result within two seconds", "Nothing is charged until the rider confirms",
            "A failure says what went wrong and what to try next", "Works the same on a phone and a laptop",
            "Every change is written to the audit log", "Prices include tax and delivery",
            "Only the signed-in rider can see their own orders", "Stock shown is never more than a minute old"], k))]
        exs, checks = [], []
        for i in range(k + rnd.randint(0, 3) if k else 0):
            eid = f"S{i + 1}"; ok = st == "proven" or rnd.random() < .6
            frm = [rnd.choice(rules)["id"]]
            if ok:
                c = f"{s.split()[0].lower()}_{rnd.choice(['spec', 'e2e', 'contract'])}"
                checks.append(c) if c not in checks else None
                exs.append({"id": eid, "from": frm, "_c": c})
            else:
                exs.append({"id": eid, "from": frm, "missing": True})
        tests = [{"id": c, "label": c + ".ts", "from": [e["id"] for e in exs if e.get("_c") == c],
                  "note": (lambda k: f"{k} scenario" + ("s" if k != 1 else ""))(sum(e.get("_c") == c for e in exs))} for c in checks]
        for e in exs: e.pop("_c", None)
        done = sum(not e.get("missing") for e in exs)
        it = {"id": sid, "label": s, "kind": "story", "group": j, "state": st, "parent": epic,
              "summary": f"As a rider, I want to {s[0].lower() + s[1:]}, so I can get on with riding.",
              "facets": {"service": svc if st != "idea" else [],
                         "store": sorted({store_of[x] for x in svc if store_of[x]}) if st in ("settled", "proven") else []},
              "chain": [rules, exs, tests] if rules else []}
        if exs: it["progress"] = {"done": done, "total": len(exs), "label": "scenarios automated"}
        items.append(it)
ids = [i["id"] for i in items if i["kind"] == "story"]
for i, it in enumerate(items):
    if it["kind"] == "story" and i > 3 and rnd.random() < .35:
        it["needs"] = [rnd.choice(ids[: max(1, ids.index(it["id"]))])]
atlas = {
    "title": "Bike Shop Atlas", "subtitle": "A made-up online bike shop: its journeys, the stories in them, the services that build them and the checks that prove them.",
    "footer": "Example data from make_demo.py.", "start": "ST-08", "groupLabel": "Journey",
    "words": {"items": "stories", "item": "story", "parent": "Part of", "needs": "Needs first", "by": "Needed by", "kids": "Stories in this epic:"},
    "kinds": {"epic": {"label": "epic", "plural": "epics", "glyph": "star", "umbrella": True}, "story": {"label": "story", "plural": "stories", "glyph": "page", "round": True}},
    "groups": [{"id": j} for j in journeys],
    "facets": [{"key": "service", "label": "Runs in service", "noun": "service", "plural": "services", "glyph": "cube", "groups": services, "missing": "no service yet"},
               {"key": "store", "label": "Keeps data in", "noun": "data store", "plural": "stores", "glyph": "drum", "missing": "stores nothing yet"}],
    "chain": {"levels": [{"label": "rule", "plural": "rules", "glyph": "card", "shape": "card"},
                         {"label": "scenario", "plural": "scenarios", "glyph": "ticket", "shape": "ticket", "missing": "no scenarios yet"},
                         {"label": "check", "plural": "automated checks", "glyph": "rosette", "shape": "badge", "missing": "nothing automated yet"}]},
    "items": items,
}
out = pathlib.Path(__file__).with_name("demo.json")
out.write_text(json.dumps(atlas, indent=1), encoding="utf-8")
print(out, len(items), "items")
