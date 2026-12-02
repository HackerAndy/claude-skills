#!/usr/bin/env python3
"""Build a Relation Atlas page from a data file.

    python3 build_atlas.py <atlas.json> <out.html> [--theme theme.css]

Checks the data first (ids unique, every link points at something that exists, glyph names known) and stops
with a plain list of problems if any. --theme takes a CSS file of token overrides (:root { --paper: ...; })
appended after the defaults, to put the page in a project's own colours and fonts.
"""
import json, re, sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "assets" / "atlas.html"
GLYPHS = set(re.findall(r'<symbol id="g-([a-z]+)"', TEMPLATE.read_text(encoding="utf-8")))


def check(a):
    p = []
    for key in ("groups", "items"):
        if not a.get(key):
            p.append(f'"{key}" is missing or empty')
    if p:
        return p
    groups = [g if isinstance(g, str) else g.get("id") for g in a["groups"]]
    kinds = a.get("kinds", {})
    states = {s["id"] for s in a.get("states", [])} or {"idea", "sketch", "buildable", "settled", "proven"}
    facets = a.get("facets", [])
    levels = (a.get("chain") or {}).get("levels", [])
    for name, g in [(k, v.get("glyph")) for k, v in kinds.items()] + [(f.get("key"), f.get("glyph")) for f in facets] + [(l.get("label"), l.get("glyph")) for l in levels]:
        if g not in GLYPHS:
            p.append(f'{name}: glyph "{g}" is not in the library ({", ".join(sorted(GLYPHS))})')
    ids = [i.get("id") for i in a["items"]]
    seen = set()
    for i in ids:
        if i in seen:
            p.append(f"item id {i} is used twice")
        seen.add(i)
    for it in a["items"]:
        w = it.get("id", "?")
        for f in ("id", "label", "group"):
            if not it.get(f):
                p.append(f'{w}: no "{f}"')
        if it.get("group") and it["group"] not in groups:
            p.append(f'{w}: group "{it["group"]}" is not in "groups"')
        if kinds and it.get("kind") not in kinds:
            p.append(f'{w}: kind "{it.get("kind")}" is not in "kinds"')
        if it.get("state") and it["state"] not in states:
            p.append(f'{w}: state "{it["state"]}" is not in "states"')
        if it.get("parent") and it["parent"] not in seen:
            p.append(f'{w}: parent {it["parent"]} does not exist')
        for d in it.get("needs", []):
            if d not in seen:
                p.append(f"{w}: needs {d}, which does not exist")
        for k in it.get("facets", {}):
            if k not in {f["key"] for f in facets}:
                p.append(f'{w}: facet "{k}" is not in "facets"')
        ch = it.get("chain")
        if ch is not None:
            if len(ch) > len(levels):
                p.append(f"{w}: chain has {len(ch)} levels but chain.levels lists {len(levels)}")
            for li, nodes in enumerate(ch):
                prev = {n["id"] for n in ch[li - 1]} if li else set()
                for n in nodes:
                    for f in n.get("from", []):
                        if f not in prev:
                            p.append(f"{w}: chain level {li + 1} node {n.get('id')} comes from {f}, which is not on level {li}")
    return p


def main():
    args = sys.argv[1:]
    theme = ""
    if "--theme" in args:
        i = args.index("--theme")
        theme = pathlib.Path(args[i + 1]).read_text(encoding="utf-8")
        del args[i:i + 2]
    if len(args) != 2:
        sys.exit(__doc__)
    data = json.loads(pathlib.Path(args[0]).read_text(encoding="utf-8"))
    problems = check(data)
    if problems:
        print(f"{len(problems)} problem(s) in {args[0]}:", *problems[:40], sep="\n  ", file=sys.stderr)
        sys.exit(1)
    page = TEMPLATE.read_text(encoding="utf-8")
    title = data.get("title", "Relation Atlas").replace("&", "&amp;").replace("<", "&lt;")
    page = (page.replace("/*__ATLAS__*/null", json.dumps(data, separators=(",", ":")).replace("</", "<\\/"))
                .replace("__TITLE__", title).replace("/*__THEME__*/", theme))
    out = pathlib.Path(args[1])
    out.write_text(page, encoding="utf-8")
    print(f"{out}  {out.stat().st_size // 1024} KB  {len(data['items'])} items, {len(data['groups'])} groups, "
          f"{len(data.get('facets', []))} facets, {len((data.get('chain') or {}).get('levels', []))} chain levels")


if __name__ == "__main__":
    main()
