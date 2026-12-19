#!/usr/bin/env python3
"""Build a visual-first infographic page from a JSON spec.

    python3 build.py spec.json -o page.html [--strict]

The spec names a takeaway title and a list of picture blocks (waffle, icon array,
pictogram, scale, trend, ...). Every block draws its data as a picture with the
words placed on it, and tucks the exact numbers into a collapsed "Numbers" table.
The output is one self-contained HTML file (inline SVG and CSS, no scripts
needed to read it), in light and dark, printable.

Word budgets are enforced as warnings, printed to stderr; --strict turns them
into a failing exit code. See references/blocks.md for every block's fields.
"""
import argparse
import html
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from icons import ICONS, STATUS_ICON, symbol_defs  # noqa: E402

WIDTH = {"full": 1000, "half": 470, "third": 293}
SPAN_COLS = {"full": 6, "half": 3, "third": 2}
CATS = ["c1", "c2", "c4", "c5", "c3"]  # automatic order; amber c3 last, it shares a hue with "watch"
STATUS_WORD = {"good": "On track", "watch": "Watch", "act": "Act now"}

# Word budgets. A visual learner should get the point from the picture; words
# only label it. Limits follow the research summary in references/research.md.
BUDGET = {"title": 16, "subtitle": 30, "heading": 12, "block_title": 10, "note": 25,
          "callout": 25, "label": 6, "annotation": 8, "page_words": 220}


class Ctx:
    """Per-build state: warnings and the icons used."""

    def __init__(self):
        self.warnings = []
        self.icons = set()
        self.n = 0

    def uid(self, prefix):
        self.n += 1
        return f"{prefix}{self.n}"

    def warn(self, msg):
        self.warnings.append(msg)

    def icon(self, name, where):
        if not name:
            return None
        if name not in ICONS:
            self.warn(f"{where}: unknown icon '{name}', using 'dot'. Known: {', '.join(sorted(ICONS))}")
            name = "dot"
        self.icons.add(name)
        return name


def esc(s):
    return html.escape(str(s), quote=True)


def words(s):
    return len(re.findall(r"[\w$%'.,-]+", str(s or "")))


def budget(ctx, kind, text, where):
    n = words(text)
    if text and n > BUDGET[kind]:
        ctx.warn(f"{where}: {kind} has {n} words (budget {BUDGET[kind]}). Show it, don't say it.")


def tw(s, size):
    """Rough rendered width of text in SVG units."""
    return len(str(s)) * size * 0.6


def fmt(v, unit="", ref=None):
    """Compact, rounded number with its unit: $1.2M, 45%, 1,240 orders.

    ref: the largest value in the same picture, so every label in it uses one
    scale (12.4K next to 8.3K, never 12K next to 8,300).
    """
    if v is None:
        return "–"
    a = abs(ref if (ref is not None and abs(v) >= 1000) else v)
    if a >= 1e9:
        s = f"{v / 1e9:.1f}".rstrip("0").rstrip(".") + "B"
    elif a >= 1e6:
        s = f"{v / 1e6:.1f}".rstrip("0").rstrip(".") + "M"
    elif a >= 1e5:
        s = f"{v / 1e3:.0f}K"
    elif a >= 1e4:
        s = f"{v / 1e3:.1f}".rstrip("0").rstrip(".") + "K"
    elif a >= 1000:
        s = f"{v:,.0f}"
    elif a >= 100 or float(v).is_integer():
        s = f"{v:.0f}"
    elif a >= 10:
        s = f"{v:.1f}".rstrip("0").rstrip(".")
    else:
        s = f"{v:.2f}".rstrip("0").rstrip(".")
    unit = unit or ""
    if unit in ("$", "€", "£", "¥") and a < 100 and not float(v).is_integer():
        s = f"{v:.2f}"  # money keeps its cents: $16.50, not $16.5
    if unit in ("$", "€", "£", "¥"):
        return ("-" if v < 0 else "") + unit + s.lstrip("-")
    if unit in ("%", "x", "×", "¢") or unit.startswith(("%", "°")):
        return s + unit
    return f"{s} {unit}".strip()


def pct(v, digits=0):
    return f"{v * 100:.{digits}f}%"


def svg(w, h, body, alt):
    return (f'<svg class="viz" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="{esc(alt)}">'
            f"{body}</svg>")


def use(name, x, y, size, cls="f-accent", extra=""):
    return f'<use href="#i-{name}" x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" class="{cls}"{extra}/>'


def text(x, y, s, size=13, cls="t-ink", anchor="start", weight=None, extra=""):
    w = f' font-weight="{weight}"' if weight else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" class="{cls}" text-anchor="{anchor}"{w}{extra}>'
            f"{esc(s)}</text>")


def status_of(value, target, better="up", watch=0.9):
    """good / watch / act: three levels so small misses don't look like alarms."""
    if target in (None, 0):
        return "good"
    ratio = value / target if better == "up" else target / value if value else 9
    if ratio >= 1:
        return "good"
    return "watch" if ratio >= watch else "act"


def nice_max(v):
    if v <= 0:
        return 1
    e = 10 ** math.floor(math.log10(v))
    for m in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if m * e >= v:
            return m * e
    return 10 * e


def nice_unit(v):
    """Smallest of 1, 2, 5, 10, 20, 50... that is at least v: one icon = a round number."""
    if v <= 1:
        return 1
    e = 10 ** math.floor(math.log10(v))
    for m in (1, 2, 5, 10):
        if m * e >= v:
            return m * e
    return 10 * e


def largest_remainder(values, total_cells):
    total = sum(values) or 1
    raw = [v / total * total_cells for v in values]
    cells = [int(math.floor(r)) for r in raw]
    order = sorted(range(len(values)), key=lambda i: raw[i] - cells[i], reverse=True)
    for i in order[: total_cells - sum(cells)]:
        cells[i] += 1
    return cells


def mark_classes(rows):
    """Focus rule: highlighted rows get the accent, the rest go neutral. No highlight: all accent."""
    any_hi = any(r.get("highlight") for r in rows)
    return ["f-accent" if (r.get("highlight") or not any_hi) else "f-base" for r in rows]


# ---------------------------------------------------------------- blocks
# Each renderer returns (inner_html, alt_sentence, table_rows).

def b_hero(b, W, ctx, where):
    v, unit = b["value"], b.get("unit", "")
    comp = b.get("compare")
    icon = ctx.icon(b.get("icon"), where)
    parts = ['<div class="hero">']
    if icon:
        parts.append(f'<svg class="hero-icon" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-{icon}" class="f-accent"/></svg>')
    num = fmt(v, unit)
    if unit and num.endswith(" " + unit):
        num_html = f'{esc(num[: -len(unit) - 1])}<span class="hero-unit">{esc(unit)}</span>'
    else:
        num_html = esc(num)
    parts.append(f'<div class="hero-num">{num_html}</div>')
    if b.get("label"):
        parts.append(f'<div class="hero-label">{esc(b["label"])}</div>')
    parts.append("</div>")
    alt = f'{b.get("label", "Value")}: {fmt(v, unit)}'
    rows = [("Value", fmt(v, unit))]
    if not comp and not b.get("spark"):
        ctx.warn(f"{where}: hero has no 'compare' or 'spark'. A number alone means little; compare it to something.")
    if comp:
        c = comp["value"]
        better = b.get("better", "up")
        st = status_of(v, c, better, b.get("watch", 0.95))
        delta = (v - c) / abs(c) if c else 0
        arrow = "▲" if delta >= 0 else "▼"
        word = f' <span class="chip-word">{STATUS_WORD[st]}</span>' if b.get("status", True) else ""
        # A change between two percentages is told in points: 46% -> 18% is "28 points", not "61%".
        change = f"{abs(v - c):.1f}".rstrip("0").rstrip(".") + " points" if unit == "%" else pct(abs(delta))
        parts.append(f'<div class="chip s-{st}">{arrow} {change} vs {esc(comp.get("label", "before"))}{word}</div>')
        # Two bars on one scale: the comparison as a picture, not just a delta.
        top = nice_max(max(v, c))
        lw = min(W * 0.42, max(tw(comp.get("label", "before"), 12), tw(b.get("now_label", "Now"), 12)) + 10)
        bw = W - lw - 70
        body = ""
        refs = b.get("refs", [])  # extra reference points: a record, a peer, a target
        bars_ = [(b.get("now_label", "Now"), v, f"f-{st}"), (comp.get("label", "before"), c, "f-base")]
        bars_ += [(r.get("label", ""), r["value"], "f-faint") for r in refs]
        top = nice_max(max(x[1] for x in bars_))
        lw = min(W * 0.42, max(tw(x[0], 12) for x in bars_) + 10)
        bw = W - lw - 70
        for i, (lab, val, cls) in enumerate(bars_):
            y = 6 + i * 26
            w = max(1.5, val / top * bw)
            body += text(0, y + 14, lab, 12, "t-muted")
            body += f'<rect x="{lw:.1f}" y="{y}" width="{w:.1f}" height="18" rx="3" class="{cls}"/>'
            body += text(lw + w + 6, y + 14, fmt(val, unit, top), 12, "t-ink", weight=600)
        parts.append(svg(W, 6 + len(bars_) * 26, body, f"{fmt(v, unit)} against " + ", ".join(f"{x[0]} {fmt(x[1], unit)}" for x in bars_[1:])))
        rows += [(r.get("label", ""), fmt(r["value"], unit)) for r in refs]
        alt += f", {change} {'above' if delta >= 0 else 'below'} {comp.get('label')} ({fmt(c, unit)})"
        rows.append((comp.get("label", "Compare"), fmt(c, unit)))
    if b.get("spark"):
        s = b["spark"]
        lo, hi = min(s), max(s)
        span = (hi - lo) or 1
        h = 46
        pts = [(i / (len(s) - 1 or 1) * (W - 12) + 4, h - 6 - (x - lo) / span * (h - 14)) for i, x in enumerate(s)]
        d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        body = f'<path d="{d}" class="s-line-accent w-hi" fill="none"/>'
        body += f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="4" class="f-accent"/>'
        parts.append(svg(W, h, body, f"Trend over {len(s)} periods, from {fmt(s[0], unit)} to {fmt(s[-1], unit)}"))
        rows.append(("Trend", ", ".join(fmt(x, unit) for x in s)))
    return "".join(parts), alt, rows


def b_waffle(b, W, ctx, where):
    parts = b["parts"]
    vals = [p["value"] for p in parts]
    total = b.get("total", sum(vals))
    rest = max(0, total - sum(vals))
    cells = largest_remainder(vals + ([rest] if rest else []), 100)
    icon = ctx.icon(b.get("icon"), where)
    side = {"full": 300, "half": 220}.get(b.get("_span"), 250)
    gap = side * 0.012
    cs = (side - 9 * gap) / 10
    classes = []
    for i, n in enumerate(cells):
        cls = "f-faint" if (rest and i == len(cells) - 1) else (parts[i].get("color") and f"f-{parts[i]['color']}") or f"f-{CATS[i % 5]}"
        classes += [cls] * n
    body = ""
    for k, cls in enumerate(classes):
        r, c = divmod(k, 10)
        x, y = c * (cs + gap), r * (cs + gap)
        if icon:
            body += use(icon, x, y, cs, cls)
        else:
            body += f'<rect x="{x:.1f}" y="{y:.1f}" width="{cs:.1f}" height="{cs:.1f}" rx="{cs * 0.18:.1f}" class="{cls}"/>'
    # Direct labels: big share in the part's color, then the words.
    stacked = b.get("_span") == "third"
    lx, ly = (0, side + 30) if stacked else (side + 28, 30)
    unit = b.get("unit", "")
    rowh = 70 if unit else 58
    for i, p in enumerate(parts):
        share = p["value"] / total if total else 0
        y = ly + i * rowh
        cls = (p.get("color") and f"t-{p['color']}") or f"t-{CATS[i % 5]}"
        body += text(lx, y, pct(share), 30, cls, weight=750)
        body += text(lx, y + 20, p["label"], 14, "t-ink", weight=600)
        if unit:
            body += text(lx, y + 36, fmt(p["value"], unit, max(vals)), 12, "t-muted")
    h = (side + 30 + len(parts) * rowh) if stacked else max(side, 30 + len(parts) * rowh)
    alt = "; ".join(f"{p['label']} {pct(p['value'] / total if total else 0)}" for p in parts)
    rows = [(p["label"], fmt(p["value"], unit), pct(p["value"] / total if total else 0)) for p in parts]
    return svg(W, h, body, "Share of the whole: " + alt), alt, rows


def b_icon_array(b, W, ctx, where):
    of = b["of"]
    icon = ctx.icon(b.get("icon", "person"), where)
    if of > 1000:
        ctx.warn(f"{where}: icon_array of {of} is too many to see; restate it as 'in 100' or 'in 1,000'.")
    if of > 200 and icon != "dot":
        ctx.warn(f"{where}: {of} pictograms are too small to recognise; use icon 'dot' above 200.")
    panels = [{"count": b["count"], "label": b.get("label", ""), "title": b.get("panel_title")}]
    comps = b.get("compare") or []
    for c in comps if isinstance(comps, list) else [comps]:
        panels.append({"count": c["count"], "label": c.get("label", b.get("label", "")), "title": c.get("panel_title")})
    if len(panels) > 1 and not panels[0]["title"]:
        ctx.warn(f"{where}: side-by-side icon arrays need a 'panel_title' on each, or readers can't tell them apart.")
    cols = of if of <= 10 else 10 if of <= 100 else 20 if of <= 200 else 25 if of <= 500 else 50
    rws = math.ceil(of / cols)
    pw = (W - 30 * (len(panels) - 1)) / len(panels)
    if of > 100:
        pw -= (cols // 10) * 0.6 * pw / cols
    cap = 46 if of <= 20 else 30
    size = min(cap, pw / cols * 0.88, 190 / rws / 1.14 if of <= 100 else 99)  # grid plus header about as tall as a waffle
    step = size * 1.14
    hdr = 84
    body = ""
    for pi, p in enumerate(panels):
        ox = pi * (pw + 30)
        if p["title"]:
            body += text(ox, 14, p["title"], 13, "t-muted", weight=600)
        body += text(ox, 48, f"{fmt(p['count'])} in {fmt(of)}", 30, "t-accent", weight=750)
        body += text(ox, 68, p["label"], 14, "t-ink")
        chunk = step * 0.6 if of > 100 else 0  # a gap every 10 icons, so big arrays can be counted
        for k in range(of):
            if of > 100:  # fill one 10x10 block of 100 before starting the next
                blk, (rr, cc) = divmod(k, 100)[0], divmod(k % 100, 10)
                br, bc = divmod(blk, cols // 10)
                r, c = br * 10 + rr, bc * 10 + cc
            else:
                r, c = divmod(k, cols)
            cls = "f-accent" if k < p["count"] else "f-faint"
            body += use(icon, ox + c * step + (c // 10) * chunk, hdr + r * step + (r // 10) * chunk, size, cls)
    h = hdr + rws * step + (rws // 10) * (step * 0.6 if of > 100 else 0)
    alt = "; ".join(f"{p['count']} in {of} {p['label']}" for p in panels)
    rows = [(p["title"] or p["label"], f"{p['count']} in {of}", pct(p["count"] / of, 1)) for p in panels]
    return svg(W, h, body, alt), alt, rows


def b_pictogram(b, W, ctx, where):
    rows_ = b["rows"]
    icon_default = ctx.icon(b.get("icon", "dot"), where)
    mx = max(r["value"] for r in rows_)
    unit_v = b.get("per_icon") or nice_unit(mx / 20)
    unit = b.get("unit", "")
    lw = min(W * 0.3, max(tw(r["label"], 14) for r in rows_) + 14)
    size, gap5 = 24, 8
    room = W - lw - 90
    n_max = mx / unit_v
    step = min(28, room / (n_max + n_max / 5 * gap5 / 28 + 1))
    size = step * 0.86
    classes = mark_classes(rows_)
    body = ""
    rh = max(34, size + 12)
    for i, r in enumerate(rows_):
        y = 8 + i * rh
        body += text(0, y + size * 0.72, r["label"], 14, "t-ink", weight=600 if r.get("highlight") else None)
        n = r["value"] / unit_v
        ic = ctx.icon(r.get("icon"), where) or icon_default
        x = lw
        whole = int(n)
        for k in range(whole):
            body += use(ic, x, y, size, classes[i])
            x += step + (gap5 if (k + 1) % 5 == 0 else 0)
        frac = n - whole
        if frac > 0.04:
            cid = ctx.uid("clip")
            body += (f'<clipPath id="{cid}"><rect x="{x:.1f}" y="{y}" width="{size * frac:.1f}" height="{size}"/></clipPath>'
                     + use(ic, x, y, size, classes[i], f' clip-path="url(#{cid})"'))
            x += step
        body += text(x + 6, y + size * 0.72, fmt(r["value"], unit, mx), 14, "t-ink", weight=700)
    key_y = 8 + len(rows_) * rh + 8
    kx = lw
    for ic in dict.fromkeys([ctx.icon(r.get("icon"), where) or icon_default for r in rows_]):
        body += use(ic, kx, key_y, 16, "f-base")
        kx += 20
    body += text(kx + 2, key_y + 13, f"= {fmt(unit_v, unit)}", 12, "t-muted")
    alt = "; ".join(f"{r['label']} {fmt(r['value'], unit)}" for r in rows_)
    return svg(W, key_y + 24, body, alt), alt, [(r["label"], fmt(r["value"], unit)) for r in rows_]


def b_bars(b, W, ctx, where):
    rows_ = list(b["rows"])
    if b.get("sort", True):
        rows_.sort(key=lambda r: r["value"], reverse=True)
    unit = b.get("unit", "")
    has_icons = any(r.get("icon") for r in rows_)
    need = max(tw(r["label"], 14) for r in rows_) + 14 + (26 if has_icons else 0)
    # Labels too long to sit beside the bars go above them, so a label never runs onto its bar.
    stacked = need > W * 0.38
    lw = 0 if stacked else need
    target = b.get("target")
    top = max([r["value"] for r in rows_] + ([target["value"]] if target else []))
    bw = W - lw - 80
    classes = mark_classes(rows_)
    body = ""
    rh = 52 if stacked else 34
    for i, r in enumerate(rows_):
        y = 6 + i * rh
        by = y + 22 if stacked else y  # top of the bar
        ic = ctx.icon(r.get("icon"), where)
        if ic:
            body += use(ic, 0, y + 1, 20, classes[i])
        body += text(26 if has_icons else 0, y + 16, r["label"], 14, "t-ink", weight=600 if r.get("highlight") else None)
        w = max(1.5, r["value"] / top * bw) if top else 1.5
        y = by
        body += f'<rect x="{lw:.1f}" y="{y}" width="{w:.1f}" height="22" rx="3" class="{classes[i]}"/>'
        vtxt = fmt(r["value"], unit, top)
        vx = lw + w + 6
        if target:  # a value label that would sit on the target line moves just past it
            tx_ = lw + target["value"] / top * bw
            if vx - 3 <= tx_ <= vx + tw(vtxt, 13) + 3:
                vx = tx_ + 5
        body += text(vx, y + 16, vtxt, 13, "halo t-ink", weight=700, extra=' paint-order="stroke"')
    h = 6 + len(rows_) * rh - (8 if stacked else 0)
    if target:
        tx = lw + target["value"] / top * bw
        # Behind the bars and labels: the target never strikes through a value.
        body = f'<line x1="{tx:.1f}" x2="{tx:.1f}" y1="0" y2="{h:.1f}" class="s-ink" stroke-dasharray="4 3"/>' + body
        body += text(tx, h + 14, f'{target.get("label", "target")} {fmt(target["value"], unit)}', 12, "t-muted", "middle")
        h += 20
    alt = "; ".join(f"{r['label']} {fmt(r['value'], unit)}" for r in rows_)
    return svg(W, h, body, alt), alt, [(r["label"], fmt(r["value"], unit)) for r in rows_]


def b_trend(b, W, ctx, where):
    xs = b["x"]
    series = b["series"]
    unit = b.get("unit", "")
    allv = [v for s in series for v in s["values"] if v is not None]
    tgt = b.get("target")
    if tgt:
        allv.append(tgt["value"])
    zero = b.get("zero", True)
    lo, hi = (0 if zero else min(allv)), max(allv)
    step = nice_unit((hi - lo) / 4 or 1)
    lo = 0 if zero else math.floor(lo / step) * step
    hi = math.ceil(hi / step) * step
    if hi == lo:
        hi = lo + step
    ticks = [lo + k * step for k in range(int(round((hi - lo) / step)) + 1)]
    if len(ticks) > 6:
        ticks = ticks[::2]
    end_w = max(tw(f"{s.get('name', '')} {fmt(s['values'][-1], unit)}", 13) for s in series) + 14
    L, R, T, B = 46, min(end_w, W * 0.3), 34, 28
    H = b.get("height", 300 if W > 600 else 240)
    pw, ph = W - L - R, H - T - B

    def X(i):
        return L + (i / (len(xs) - 1 or 1)) * pw

    def Y(v):
        return T + ph - (v - lo) / ((hi - lo) or 1) * ph

    body = ""
    for v in ticks:
        body += f'<line x1="{L}" x2="{L + pw:.1f}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="s-grid"/>'
        body += text(L - 6, Y(v) + 4, fmt(v, unit), 11, "t-muted", "end")
    every = max(1, math.ceil(len(xs) / (pw / 64)))
    for i, x in enumerate(xs):
        if i % every == 0 or i == len(xs) - 1:
            body += text(X(i), H - 8, x, 11, "t-muted", "middle")
    if tgt:
        body += f'<line x1="{L}" x2="{L + pw:.1f}" y1="{Y(tgt["value"]):.1f}" y2="{Y(tgt["value"]):.1f}" class="s-ink" stroke-dasharray="5 4"/>'
        body += text(L + pw - 4, Y(tgt["value"]) - 6, f'{tgt.get("label", "target")} {fmt(tgt["value"], unit)}', 11, "halo t-muted", "end", 600, ' paint-order="stroke"')
    any_hi = any(s.get("highlight") for s in series)
    fc = b.get("forecast_from")
    ends = []
    for si, s in enumerate(series):
        hi_s = s.get("highlight") or not any_hi
        cls = "accent" if hi_s and (any_hi or len(series) == 1) else (CATS[si % 5] if not any_hi else "base")
        pts = [(X(i), Y(v)) for i, v in enumerate(s["values"]) if v is not None]
        solid = pts if fc is None else pts[: fc + 1]
        dashed = [] if fc is None else pts[fc:]
        if len(series) == 1 and lo == 0:
            area = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in solid) + f"L{solid[-1][0]:.1f} {Y(lo):.1f}L{solid[0][0]:.1f} {Y(lo):.1f}z"
            body += f'<path d="{area}" class="f-{cls}" opacity="0.12"/>'
        wcls = "w-hi" if hi_s else "w-lo"
        body += f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in solid)}" class="s-line-{cls} {wcls}" fill="none"/>'
        if dashed:
            body += f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in dashed)}" class="s-line-{cls} {wcls}" fill="none" stroke-dasharray="6 5"/>'
        body += f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="4" class="f-{cls}"/>'
        ends.append([pts[-1][1], f"{s.get('name', '')} {fmt(s['values'][-1], unit)}".strip(), cls])
        if b.get("label_start"):
            body += f'<circle cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}" r="4" class="f-{cls}"/>'
            body += text(pts[0][0] + 6, pts[0][1] - 9, fmt(s["values"][0], unit), 13, f"halo t-{cls}", "start", 700, ' paint-order="stroke"')
    # End labels, nudged apart so they don't overlap.
    ends.sort()
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 16)
    for y, lab, cls in ends:
        body += text(L + pw + 8, y + 4, lab, 13, f"t-{cls}", weight=700)
    if fc is not None:
        body += text(X(fc) + 4, T - 4, "forecast →", 11, "t-muted")
    # Annotations: the words go on the picture, at the moment they describe.
    for ai, a in enumerate(b.get("annotations", [])):
        budget(ctx, "annotation", a["text"], where + " annotation")
        i = xs.index(a["x"]) if a["x"] in xs else int(a["x"])
        s = series[a.get("series", 0)]
        v = s["values"][i]
        px, py = X(i), Y(v)
        room_above, room_below = py - T, T + ph - py
        above = room_above > 50 if a.get("place") is None else a["place"] == "above"
        if a.get("place") is None:  # only choose a side when the spec didn't
            if above and room_above < 40 <= room_below:
                above = False
            elif not above and room_below < 46 <= room_above:
                above = True
        ty = py - 34 if above else py + 40
        ty = min(max(ty, 14), T + ph - 4)  # may rise into the top margin, never above the card
        w = tw(a["text"], 12)
        tx = min(max(px, L + w / 2), L + pw - w / 2)
        body += f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{tx:.1f}" y2="{ty + (8 if above else -14):.1f}" class="s-ink" stroke-width="1"/>'
        body += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" class="f-bg s-ink" stroke-width="2"/>'
        body += text(tx, ty, a["text"], 12, "halo t-ink", "middle", 600, ' paint-order="stroke"')
    alt = "; ".join(f"{s.get('name', 'Series')} from {fmt(s['values'][0], unit)} ({xs[0]}) to {fmt(s['values'][-1], unit)} ({xs[-1]})" for s in series)
    table = [("", *xs)] + [(s.get("name", "Value"), *[fmt(v, unit) for v in s["values"]]) for s in series]
    return svg(W, H, body, alt), alt, table


def b_slope(b, W, ctx, where):
    rows_ = b["rows"]
    unit = b.get("unit", "")
    better = b.get("better", "up")
    allv = [r[k] for r in rows_ for k in ("from", "to")]
    # From zero by default: a slope has no axis, so a zoomed one silently exaggerates.
    lo, hi = min(0, min(allv)) if b.get("zero", True) else min(allv), max(allv)
    lw = max(tw(f"{r['label']} {fmt(r['from'], unit)}", 13) for r in rows_) + 10
    rw = max(tw(f"{fmt(r['to'], unit)} {r['label']}", 13) for r in rows_) + 10
    T, H = 30, b.get("height", 260)
    x1, x2 = lw, W - rw

    def Y(v):
        return T + (H - T - 14) * (1 - (v - lo) / ((hi - lo) or 1))

    any_hi = any(r.get("highlight") for r in rows_)
    body = text(x1, 16, b.get("left", "Before"), 13, "t-muted", "middle", 700)
    body += text(x2, 16, b.get("right", "After"), 13, "t-muted", "middle", 700)
    body += f'<line x1="{x1}" x2="{x1}" y1="{T - 6}" y2="{H - 6}" class="s-grid"/><line x1="{x2:.1f}" x2="{x2:.1f}" y1="{T - 6}" y2="{H - 6}" class="s-grid"/>'
    left, right = [], []
    for r in rows_:
        up = r["to"] >= r["from"]
        if any_hi:
            cls = "accent" if r.get("highlight") else "base"
        else:
            cls = "good" if up == (better == "up") else "act"
        body += f'<line x1="{x1}" y1="{Y(r["from"]):.1f}" x2="{x2:.1f}" y2="{Y(r["to"]):.1f}" class="s-line-{cls} {"w-hi" if cls != "base" else "w-lo"}"/>'
        body += f'<circle cx="{x1}" cy="{Y(r["from"]):.1f}" r="4" class="f-{cls}"/><circle cx="{x2:.1f}" cy="{Y(r["to"]):.1f}" r="4" class="f-{cls}"/>'
        left.append([Y(r["from"]), f"{r['label']} {fmt(r['from'], unit)}", cls])
        right.append([Y(r["to"]), f"{fmt(r['to'], unit)} {r['label']}", cls])
    for side, x, anchor in ((left, x1 - 8, "end"), (right, x2 + 8, "start")):
        side.sort()
        for i in range(1, len(side)):
            side[i][0] = max(side[i][0], side[i - 1][0] + 16)
        for y, lab, cls in side:
            body += text(x, y + 4, lab, 13, f"t-{cls}" if cls != "base" else "t-muted", anchor, 600)
    H = max(H, max(y for y, _, _ in left + right) + 12)
    alt = "; ".join(f"{r['label']} {fmt(r['from'], unit)} to {fmt(r['to'], unit)}" for r in rows_)
    return svg(W, H, body, alt), alt, [("", b.get("left", "Before"), b.get("right", "After"))] + [(r["label"], fmt(r["from"], unit), fmt(r["to"], unit)) for r in rows_]


def b_scale(b, W, ctx, where):
    items = b["items"]
    unit = b.get("unit", "")
    mx = max(i["value"] for i in items)
    n = len(items)
    rmax = min(b.get("height", 220) / 2, (W - 20 * (n - 1)) / n / 2 * 0.95)
    rs = [max(1.5, math.sqrt(i["value"] / mx) * rmax) for i in items]  # area, not radius, encodes value
    gap = 24
    total = sum(2 * r for r in rs) + gap * (n - 1)
    x = (W - total) / 2
    base = 2 * rmax + 8
    classes = mark_classes(items)
    body = ""
    for k, (it, r) in enumerate(zip(items, rs)):
        cx = x + r
        body += f'<circle cx="{cx:.1f}" cy="{base - r:.1f}" r="{r:.1f}" class="{classes[k]}"/>'
        ic = ctx.icon(it.get("icon"), where)
        if ic and r > 14:
            s = r * 0.9
            body += use(ic, cx - s / 2, base - r - s / 2, s, "f-bg")
        body += text(cx, base + 22, fmt(it["value"], unit), 16, "t-ink", "middle", 750)
        body += text(cx, base + 40, it["label"], 13, "t-muted", "middle")
        x += 2 * r + gap
    lo = min(i["value"] for i in items)
    ratio = mx / lo if lo else 0
    h = base + 50
    if ratio > 1 or b.get("ratio_text"):
        big = max(items, key=lambda i: i["value"])["label"]
        small = min(items, key=lambda i: i["value"])["label"]

        def low(t):
            return t[:1].lower() + t[1:] if t[1:2].islower() else t
        if ratio >= 2:
            times = f"{ratio:,.0f}×" if ratio >= 10 else f"{ratio:.1f}×"
            say = f"{big}: {times} as much as {low(small)}"
        else:
            say = f"{small} = {pct(1 / ratio)} of {low(big)}" if ratio else ""
        body += text(W / 2, h + 8, b.get("ratio_text") or say, 14, "t-accent", "middle", 700)
        h += 22
    alt = "Sizes by area: " + "; ".join(f"{i['label']} {fmt(i['value'], unit)}" for i in items)
    return svg(W, h, body, alt), alt, [(i["label"], fmt(i["value"], unit)) for i in items]


def b_progress(b, W, ctx, where):
    rows_ = b["rows"]
    unit = b.get("unit", "")
    lw = min(W * 0.32, max(tw(r["label"], 14) for r in rows_) + 14)
    sw = 96
    bw = W - lw - sw - 100
    body = ""
    rh = 40
    table = []
    for i, r in enumerate(rows_):
        y = 8 + i * rh
        st = status_of(r["value"], r["target"], r.get("better", b.get("better", "up")), b.get("watch", 0.9))
        top = r.get("max") or max(r["value"], r["target"]) * 1.15
        body += text(0, y + 16, r["label"], 14, "t-ink", weight=600)
        body += f'<rect x="{lw:.1f}" y="{y}" width="{bw:.1f}" height="22" rx="4" class="f-faint"/>'
        body += f'<rect x="{lw:.1f}" y="{y + 4}" width="{max(1.5, r["value"] / top * bw):.1f}" height="14" rx="3" class="f-{st}"/>'
        tx = lw + r["target"] / top * bw
        body += f'<line x1="{tx:.1f}" x2="{tx:.1f}" y1="{y - 3}" y2="{y + 25}" class="s-ink" stroke-width="2.5"/>'
        ru = r.get("unit", unit)
        body += text(lw + bw + 8, y + 16, f'{fmt(r["value"], ru)} / {fmt(r["target"], ru)}', 13, "t-ink", weight=700)
        sx = W - sw
        body += use(STATUS_ICON[st], sx, y + 2, 18, f"f-{st}") + text(sx + 24, y + 16, STATUS_WORD[st], 13, f"t-{st}", weight=700)
        ctx.icons.add(STATUS_ICON[st])
        table.append((r["label"], fmt(r["value"], ru), fmt(r["target"], ru), STATUS_WORD[st]))
    h = 8 + len(rows_) * rh
    body += text(lw, h + 6, "▮ actual   ┃ target", 11, "t-muted")
    alt = "; ".join(f"{t[0]} {t[1]} of {t[2]} target, {t[3]}" for t in table)
    return svg(W, h + 12, body, alt), alt, [("", "Actual", "Target", "Status")] + table


def b_flow(b, W, ctx, where):
    steps = b["steps"]
    unit = b.get("unit", "")
    funnel = b.get("funnel") and all("value" in s for s in steps)
    body = ""
    if funnel:
        mx = steps[0]["value"]
        lw = min(W * 0.3, max(tw(s["label"], 14) for s in steps) + 14)
        bw = W - lw - 150
        rh = 50
        drops = [(steps[i - 1]["value"] - steps[i]["value"]) / steps[i - 1]["value"] if steps[i - 1]["value"] else 0
                 for i in range(1, len(steps))]
        worst = drops.index(max(drops)) + 1 if drops else -1
        for i, s in enumerate(steps):
            y = 6 + i * rh
            w = max(2, s["value"] / mx * bw)
            ic = ctx.icon(s.get("icon"), where)
            body += text(0, y + 19, s["label"], 14, "t-ink", weight=600)
            body += f'<rect x="{lw + (bw - w) / 2:.1f}" y="{y}" width="{w:.1f}" height="28" rx="4" class="f-accent"/>'
            if ic and w > 34:
                body += use(ic, lw + bw / 2 - 10, y + 4, 20, "f-bg")
            body += text(lw + bw + 10, y + 19, fmt(s["value"], unit, mx), 14, "t-ink", weight=700)
            if i:
                cls = "t-act" if i == worst else "t-muted"
                body += text(lw + bw / 2, y - 5, f"▼ {pct(drops[i - 1])} drop off", 11, cls, "middle", 700 if i == worst else None)
        h = 6 + len(steps) * rh
        alt = " → ".join(f"{s['label']} {fmt(s['value'], unit)}" for s in steps)
        return svg(W, h, body, alt), alt, [(s["label"], fmt(s["value"], unit)) for s in steps]
    per_row = max(1, min(len(steps), int(W // 150)))
    cw = W / per_row
    r = min(30, cw * 0.22)
    rh = 2 * r + 70
    for i, s in enumerate(steps):
        row, col = divmod(i, per_row)
        cx, cy = col * cw + cw / 2, row * rh + r + 4
        ic = ctx.icon(s.get("icon", "dot"), where)
        if s.get("status") in STATUS_ICON:
            cls = f"f-{s['status']}"
        else:
            cls = "f-accent" if s.get("highlight") or not any(x.get("highlight") for x in steps) else "f-base"
        body += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" class="{cls}"/>'
        body += use(ic, cx - r * 0.55, cy - r * 0.55, r * 1.1, "f-bg")
        body += f'<circle cx="{cx - r * 0.8:.1f}" cy="{cy - r * 0.8:.1f}" r="10" class="f-ink"/>' + text(cx - r * 0.8, cy - r * 0.8 + 4, i + 1, 11, "t-bg", "middle", 700)
        body += text(cx, cy + r + 20, s["label"], 13, "t-ink", "middle", 700)
        if "value" in s or s.get("detail"):
            budget(ctx, "label", s.get("detail", ""), where + " step detail")
            dcls = f"t-{s['status']}" if s.get("status") in STATUS_ICON else "t-muted"
            body += text(cx, cy + r + 37, s.get("detail") or fmt(s["value"], unit), 12, dcls, "middle", 600 if s.get("status") else None)
        if b.get("arrows", True) and col < per_row - 1 and i < len(steps) - 1:
            x1, x2 = cx + r + 8, cx + cw - r - 8
            body += f'<line x1="{x1:.1f}" x2="{x2 - 6:.1f}" y1="{cy:.1f}" y2="{cy:.1f}" class="s-base" stroke-width="2.5"/>'
            body += f'<path d="M{x2:.1f} {cy:.1f}l-9 -6v12z" class="f-base"/>'
    rows_n = math.ceil(len(steps) / per_row)
    alt = " → ".join(s["label"] for s in steps)
    return svg(W, rows_n * rh, body, alt), alt, [(str(i + 1), s["label"], s.get("detail", "")) for i, s in enumerate(steps)]


def _date_num(d):
    s = str(d)
    m = re.match(r"^(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?$", s)
    if m:
        y, mo, da = int(m[1]), int(m[2] or 1), int(m[3] or 1)
        return y + (mo - 1) / 12 + (da - 1) / 365
    return float(d)


MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def _when(e):
    """'2025-03' -> 'Mar 2025', '2025-03-14' -> '14 Mar 2025'; other text is kept."""
    if e.get("when"):
        return e["when"]
    m = re.match(r"^(\d{4})-(\d{1,2})(?:-(\d{1,2}))?$", str(e["date"]))
    if not m:
        return str(e["date"])
    mon = f"{MONTHS[int(m[2]) - 1]} {m[1]}"
    return f"{int(m[3])} {mon}" if m[3] else mon


def b_timeline(b, W, ctx, where):
    ev = sorted(b["events"], key=lambda e: _date_num(e["date"]))
    spans = b.get("spans", [])
    nums = [_date_num(e["date"]) for e in ev] + [_date_num(s[k]) for s in spans for k in ("from", "to")]
    lo, hi = min(nums), max(nums)
    pad = (hi - lo) * 0.04 or 1
    lo, hi = lo - pad, hi + pad
    L, R = 10, 10

    def X(v):
        return L + (v - lo) / (hi - lo) * (W - L - R)

    # Phases get their own lanes under the axis, so they never sit on top of event markers.
    lane_end, span_lane = [], []
    for sp in spans:
        x1, x2 = X(_date_num(sp["from"])), X(_date_num(sp["to"]))
        x2 = max(x2, x1 + tw(sp["label"], 11) + 12)
        for li, end in enumerate(lane_end):
            if end < x1 - 4:
                lane_end[li] = x2
                span_lane.append(li)
                break
        else:
            lane_end.append(x2)
            span_lane.append(len(lane_end) - 1)
    lanes = len(lane_end)
    # Events alternate above and below the axis; a label moves out a level only if it would collide.
    ends = {}
    placed = []
    for i, e in enumerate(ev):
        x = X(_date_num(e["date"]))
        w = max(tw(e["label"], 13), tw(_when(e), 11)) + 14
        side = {"above": 1, "below": -1}.get(e.get("place"), 1 if i % 2 == 0 else -1)
        lvl = side
        while ends.get(lvl, -1e9) >= x - w / 2 and abs(lvl) < 4:
            lvl += side
        ends[lvl] = x + w / 2
        placed.append((e, x, lvl))
    up = max([lvl for _, _, lvl in placed if lvl > 0], default=0)
    dn = -min([lvl for _, _, lvl in placed if lvl < 0], default=0)
    step = 40
    axis = 14 + up * step + 8
    below0 = axis + 22 + lanes * 22  # first label row under the axis and the phase lanes
    body = f'<line x1="{L}" x2="{W - R}" y1="{axis}" y2="{axis}" class="s-base" stroke-width="3"/>'
    for sp, li in zip(spans, span_lane):
        x1, x2 = X(_date_num(sp["from"])), X(_date_num(sp["to"]))
        y = axis + 14 + li * 22
        body += f'<rect x="{x1:.1f}" y="{y}" width="{max(x2 - x1, 4):.1f}" height="16" rx="8" class="f-{sp.get("color", "c2")}" opacity="0.3"/>'
        body += f'<line x1="{x1:.1f}" x2="{x1:.1f}" y1="{axis}" y2="{y + 16}" class="s-grid"/>'
        body += text(x1 + 8, y + 12, sp["label"], 11, "t-ink", "start", 700)
    any_hi = any(e.get("highlight") for e in ev)
    lead, marks = "", ""  # all leader lines first, then markers and labels on top
    for e, x, lvl in placed:
        cls = "accent" if e.get("highlight") or not any_hi else "base"
        if lvl > 0:
            label_y = axis - 22 - (lvl - 1) * step
            date_y, line_to = label_y - 15, label_y + 4
        else:
            date_y = below0 + (-lvl - 1) * step
            label_y, line_to = date_y + 15, date_y - 11
        lead += f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{axis:.1f}" y2="{line_to:.1f}" class="s-grid"/>'
        ic = ctx.icon(e.get("icon"), where)
        if ic:
            marks += f'<circle cx="{x:.1f}" cy="{axis}" r="12" class="f-{cls}"/>' + use(ic, x - 8, axis - 8, 16, "f-bg")
        else:
            marks += f'<circle cx="{x:.1f}" cy="{axis}" r="6" class="f-{cls}"/>'
        half = max(tw(e["label"], 13), tw(_when(e), 11)) / 2
        tx = min(max(x, half + 2), W - half - 2)
        halo = ' paint-order="stroke"'
        marks += text(tx, date_y, _when(e), 11, "halo t-muted", "middle", None, halo)
        marks += text(tx, label_y, e["label"], 13, "halo t-accent" if cls == "accent" else "halo t-ink", "middle", 700, halo)
    body = lead + body + marks
    h = (below0 + (dn - 1) * step + 22) if dn else (axis + 18 + lanes * 22)
    alt = "; ".join(f"{_when(e)}: {e['label']}" for e in ev)
    alt += "".join(f"; {sp['label']} from {sp['from']} to {sp['to']}" for sp in spans)
    return svg(W, h, body, alt), alt, [(_when(e), e["label"]) for e in ev]


def b_versus(b, W, ctx, where):
    rows_ = b["rows"]
    a_lab, b_lab = b.get("a", "A"), b.get("b", "B")
    mid = W / 2
    cw = min(170, W * 0.32)
    bw = (W - cw) / 2 - 64
    rh = 38
    body = text(mid - cw / 2 - 8, 14, a_lab, 14, "t-c1", "end", 750) + text(mid + cw / 2 + 8, 14, b_lab, 14, "t-c2", "start", 750)
    table = [("", a_lab, b_lab)]
    for i, r in enumerate(rows_):
        y = 26 + i * rh
        unit = r.get("unit", b.get("unit", ""))
        top = max(r["a"], r["b"]) or 1
        better = r.get("better", "up")
        a_wins = r["a"] >= r["b"] if better == "up" else r["a"] <= r["b"]
        tie = r["a"] == r["b"]
        wa, wb = r["a"] / top * bw, r["b"] / top * bw
        ca = "f-c1" if a_wins or tie else "f-base"
        cb = "f-c2" if not a_wins or tie else "f-base"
        body += text(mid, y + 16, r["label"], 13, "t-ink", "middle", 600)
        body += f'<rect x="{mid - cw / 2 - wa:.1f}" y="{y}" width="{max(wa, 1.5):.1f}" height="22" rx="3" class="{ca}"/>'
        body += f'<rect x="{mid + cw / 2:.1f}" y="{y}" width="{max(wb, 1.5):.1f}" height="22" rx="3" class="{cb}"/>'
        body += text(mid - cw / 2 - wa - 6, y + 16, fmt(r["a"], unit), 13, "t-ink", "end", 700 if a_wins else None)
        body += text(mid + cw / 2 + wb + 6, y + 16, fmt(r["b"], unit), 13, "t-ink", "start", 700 if not a_wins else None)
        table.append((r["label"], fmt(r["a"], unit), fmt(r["b"], unit)))
    h = 26 + len(rows_) * rh
    body += text(mid, h + 6, "Brighter bar = better on that measure. Each row has its own scale.", 11, "t-muted", "middle")
    alt = "; ".join(f"{t[0]}: {a_lab} {t[1]}, {b_lab} {t[2]}" for t in table[1:])
    return svg(W, h + 12, body, alt), alt, table


def b_stack(b, W, ctx, where):
    names = b["parts"]
    rows_ = b["rows"]
    lw = min(W * 0.28, max(tw(r["label"], 14) for r in rows_) + 14) if len(rows_) > 1 or rows_[0].get("label") else 0
    bw = W - lw
    rh = 44
    body = ""
    # Legend once, on top, in the same order as the segments.
    x = lw
    for k, n in enumerate(names):
        body += f'<rect x="{x:.1f}" y="2" width="12" height="12" rx="2" class="f-{CATS[k % 5]}"/>' + text(x + 17, 13, n, 12, "t-ink")
        x += tw(n, 12) + 36
    table = [("",) + tuple(names)]
    for i, r in enumerate(rows_):
        y = 26 + i * rh
        tot = sum(r["values"]) or 1
        body += text(0, y + 20, r.get("label", ""), 14, "t-ink", weight=600)
        x = lw
        for k, v in enumerate(r["values"]):
            w = v / tot * bw
            body += f'<rect x="{x:.1f}" y="{y}" width="{max(w - 2, 0):.1f}" height="30" class="f-{CATS[k % 5]}"/>'
            lab = pct(v / tot)
            if w > tw(lab, 13) + 10:
                body += text(x + w / 2, y + 20, lab, 13, "t-bg", "middle", 700)
            x += w
        table.append((r.get("label", ""),) + tuple(pct(v / tot) for v in r["values"]))
    h = 26 + len(rows_) * rh
    alt = "; ".join(f"{t[0]}: " + ", ".join(f"{n} {p}" for n, p in zip(names, t[1:])) for t in table[1:])
    return svg(W, h, body, alt), alt, table


def b_heatgrid(b, W, ctx, where):
    rows_, cols, vals = b["rows"], b["cols"], b["values"]
    lw = min(W * 0.3, max(tw(r, 13) for r in rows_) + 12)
    cw = (W - lw) / len(cols)
    ch = min(34, max(18, cw * 0.8))
    body = ""
    for j, c in enumerate(cols):
        body += text(lw + j * cw + cw / 2, 12, c, 11, "t-muted", "middle")
    numeric = [v for row in vals for v in row if isinstance(v, (int, float))]
    mx = max(numeric) if numeric else 1
    for i, r in enumerate(rows_):
        y = 20 + i * (ch + 3)
        body += text(0, y + ch * 0.65, r, 13, "t-ink", weight=600)
        for j, v in enumerate(vals[i]):
            x = lw + j * cw
            if v in STATUS_ICON:
                body += f'<rect x="{x + 1:.1f}" y="{y}" width="{cw - 2:.1f}" height="{ch:.1f}" rx="3" class="f-{v}"/>'
                s = min(ch, cw) * 0.6
                body += use(STATUS_ICON[v], x + cw / 2 - s / 2, y + ch / 2 - s / 2, s, "f-bg")
                ctx.icons.add(STATUS_ICON[v])
            elif isinstance(v, (int, float)):
                body += f'<rect x="{x + 1:.1f}" y="{y}" width="{cw - 2:.1f}" height="{ch:.1f}" rx="3" class="f-accent" opacity="{0.1 + 0.9 * v / mx:.2f}"/>'
            else:
                body += f'<rect x="{x + 1:.1f}" y="{y}" width="{cw - 2:.1f}" height="{ch:.1f}" rx="3" class="f-faint"/>'
    h = 20 + len(rows_) * (ch + 3)
    alt = f"Grid of {len(rows_)} rows by {len(cols)} columns"
    table = [("",) + tuple(cols)] + [(r,) + tuple((STATUS_WORD[v] if v in STATUS_WORD else "–" if v is None else fmt(v)) for v in vals[i]) for i, r in enumerate(rows_)]
    return svg(W, h, body, alt), alt, table


def b_callout(b, W, ctx, where):
    budget(ctx, "callout", b["text"], where)
    tone = b.get("tone", "accent")
    ic = ctx.icon(b.get("icon", "info"), where)
    big = f'<span class="callout-big t-{tone}">{esc(b["big"])}</span>' if b.get("big") else ""
    inner = (f'<div class="callout b-{tone}"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#i-{ic}" class="f-{tone}"/></svg>'
             f'<div>{big}<span class="callout-text">{esc(b["text"])}</span></div></div>')
    return inner, b["text"], []


# ---------- information blocks: structure, not quantity ----------

def wrap(s, n):
    """Split text into lines of at most n characters, at spaces."""
    out, line = [], ""
    for w in str(s).split():
        if line and len(line) + 1 + len(w) > n:
            out.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    return out + ([line] if line else [])


def color_of(item, default="accent"):
    c = item.get("color", default)
    return c if c in ("accent", "base", "good", "watch", "act", "ink", *CATS) else default


def _hatch(ctx):
    pid = ctx.uid("hatch")
    return pid, (f'<defs><pattern id="{pid}" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                 f'<line x1="0" y1="0" x2="0" y2="8" class="s-watch" stroke-opacity=".45" stroke-width="2"/></pattern></defs>')


def _item_key(i):
    return str(i.get("id") or i.get("badge") or i.get("label"))


def _dead(i):
    return i.get("dead") or i.get("value") == 0


TILE_H = 52


def _tile_h(item, kids):
    h = TILE_H
    if kids:
        h = 46 + sum(_tile_h(k, []) + 8 for k in kids) + 4
    if item.get("note"):
        h += 16 * len(wrap(item["note"], 40)) + 4
    return h


def _tile(x, y, w, item, kids, ctx, where, unit):
    """One rule/item as a box: badge, label, detail, value; children nested inside."""
    h = _tile_h(item, kids)
    c, dead = color_of(item), _dead(item)
    dash = ' stroke-dasharray="5 4"' if dead else ""
    s = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" class="f-{c} o-{"watch" if dead else c}" '
         f'fill-opacity="{.08 if dead else .2}" stroke-width="{2 if dead else 1.5}"{dash}/>')
    lx = x + 12
    if item.get("badge") is not None:
        s += f'<circle cx="{x + 17:.1f}" cy="{y + 17:.1f}" r="11" class="f-{"watch" if dead else c}"/>'
        s += text(x + 17, y + 21, item["badge"], 11, "t-bg", "middle", 700)
        lx = x + 34
    if tw(item["label"], 12) + (lx - x) + 8 > w:
        ctx.warn(f"{where}: '{item['label']}' is too long for its box; shorten it or give the block more room")
    s += text(lx, y + 22, item["label"], 12, "t-ink", weight=600)
    if item.get("detail"):
        s += text(x + 12, y + 42, item["detail"], 12, "t-muted" if dead else f"t-{c}")
    if "value" in item or dead:
        v = ("⚠ " + (fmt(item["value"], unit) if "value" in item else item.get("dead_label", "unused"))) if dead else fmt(item["value"], unit)
        s += text(x + w - 10, y + 42, v, 13, "t-watch" if dead else "t-ink", "end", 700)
    ky = y + 46
    for k in kids:
        s += _tile(x + 10, ky, w - 20, k, [], ctx, where, unit)[0]
        ky += _tile_h(k, []) + 8
    if item.get("note"):
        for li, line in enumerate(wrap(item["note"], 40)):
            s += text(x + w / 2, y + h - 8 - 16 * (len(wrap(item["note"], 40)) - 1 - li), line, 11, "t-muted", "middle")
    return s, h


def _corner(x, y, side_label, anchor):
    return text(x, y, side_label.upper(), 11, "t-muted", anchor, 700, ' letter-spacing=".08em"')


def _rest_label(x, y, r, unit):
    """A catch-all's label at the bottom of the side it covers."""
    s, lx = "", x
    c = color_of(r, "base")
    if r.get("badge") is not None:
        s += f'<circle cx="{x + 11:.1f}" cy="{y - 4:.1f}" r="11" class="f-{c}"/>' + text(x + 11, y, r["badge"], 11, "t-bg", "middle", 700)
        lx = x + 28
    s += text(lx, y - 8, r["label"], 12, "t-ink", weight=600)
    det = " · ".join(str(p) for p in (r.get("detail"), fmt(r["value"], unit) if "value" in r else None) if p)
    if det:
        s += text(lx, y + 8, det, 12, f"t-{c}")
    return s


def b_regions(b, W, ctx, where):
    """What covers what: each area (an account, a channel, a team) holds the items that apply to it,
    placed on the side they apply to, nested inside the item they sit within, with catch-alls and gaps shown."""
    unit = b.get("unit", "")
    gap_label = b.get("gap_label", "Not covered")
    areas = b["areas"]
    hatch_id, defs = _hatch(ctx)
    body, rows, alt = defs, [], []
    narrow = W < 600

    def split_items(a):
        items = a.get("items", [])
        keys = {_item_key(i) for i in items}
        for i in items:
            if i.get("inside") and str(i["inside"]) not in keys:
                ctx.warn(f"{where}: '{i['label']}' is inside '{i['inside']}', which isn't an item in this area")
        kids = {}
        for i in items:
            if i.get("inside"):
                kids.setdefault(str(i["inside"]), []).append(i)
        return [i for i in items if not i.get("inside") or str(i["inside"]) not in keys], kids

    def lane_of(a, i):
        if not a.get("split"):
            return 0
        sd = i.get("side", 0)
        return "both" if sd == "both" else int(sd)

    for a in areas:
        for i in a.get("items", []):
            rows.append((str(i.get("badge", "")), i["label"], i.get("detail", ""), a["label"],
                         fmt(i["value"], unit) if "value" in i else ""))
        alt.append(f"{a['label']}: " + "; ".join(i["label"] for i in a.get("items", [])))

    if narrow:  # phones: each area as a list, side by side becomes one after another
        y = 0
        for a in areas:
            top, kids = split_items(a)
            body += text(0, y + 16, a["label"], 15, "t-ink", weight=700)
            if a.get("note"):
                body += text(tw(a["label"], 15) * 1.08 + 10, y + 16, a["note"], 13, "t-muted")
            y += 30
            sides = list(range(len(a["split"]))) if a.get("split") else [0]
            if a.get("split") and any(i.get("side") == "both" for i in top):
                sides.insert(1, "both")
            rests = {str(r.get("side", "all")): r for r in a.get("rest", [])}
            for sd in sides:
                if a.get("split"):
                    lab = b.get("both_label", "Both") if sd == "both" else a["split"][sd]
                    body += _corner(0, y + 12, lab, "start")
                    y += 20
                for i in [i for i in top if lane_of(a, i) == sd]:
                    s, h = _tile(0, y, W, i, kids.get(_item_key(i), []), ctx, where, unit)
                    body += s
                    y += h + 8
                if sd == "both":
                    continue
                r = rests.get(str(sd)) or (rests.get("all") if sd == sides[-1] else None)
                if r:
                    body += _rest_label(0, y + 18, r, unit)
                    y += 38
                elif not rests.get("all"):
                    body += (f'<rect x="0" y="{y}" width="{W}" height="34" rx="8" fill="url(#{hatch_id})" class="o-watch" stroke-opacity=".5"/>'
                             + text(12, y + 22, gap_label, 12, "t-watch", weight=700))
                    y += 42
                y += 6
            y += 14
        return svg(W, y, body, ". ".join(alt)), ". ".join(alt), [("", "#", "Item", "Detail", "Area", "Value")] + rows

    def n_lanes(a):
        if not a.get("split"):
            return 1
        return len(a["split"]) + (1 if any(i.get("side") == "both" for i in a.get("items", [])) else 0)

    total = sum(n_lanes(a) for a in areas)
    gap = 28
    avail = W - gap * (len(areas) - 1)
    # Heights first, so every area is drawn to the tallest.
    plans, H = [], 0
    x = 0
    for a in areas:
        A = avail * n_lanes(a) / total
        top, kids = split_items(a)
        lanes = {}
        for i in top:
            lanes.setdefault(lane_of(a, i), []).append(i)
        hmax = max([sum(_tile_h(i, kids.get(_item_key(i), [])) + 12 for i in v) for v in lanes.values()] or [0])
        H = max(H, 36 + hmax + 62)
        plans.append((a, x, A, top, kids, lanes))
        x += A + gap
    Y = 26
    for a, x, A, top, kids, lanes in plans:
        body += text(x, 16, a["label"], 15, "t-ink", weight=700)
        if a.get("note"):
            body += text(x + tw(a["label"], 15) * 1.08 + 10, 16, a["note"], 13, "t-muted")
        rests = {str(r.get("side", "all")): r for r in a.get("rest", [])}
        sides = a.get("split") or [None]
        sw = A / len(sides)
        for si in range(len(sides)):
            r = rests.get(str(si)) or rests.get("all")
            fill = f'class="f-{color_of(r, "base")}" fill-opacity=".1"' if r else f'fill="url(#{hatch_id})"'
            body += f'<rect x="{x + si * sw:.1f}" y="{Y}" width="{sw:.1f}" height="{H}" rx="10" {fill} stroke="var(--line)"/>'
            if a.get("split"):
                body += _corner(x + si * sw + (12 if si == 0 else sw - 12), Y + 22, sides[si], "start" if si == 0 else "end")
            if not r:
                body += text(x + si * sw + sw / 2, Y + H - 34, gap_label, 12, "t-watch", "middle", 700)
                if b.get("gap_detail"):
                    body += text(x + si * sw + sw / 2, Y + H - 16, b["gap_detail"], 12, "t-watch", "middle")
            elif str(si) in rests or len(sides) == 1:
                body += _rest_label(x + si * sw + 12, Y + H - 24, r, unit)
        if "all" in rests and len(sides) > 1:
            body += _rest_label(x + 12, Y + H - 24, rests["all"], unit)
        nl = n_lanes(a)
        lw = A / nl
        for lane, items in lanes.items():
            if lane == "both":
                lx, w = x + A / 2 - (lw - 8) / 2, lw - 8
            else:
                li = lane if lane == 0 else nl - 1
                lx, w = x + li * lw + (12 if li == 0 else 6), lw - 18
            yy = Y + 36
            for i in items:
                s, h = _tile(lx, yy, w, i, kids.get(_item_key(i), []), ctx, where, unit)
                body += s
                yy += h + 12
    return svg(W, Y + H + 2, body, ". ".join(alt)), ". ".join(alt), [("", "#", "Item", "Detail", "Area", "Value")] + rows


def b_track(b, W, ctx, where):
    """Checked in order, first match wins: one example walks the stops until one takes it."""
    stops, item, res = b["stops"], b.get("item", {}), b.get("result")
    hit = next((i for i, s in enumerate(stops) if s.get("state") == "hit"), None)
    body = ""
    STATE = {"miss": "✗ no match", "hit": "✓ match"}

    def stop(cx, cy, s, i):
        st = s.get("state") or ("after" if hit is not None and i > hit else "")
        lab = str(s["label"])
        if st == "hit":
            return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="21" class="f-good"/>' + text(cx, cy + 5, lab, 14, "t-bg", "middle", 700), "t-good")
        if st == "miss":
            return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="17" class="f-bg o-base" stroke-width="2"/>' + text(cx, cy + 5, lab, 13, "t-muted", "middle", 700), "t-muted")
        if st == "skip":
            return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="17" class="f-bg o-accent" stroke-width="2" stroke-dasharray="4 3"/>' + text(cx, cy + 5, lab, 13, "t-accent", "middle", 700), "t-accent")
        return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="15" class="f-bg o-faint" stroke-width="2"/>' + text(cx, cy + 5, lab, 12, "t-muted", "middle"), "t-muted")

    card_lines = [x for x in (item.get("label"), item.get("text"), item.get("detail")) if x]
    if W >= 600:
        cw = min(220, max([tw(l, 12) for l in card_lines] + [120]) + 28)
        ch = 18 + 20 * len(card_lines)
        y = 26 + ch / 2
        body += f'<rect x="0" y="26" width="{cw:.1f}" height="{ch}" rx="10" class="f-bg o-ink" stroke-opacity=".5"/>'
        for li, l in enumerate(card_lines):
            body += text(14, 26 + 24 + 20 * li, l, 11 if li == 0 else 12, "t-muted" if li != 1 else "t-ink", weight=700 if li < 2 else None)
        x0 = cw + 50
        dx = (W - x0 - 30) / max(1, len(stops) - 1)
        end = x0 + (hit if hit is not None else len(stops) - 1) * dx
        body += f'<line x1="{cw:.1f}" x2="{end:.1f}" y1="{y}" y2="{y}" class="s-ink" stroke-width="3"/>'
        if hit is not None and hit < len(stops) - 1:
            body += f'<line x1="{end:.1f}" x2="{x0 + (len(stops) - 1) * dx:.1f}" y1="{y}" y2="{y}" class="s-grid" stroke-width="3" stroke-dasharray="2 6"/>'
        for i, s in enumerate(stops):
            cx = x0 + i * dx
            mark, cls = stop(cx, y, s, i)
            body += mark
            words_ = s.get("text") or STATE.get(s.get("state"), "")
            if s.get("state") == "hit":
                body += text(cx, y - 30, words_, 12, cls, "middle", 700)
            elif words_:
                lines = wrap(words_, max(8, int(dx / 6.6)))
                if len(lines) > 3:
                    ctx.warn(f"{where}: stop {s['label']}'s text takes {len(lines)} lines; keep it to a few words")
                for li, l in enumerate(lines):
                    if s.get("state") == "skip":  # above the dot, growing upwards
                        ly = y - 28 - 15 * (len(lines) - 1 - li)
                    else:
                        ly = y + 36 + 15 * li
                    body += text(cx, ly, l, 11, cls, "middle")
        h = y + 60
        if res and hit is not None:
            rx = end + 30
            rw = min(W - rx, tw(res["label"], 13) + 28)
            c = color_of(res)
            body += f'<path d="M{end:.1f} {y + 22} V {y + 75} H {rx:.1f}" fill="none" class="s-line-good" stroke-width="3"/>'
            body += f'<rect x="{rx:.1f}" y="{y + 55}" width="{rw:.1f}" height="40" rx="8" class="f-{c} o-{c}" fill-opacity=".2"/>'
            body += text(rx + 14, y + 80, res["label"], 13, "t-ink", weight=600)
            h = y + 104
    else:  # phones: the track runs down the page
        y = 0
        for li, l in enumerate(card_lines):
            body += text(0, y + 16 + 20 * li, l, 11 if li == 0 else 13, "t-muted" if li != 1 else "t-ink", weight=700 if li < 2 else None)
        y += 20 * len(card_lines) + 24
        x = 22
        rh = 48
        last = (hit if hit is not None else len(stops) - 1)
        body += f'<line x1="{x}" x2="{x}" y1="{y - 14}" y2="{y + last * rh}" class="s-ink" stroke-width="3"/>'
        if hit is not None and hit < len(stops) - 1:
            body += f'<line x1="{x}" x2="{x}" y1="{y + hit * rh}" y2="{y + (len(stops) - 1) * rh}" class="s-grid" stroke-width="3" stroke-dasharray="2 6"/>'
        for i, s in enumerate(stops):
            cy = y + i * rh
            mark, cls = stop(x, cy, s, i)
            body += mark
            words_ = s.get("text") or STATE.get(s.get("state"), "")
            if words_:
                body += text(x + 32, cy + 5, words_, 12, cls, weight=700 if s.get("state") == "hit" else None)
            if i == hit and res:
                c = color_of(res)
                lines = wrap(res["label"], int((W - 150) / 7))
                rx = x + 32 + tw(words_, 12) + 14
                body += f'<rect x="{rx:.1f}" y="{cy - 16}" width="{W - rx:.1f}" height="{14 + 17 * len(lines)}" rx="8" class="f-{c} o-{c}" fill-opacity=".2"/>'
                for k, l in enumerate(lines):
                    body += text(rx + 10, cy + 2 + 17 * k, l, 12, "t-ink", weight=600)
        h = y + (len(stops) - 1) * rh + 30
    alt = (f"{item.get('text', 'An example')} is checked against " + ", ".join(str(s["label"]) for s in stops)
           + (f"; {stops[hit]['label']} matches first" if hit is not None else "; nothing matches")
           + (f": {res['label']}" if res and hit is not None else ""))
    return svg(W, h, body, alt), alt, [("", "Stop", "Result")] + [(str(s["label"]), s.get("text") or STATE.get(s.get("state"), "not reached")) for s in stops]


def b_flowbands(b, W, ctx, where):
    """Where things go: bands from sources (left) to destinations (right), width = amount."""
    links = [l for l in b["links"] if l["value"] > 0]
    unit = b.get("unit", "")
    colors = b.get("colors", {})
    narrow = W < 600
    left = list(dict.fromkeys(l["from"] for l in links))
    right = b.get("order") or list(dict.fromkeys(l["to"] for l in links))
    lv = {n: sum(l["value"] for l in links if l["from"] == n) for n in left}
    rv = {n: sum(l["value"] for l in links if l["to"] == n) for n in right}
    total = sum(lv.values())
    H = b.get("height", 300 if not narrow else 260)
    lgap, rgap = 28, 16
    k = min((H - lgap * (len(left) - 1)) / total, (H - rgap * (len(right) - 1)) / total)
    lab = lambda n, v: f"{n}  {fmt(v, unit, total)}"
    lw = max(tw(lab(n, lv[n]), 13) for n in left) + 12
    notes = {} if narrow else b.get("notes", {})
    rw = max(tw(lab(n, rv[n]), 13) for n in right) + 14
    nw = max([tw(v, 12) for v in notes.values()] + [0])
    x1, x2 = lw, W - rw - (nw + 20 if nw else 0) - 14
    if x2 - x1 < 140:
        ctx.warn(f"{where}: labels leave too little room for the bands; shorten node names")
    def col(n, side):
        return color_of({"color": colors.get(n, "base" if side == "from" else "accent")})
    body, ly, ry = "", {}, {}
    y = 0
    for n in left:
        ly[n] = y
        body += f'<rect x="{x1:.1f}" y="{y:.1f}" width="12" height="{lv[n] * k:.1f}" rx="3" class="f-{col(n, "from")}"/>'
        body += text(x1 - 8, y + lv[n] * k / 2 + 5, lab(n, lv[n]), 13, "t-ink", "end", 600)
        y += lv[n] * k + lgap
    y = 0
    for n in right:
        ry[n] = y
        c = col(n, "to")
        body += f'<rect x="{x2:.1f}" y="{y:.1f}" width="12" height="{rv[n] * k:.1f}" rx="3" class="f-{c}"/>'
        body += text(x2 + 22, y + rv[n] * k / 2 + 5, lab(n, rv[n]), 13, f"t-{c}", weight=600)
        if n in notes:
            body += text(x2 + 22 + rw, y + rv[n] * k / 2 + 5, notes[n], 12, "t-muted")
        y += rv[n] * k + rgap
    by_color = b.get("color_by", "to")
    lo, ro = dict(ly), dict(ry)
    order_l = sorted(links, key=lambda l: (left.index(l["from"]), right.index(l["to"])))
    starts = {}
    for l in order_l:
        starts[id(l)] = lo[l["from"]]
        lo[l["from"]] += l["value"] * k
    bands = ""
    for l in sorted(links, key=lambda l: (right.index(l["to"]), left.index(l["from"]))):
        h = l["value"] * k
        ya, yb = starts[id(l)], ro[l["to"]]
        ro[l["to"]] += h
        xa, xb, m = x1 + 12, x2, (x1 + 12 + x2) / 2
        c = col(l["to"], "to") if by_color == "to" else col(l["from"], "from")
        bands += (f'<path d="M{xa:.1f} {ya:.1f} C {m:.1f} {ya:.1f}, {m:.1f} {yb:.1f}, {xb:.1f} {yb:.1f} '
                  f'L {xb:.1f} {yb + h:.1f} C {m:.1f} {yb + h:.1f}, {m:.1f} {ya + h:.1f}, {xa:.1f} {ya + h:.1f} Z" class="f-{c}" fill-opacity=".35"/>')
    height = max(ly[left[-1]] + lv[left[-1]] * k, ry[right[-1]] + rv[right[-1]] * k) + 4
    alt = "; ".join(f"{l['from']} to {l['to']}: {fmt(l['value'], unit)}" for l in links)
    return svg(W, height, bands + body, alt), alt, [("", "From", "To", "Amount")] + [(l["from"], l["to"], fmt(l["value"], unit)) for l in links]


MATCH = {"contains": ("…{}…", "contains"), "starts": ("{}…", "starts with"), "ends": ("…{}", "ends with"),
         "equals": ("{}", "is exactly"), "any": ("anything", "catch-all")}


def _cond(v):
    if isinstance(v, dict) and "implied" in v:
        return f'<span class="implied" title="true here because earlier rules caught the rest">{esc(v["implied"])}</span>', "implied"
    if isinstance(v, dict):
        kind = next((k for k in MATCH if k in v), None)
        if kind:
            return f'<span class="pat {kind}">{esc(MATCH[kind][0].format(v[kind]) if kind != "any" else "anything")}</span>', kind
    return esc(v if v is not None else ""), None


def b_decision_table(b, W, ctx, where):
    """Conditions → outcome, one column per condition: the working list of rules, scannable."""
    cols = b["columns"]
    unit = b.get("unit", "")
    groups = b.get("groups") or [{"label": None, "rows": b["rows"]}]
    allv = [r["value"] for g in groups for r in g["rows"] if isinstance(r.get("value"), (int, float))]
    top = max(allv) if allv else 0
    kinds, outs = set(), {}
    head = "<th>#</th>" + "".join(f"<th>{esc(c)}</th>" for c in cols) + f'<th class="to"></th><th>{esc(b.get("outcome", "Then"))}</th>'
    if allv or any(r.get("flag") for g in groups for r in g["rows"]):
        head += f"<th>{esc(b.get('measure', ''))}</th>"
    body = ""
    for g in groups:
        if g.get("label"):
            body += f'<tr class="grp"><td colspan="{len(cols) + 4}">{esc(g["label"])}' + (f' <span>{esc(g["note"])}</span>' if g.get("note") else "") + "</td></tr>"
        for r in g["rows"]:
            if len(r["when"]) != len(cols):
                ctx.warn(f"{where}: row {r.get('id', '?')} has {len(r['when'])} conditions for {len(cols)} columns")
            th = r["then"]
            c = color_of(th)
            outs[th.get("label")] = c
            dead = r.get("flag") or r.get("value") == 0
            cells = ""
            for v in r["when"]:
                h, kd = _cond(v)
                kinds.add(kd)
                cells += f"<td>{h}</td>"
            measure = ""
            if allv or r.get("flag"):
                if dead:
                    measure = f'<td class="use"><b class="t-flag">⚠ {esc(r.get("flag") or fmt(0, unit))}</b></td>'
                elif isinstance(r.get("value"), (int, float)):
                    measure = f'<td class="use"><i style="width:{r["value"] / top * 80:.0f}px"></i><b>{fmt(r["value"], unit, top)}</b></td>'
                else:
                    measure = "<td></td>"
            idc = f'<span class="pri" style="background:var(--{"watch" if dead else c})">{esc(r.get("id", ""))}</span>'
            body += (f'<tr class="{"dead" if dead else ""}"><td>{idc}</td>{cells}<td class="to">→</td>'
                     f'<td><span class="out" style="--c:var(--{c})">{esc(th.get("label", ""))}</span> {esc(th.get("detail", ""))}</td>{measure}</tr>')
    implied_key = ""
    if "implied" in kinds:
        kinds.discard("implied")
        implied_key = '<span><span class="implied">grey italic</span> true by order: earlier rules took the rest</span>'
    key = implied_key + "".join(f'<span><span class="pat {k}">{esc(MATCH[k][0].format("text") if k != "any" else "anything")}</span> {MATCH[k][1]}</span>'
                  for k in MATCH if k in kinds)
    key += "".join(f'<span><i class="sw" style="background:var(--{c})"></i>{esc(o)}</span>' for o, c in outs.items() if o)
    html_ = f'<div class="dt-wrap"><table class="dt"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div><div class="key">{key}</div>'
    n = sum(len(g["rows"]) for g in groups)
    return html_, f"{n} rules: " + "; ".join(f"{r.get('id', '')} → {r['then'].get('label', '')}" for g in groups for r in g["rows"]), []


RENDER = {"hero": b_hero, "waffle": b_waffle, "icon_array": b_icon_array, "pictogram": b_pictogram,
          "bars": b_bars, "trend": b_trend, "slope": b_slope, "scale": b_scale, "progress": b_progress,
          "flow": b_flow, "timeline": b_timeline, "versus": b_versus, "stack": b_stack,
          "heatgrid": b_heatgrid, "callout": b_callout,
          "regions": b_regions, "track": b_track, "flowbands": b_flowbands, "decision_table": b_decision_table}


def default_span(b):
    return {"hero": "third", "callout": "full", "waffle": "half", "icon_array": "half",
            "scale": "half"}.get(b["type"], "full")


def render_block(b, ctx, where):
    t = b.get("type")
    if t not in RENDER:
        raise SystemExit(f"{where}: unknown block type '{t}'. Known: {', '.join(RENDER)}")
    span = b.get("span") or default_span(b)
    b["_span"] = span
    budget(ctx, "block_title", b.get("title"), where)
    budget(ctx, "note", b.get("note"), where)
    try:
        inner, alt, table = RENDER[t](b, WIDTH[span], ctx, where)
        if span == "full" and t not in ("callout", "hero", "decision_table"):
            # Phones get the picture redrawn for a narrow width, not the poster shrunk until its text is unreadable.
            narrow, _, _ = RENDER[t](dict(b, _span="half"), WIDTH["half"], ctx, where)
            inner = f'<div class="wide">{inner}</div><div class="narrow">{narrow}</div>'
    except KeyError as e:
        raise SystemExit(f"{where}: {t} block is missing field {e}. See references/blocks.md.")
    out = [f'<figure class="card span-{span} k-{t}">']
    if b.get("title"):
        out.append(f'<h3>{esc(b["title"])}</h3>')
    out.append(inner)
    if b.get("note"):
        out.append(f'<p class="note">{esc(b["note"])}</p>')
    if table and t not in ("callout", "decision_table"):
        out.append(table_html(table))
    out.append("</figure>")
    return "".join(out)


def table_html(rows):
    head = rows[0] if rows and rows[0] and rows[0][0] == "" else None
    body = rows[1:] if head else rows
    h = ""
    if head:
        h = "<thead><tr>" + "".join(f"<th>{esc(c)}</th>" for c in head) + "</tr></thead>"
    b = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in body)
    return f'<details class="nums"><summary>Numbers</summary><table>{h}<tbody>{b}</tbody></table></details>'


CSS = """
:root{--bg:#f6f7f9;--card:#fff;--line:#e3e6ec;--ink:#1b2130;--muted:#5d6678;--faint:#e4e7ee;--base:#a7afbf;
--accent:#2457d6;--good:#1d7a45;--watch:#b45d09;--act:#c0262d;--c1:#2457d6;--c2:#0f8a7e;--c3:#d4870a;--c4:#8a3fd1;--c5:#d63f86;
font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg)}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#11141a;--card:#1a1e26;--line:#2a303c;--ink:#e8ebf1;--muted:#9aa3b4;--faint:#2c323e;--base:#5b6476;
--accent:#6b9bff;--good:#46c07a;--watch:#f0a040;--act:#ff6b6b;--c1:#6b9bff;--c2:#35c4b4;--c3:#f0b040;--c4:#b98bff;--c5:#ff7fb6}}
:root[data-theme=dark]{--bg:#11141a;--card:#1a1e26;--line:#2a303c;--ink:#e8ebf1;--muted:#9aa3b4;--faint:#2c323e;--base:#5b6476;
--accent:#6b9bff;--good:#46c07a;--watch:#f0a040;--act:#ff6b6b;--c1:#6b9bff;--c2:#35c4b4;--c3:#f0b040;--c4:#b98bff;--c5:#ff7fb6}
*{box-sizing:border-box}body{margin:0;background:var(--bg)}
main{max-width:1080px;margin:0 auto;padding:36px 20px 48px;font-variant-numeric:tabular-nums}
header{margin-bottom:22px}.kicker{font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin:0 0 8px}
h1{font-size:clamp(26px,3.6vw,40px);line-height:1.12;margin:0 0 10px;font-weight:780;letter-spacing:-.01em;max-width:24ch}
.sub{font-size:17px;color:var(--muted);margin:0;max-width:62ch;line-height:1.45}
section{margin-top:26px}section>h2{display:flex;align-items:center;gap:12px;font-size:20px;margin:0 0 12px;font-weight:720}
section>h2 .n{flex:none;width:30px;height:30px;border-radius:50%;background:var(--ink);color:var(--bg);font-size:15px;display:grid;place-items:center}
.grid{display:grid;grid-template-columns:repeat(6,1fr);gap:20px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;margin:0;break-inside:avoid;min-width:0}
.span-full{grid-column:span 6}.span-half{grid-column:span 3}.span-third{grid-column:span 2}
@media (max-width:760px){.span-half,.span-third{grid-column:span 6}main{padding:24px 12px 40px}.card{padding:14px}header{padding-right:84px}}
.narrow{display:none}@media (max-width:640px){.wide{display:none}.narrow{display:block}}
.card h3{font-size:15px;margin:0 0 12px;font-weight:700;color:var(--ink)}
.viz{display:block;width:100%;height:auto;overflow:visible}
.note{margin:12px 0 0;font-size:14px;color:var(--muted);border-left:3px solid var(--accent);padding-left:10px;line-height:1.4}
.hero{display:flex;align-items:center;gap:12px;flex-wrap:wrap}.hero-icon{width:40px;height:40px}
.hero-unit{font-size:20px;font-weight:650;color:var(--muted);margin-left:6px;letter-spacing:0}.hero-num{font-size:44px;font-weight:800;letter-spacing:-.02em;line-height:1}.hero-label{font-size:15px;color:var(--muted);flex-basis:100%}
.chip{display:inline-block;margin:10px 0 8px;padding:4px 10px;border-radius:999px;font-size:13px;font-weight:700}
.chip-word{font-weight:600;opacity:.85;margin-left:4px}
.chip.s-good{color:var(--good);background:color-mix(in srgb,var(--good) 14%,transparent)}
.chip.s-watch{color:var(--watch);background:color-mix(in srgb,var(--watch) 16%,transparent)}
.chip.s-act{color:var(--act);background:color-mix(in srgb,var(--act) 14%,transparent)}
.callout{display:flex;gap:14px;align-items:center}.callout svg{width:36px;height:36px;flex:none}
.callout-big{display:block;font-size:30px;font-weight:800;line-height:1.1}.callout-text{font-size:17px;line-height:1.4}
.k-callout{border-left:5px solid var(--accent)}.k-callout:has(.b-good){border-left-color:var(--good)}
.k-callout:has(.b-watch){border-left-color:var(--watch)}.k-callout:has(.b-act){border-left-color:var(--act)}
details.nums{margin-top:10px;font-size:12px;color:var(--muted)}details.nums summary{cursor:pointer;width:max-content}
details.nums table{border-collapse:collapse;margin-top:6px}details.nums td,details.nums th{padding:3px 10px 3px 0;text-align:left;border-bottom:1px solid var(--line)}
footer{margin-top:28px;font-size:12px;color:var(--muted);display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
.toggle{position:fixed;top:12px;right:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:6px 12px;font:inherit;font-size:12px;cursor:pointer}
@media print{.toggle,details.nums{display:none}:root{--bg:#fff}.card{border-color:#ccc}}
.f-accent{fill:var(--accent)}.f-base{fill:var(--base)}.f-faint{fill:var(--faint)}.f-good{fill:var(--good)}.f-watch{fill:var(--watch)}.f-act{fill:var(--act)}
.f-ink{fill:var(--ink)}.f-bg{fill:var(--card)}.f-c1{fill:var(--c1)}.f-c2{fill:var(--c2)}.f-c3{fill:var(--c3)}.f-c4{fill:var(--c4)}.f-c5{fill:var(--c5)}
.t-ink{fill:var(--ink)}.t-muted{fill:var(--muted)}.t-accent{fill:var(--accent)}.t-good{fill:var(--good)}.t-watch{fill:var(--watch)}.t-act{fill:var(--act)}.t-bg{fill:var(--card)}
.t-base{fill:var(--muted)}.t-c1{fill:var(--c1)}.t-c2{fill:var(--c2)}.t-c3{fill:var(--c3)}.t-c4{fill:var(--c4)}.t-c5{fill:var(--c5)}
.halo{stroke:var(--card);stroke-width:4px;stroke-linejoin:round}
.s-grid{stroke:var(--line);stroke-width:1}.s-watch{stroke:var(--watch)}.s-ink{stroke:var(--ink)}.s-base{stroke:var(--base)}
[class*=s-line-]{stroke-linecap:round;stroke-linejoin:round}.w-hi{stroke-width:3.5}.w-lo{stroke-width:2}
.s-line-accent{stroke:var(--accent)}.s-line-base{stroke:var(--base)}.s-line-good{stroke:var(--good)}.s-line-act{stroke:var(--act)}.s-line-watch{stroke:var(--watch)}
.o-accent{stroke:var(--accent)}.o-base{stroke:var(--base)}.o-good{stroke:var(--good)}.o-watch{stroke:var(--watch)}.o-act{stroke:var(--act)}.o-ink{stroke:var(--ink)}.o-faint{stroke:var(--faint)}
.o-c1{stroke:var(--c1)}.o-c2{stroke:var(--c2)}.o-c3{stroke:var(--c3)}.o-c4{stroke:var(--c4)}.o-c5{stroke:var(--c5)}
.dt-wrap{overflow-x:auto}table.dt{width:100%;border-collapse:collapse;font-size:13px}.dt th{text-align:left;color:var(--muted);font-weight:500;font-size:11px;padding:6px 8px;border-bottom:1px solid var(--line)}
.dt td{padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:middle}.dt tr.grp td{padding-top:16px;font-weight:700;border-bottom:0}.dt tr.grp span{color:var(--muted);font-weight:400;margin-left:6px}
.dt .pri{display:inline-grid;place-items:center;min-width:28px;height:22px;padding:0 6px;border-radius:11px;color:var(--card);font-weight:700;font-size:12px}
.pat{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;background:color-mix(in srgb,var(--faint) 60%,transparent);border:1px solid var(--line);border-radius:6px;padding:2px 8px;white-space:nowrap}
.pat.any{color:var(--muted);font-style:italic;font-family:inherit}.dt .to{color:var(--muted)}
.dt .out{display:inline-block;border-left:4px solid var(--c);padding-left:6px;font-weight:700;color:var(--c);margin-right:4px}
.dt .use{white-space:nowrap}.dt .use i{display:inline-block;height:8px;border-radius:4px;background:var(--accent);margin-right:8px;vertical-align:middle}
.t-flag{color:var(--watch)}.implied{color:var(--muted);font-style:italic}.dt tr.dead{background:color-mix(in srgb,var(--watch) 8%,transparent)}
.key{display:flex;flex-wrap:wrap;gap:16px;margin-top:12px;color:var(--muted);font-size:12px;align-items:center}.key .pat{margin-right:4px}.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px}
@media (max-width:640px){.dt .to{display:none}.dt td,.dt th{padding:6px 4px}.pat,.dt .use{white-space:normal}}
.s-line-c1{stroke:var(--c1)}.s-line-c2{stroke:var(--c2)}.s-line-c3{stroke:var(--c3)}.s-line-c4{stroke:var(--c4)}.s-line-c5{stroke:var(--c5)}
"""

TOGGLE_JS = """<script>(function(){var b=document.querySelector('.toggle'),r=document.documentElement;
b.onclick=function(){var d=r.dataset.theme||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
r.dataset.theme=d==='dark'?'light':'dark';};})();</script>"""


def check_rows(blocks, ctx, where):
    """Warn when a grid row is left part-empty: a gap reads as missing content."""
    used, row = 0, 1
    for b in blocks:
        n = SPAN_COLS[b["_span"]]
        if used + n > 6:
            ctx.warn(f"{where}: row {row} is only {used}/6 full; set spans so each row fills (3 thirds, 2 halves, or 1 full).")
            used, row = 0, row + 1
        used += n
        if used == 6:
            used, row = 0, row + 1
    if used:
        ctx.warn(f"{where}: last row is only {used}/6 full; set spans so each row fills (3 thirds, 2 halves, or 1 full).")


def build(spec, theme=None):
    ctx = Ctx()
    title = spec.get("title")
    if not title:
        raise SystemExit("spec needs a 'title': the takeaway as a sentence, e.g. 'Returns fell 18% after the policy change'.")
    budget(ctx, "title", title, "title")
    budget(ctx, "subtitle", spec.get("subtitle"), "subtitle")
    if words(title) < 4:
        ctx.warn("title: looks like a label. State the takeaway as a sentence; readers remember the title's message.")
    sections = spec.get("sections") or [{"blocks": spec.get("blocks", [])}]
    parts = []
    numbered = len(sections) > 1 and spec.get("numbered", True)
    for si, sec in enumerate(sections):
        budget(ctx, "heading", sec.get("heading"), f"section {si + 1} heading")
        h = ""
        if sec.get("heading"):
            n = f'<span class="n">{si + 1}</span>' if numbered else ""
            h = f"<h2>{n}{esc(sec['heading'])}</h2>"
        blocks = "".join(render_block(b, ctx, f"section {si + 1} block {bi + 1} ({b.get('type')})")
                         for bi, b in enumerate(sec.get("blocks", [])))
        check_rows(sec.get("blocks", []), ctx, f"section {si + 1}")
        parts.append(f'<section>{h}<div class="grid">{blocks}</div></section>')
    joined = "".join(parts)
    if re.search(r'f-c3|var\(--c3\)', joined) and re.search(r'o-watch|t-flag|t-watch', joined):
        ctx.warn("page: category color c3 is amber, the same hue as the amber 'needs you' flags on this page. "
                 "Use another category color (or base) so a category isn't read as a warning.")
    kinds = {b.get("type") for s in sections for b in s.get("blocks", [])}
    if kinds and kinds <= {"hero", "callout"}:
        ctx.warn("page: only number tiles and callouts. Add at least one picture block (waffle, pictogram, trend, scale...).")
    foot = []
    if spec.get("source"):
        foot.append(f"<span>Source: {esc(spec['source'])}</span>")
    else:
        ctx.warn("page: no 'source'. Say where the data comes from and how fresh it is.")
    if spec.get("date"):
        foot.append(f"<span>Data as of {esc(spec['date'])}</span>")
    kicker = f'<p class="kicker">{esc(spec["kicker"])}</p>' if spec.get("kicker") else ""
    sub = f'<p class="sub">{esc(spec["subtitle"])}</p>' if spec.get("subtitle") else ""
    theme = theme or spec.get("theme")
    skin = house_style(spec, ctx)
    if skin:
        theme = None  # an app's own look is one look: no light/dark switch
    theme = f' data-theme="{theme}"' if theme in ("light", "dark") else ""
    page = f"""<!DOCTYPE html>
<html lang="en"{theme}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><style>{CSS}</style>{skin}</head><body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{symbol_defs(ctx.icons)}</defs></svg>
{"" if skin else '<button class="toggle" type="button" aria-label="Switch light or dark">◐ Theme</button>'}
<main><header>{kicker}<h1>{esc(title)}</h1>{sub}</header>{''.join(parts)}<footer>{''.join(foot)}</footer></main>
{"" if skin else TOGGLE_JS}</body></html>"""
    return page, list(dict.fromkeys(ctx.warnings))


PALETTE_KEYS = {"bg", "card", "line", "ink", "muted", "faint", "base", "accent", "good", "watch", "act",
                "c1", "c2", "c3", "c4", "c5"}


def house_style(spec, ctx):
    """An existing app's look: its colours mapped onto the page's variables, and its font."""
    pal, font = spec.get("palette") or {}, spec.get("font")
    if not pal and not font:
        return ""
    for k in sorted(set(pal) - PALETTE_KEYS):
        ctx.warn(f"palette: unknown key '{k}'. Known: {', '.join(sorted(PALETTE_KEYS))}")
    bg = pal.get("bg", "#ffffff").lstrip("#")
    dark = len(bg) == 6 and sum(int(bg[i:i + 2], 16) for i in (0, 2, 4)) < 3 * 128
    css = ";".join(f"--{k}:{esc(v)}" for k, v in pal.items() if k in PALETTE_KEYS)
    out = f"<style>:root:root:root{{{css};color-scheme:{'dark' if dark else 'light'}}}"
    if font:
        out += f"body,svg text{{font-family:{esc(font)},system-ui,sans-serif}}"
    out += "</style>"
    if spec.get("font_url"):
        out = f'<link href="{esc(spec["font_url"])}" rel="stylesheet">' + out
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("spec", help="JSON spec file, or - for stdin")
    ap.add_argument("-o", "--out", help="output HTML (default: spec name with .html)")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any word budget or rule warning fires")
    ap.add_argument("--theme", choices=["light", "dark"], help="force a theme (for screenshots); default follows the viewer")
    a = ap.parse_args(argv)
    raw = sys.stdin.read() if a.spec == "-" else Path(a.spec).read_text()
    page, warnings = build(json.loads(raw), a.theme)
    out = Path(a.out) if a.out else Path(a.spec).with_suffix(".html")
    out.write_text(page)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    print(f"wrote {out} ({len(warnings)} warning{'s' if len(warnings) != 1 else ''})")
    return 1 if (a.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
