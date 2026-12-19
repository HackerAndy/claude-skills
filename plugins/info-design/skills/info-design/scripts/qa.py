#!/usr/bin/env python3
"""Render a page in headless Chrome and check what is actually drawn.

    python3 qa.py page.html [--widths 1120,480] [--json]

check.py reads the HTML; this script measures the rendered layout, at a desktop
and a phone width. It catches what only shows up on screen:

- text overlapping other text or an icon (labels colliding with markers)
- text cut off at the edge of its card, or a page wider than the screen
- grid rows left part-empty (a gap reads as missing content)
- cards that are mostly blank because a taller neighbour stretched them

Exit code 1 when text overlaps or is cut off; gaps and blank cards are warnings.
It still can't judge meaning: look at a screenshot too. Needs Chrome or Chromium:
set CHROME to its path if it isn't in a standard place.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROBE = r"""<script>
addEventListener('load', () => {
  const out = {overlaps: [], clipped: [], gaps: [], blank: [], overflowX: 0};
  const vis = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && el.closest('details:not([open])') === null; };
  const area = (a, b) => Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) *
                         Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top));
  const label = el => (el.textContent || el.getAttribute('href') || el.tagName).trim().slice(0, 40);
  document.querySelectorAll('svg.viz').forEach(svg => {
    if (!vis(svg)) return;
    const card = svg.closest('.card');
    const box = card ? card.getBoundingClientRect() : svg.getBoundingClientRect();
    const texts = [...svg.querySelectorAll('text')].filter(vis).map(t => [t, t.getBoundingClientRect()]);
    const icons = [...svg.querySelectorAll('use')].filter(vis).map(u => [u, u.getBoundingClientRect()]);
    // A vertical or horizontal line has a zero-width (or zero-height) box, so test it by its length.
    // Filled marks (bars, cells). Text fully inside one is on purpose; text partly on one has run into it.
    const marks = [...svg.querySelectorAll('rect')].filter(vis).map(r => r.getBoundingClientRect());
    const lineEls = [...svg.querySelectorAll('line')].filter(l => { const r = l.getBoundingClientRect(); return r.width + r.height > 0; });
    const lines = lineEls.map(l => l.getBoundingClientRect());
    // Solid shapes (circles, rects) drawn after a line hide it: text sitting on such a shape isn't struck through.
    const solids = [...svg.querySelectorAll('circle,rect')].filter(e => vis(e) && e.getAttribute('fill') !== 'none');
    const covered = (a, lineEl) => solids.some(sh => {
      if (!(lineEl.compareDocumentPosition(sh) & Node.DOCUMENT_POSITION_FOLLOWING)) return false;
      const b = sh.getBoundingClientRect();
      return a.left >= b.left - 2 && a.right <= b.right + 2 && a.top >= b.top - 2 && a.bottom <= b.bottom + 2;
    });
    const title = card && card.querySelector('h3') ? card.querySelector('h3').textContent : '';
    for (let i = 0; i < texts.length; i++) {
      const [ti, a] = texts[i];
      if (a.left < box.left - 1 || a.right > box.right + 1)
        out.clipped.push({card: title, text: label(ti)});
      for (let j = i + 1; j < texts.length; j++) {
        const b = texts[j][1];
        if (area(a, b) > 0.25 * Math.min(a.width * a.height, b.width * b.height))
          out.overlaps.push({card: title, a: label(ti), b: label(texts[j][0])});
      }
      // A line striking through a label (a target, leader or grid line) - unless the label has a halo
      // (a background-coloured outline that keeps it readable over lines).
      if (!ti.classList.contains('halo')) for (const [li, l] of lines.entries()) {
        if (covered(a, lineEls[li])) continue;
        const ox = Math.min(a.right, l.right + 0.5) - Math.max(a.left, l.left - 0.5);
        const oy = Math.min(a.bottom, l.bottom + 0.5) - Math.max(a.top, l.top - 0.5);
        const vertical = l.width < 3, horizontal = l.height < 3;
        if ((vertical && ox > 0 && oy > a.height * 0.5 && l.left > a.left + 2 && l.right < a.right - 2) ||
            (horizontal && oy > 0 && ox > a.width * 0.5 && l.top > a.top + a.height * 0.3 && l.bottom < a.bottom - a.height * 0.2)) {
          out.overlaps.push({card: title, a: label(ti), b: 'a line'}); break;
        }
      }
      for (const m of marks) {
        if (m.height > 2 * a.height) continue;  // a region or panel behind the text, not a bar beside it
        const ov = area(a, m), inside = a.left >= m.left - 1 && a.right <= m.right + 1 && a.top >= m.top - 1 && a.bottom <= m.bottom + 1;
        if (!inside && ov > 12) { out.overlaps.push({card: title, a: label(ti), b: 'a bar'}); break; }
      }
      for (const [u, b] of icons) {
        if (ti.classList.contains('t-bg')) continue;  // text drawn inside a mark on purpose
        if (area(a, b) > 0.3 * Math.min(a.width * a.height, b.width * b.height))
          out.overlaps.push({card: title, a: label(ti), b: 'icon ' + (u.getAttribute('href') || '')});
      }
    }
  });
  document.querySelectorAll('.grid').forEach((g, gi) => {
    const kids = [...g.children].filter(vis);
    const rows = {};
    kids.forEach(k => { const t = Math.round(k.getBoundingClientRect().top); (rows[t] = rows[t] || []).push(k); });
    const gw = g.getBoundingClientRect().width;
    Object.values(rows).forEach(r => {
      const used = r.reduce((s, k) => s + k.getBoundingClientRect().width, 0) + 20 * (r.length - 1);
      if (used < gw * 0.9) out.gaps.push({section: gi + 1, filled: Math.round(100 * used / gw) + '%',
        cards: r.map(k => (k.querySelector('h3') || {}).textContent || k.className).join(' | ')});
      if (r.length > 1) r.forEach(k => {
        const h = k.getBoundingClientRect().height;
        const content = [...k.children].filter(vis).reduce((s, c) => s + c.getBoundingClientRect().height, 0);
        if (h - content > 140 && content < h * 0.6)
          out.blank.push({card: (k.querySelector('h3') || {}).textContent || k.className, blank: Math.round(h - content) + 'px'});
      });
    });
  });
  out.overflowX = Math.max(0, document.documentElement.scrollWidth - innerWidth);
  const pre = document.createElement('pre'); pre.id = 'qa-result'; pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
});
</script>"""


def find_chrome():
    cands = [os.environ.get("CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Chromium.app/Contents/MacOS/Chromium"]
    cands += [shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome")]
    for c in cands:
        if c and Path(c).exists():
            return c
    raise SystemExit("qa.py needs Chrome or Chromium; set CHROME=/path/to/chrome")


def measure(page_html, width, chrome):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "page.html"
        f.write_text(page_html.replace("</body>", PROBE + "</body>"), encoding="utf-8")
        cmd = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={width},2000",
               "--virtual-time-budget=3000", f"--user-data-dir={d}/profile", "--dump-dom", f.as_uri()]
        dom = subprocess.run(cmd, capture_output=True, text=True, timeout=90).stdout
    m = re.search(r'<pre id="qa-result">(.*?)</pre>', dom, re.S)
    if not m:
        raise SystemExit(f"could not measure the page at {width}px (Chrome gave no result)")
    import html
    return json.loads(html.unescape(m[1]))


def report(results):
    lines, failed = [], False
    for width, r in results.items():
        tag = f"{width}px"
        for o in r["overlaps"]:
            failed = True
            lines.append(f"FAIL  {tag} overlap in '{o['card']}': \"{o['a']}\" collides with \"{o['b']}\"")
        for c in r["clipped"]:
            failed = True
            lines.append(f"FAIL  {tag} cut off in '{c['card']}': \"{c['text']}\" runs past the card edge")
        if r["overflowX"] > 2:
            failed = True
            lines.append(f"FAIL  {tag} page is {r['overflowX']}px wider than the screen")
        for g in r["gaps"]:
            lines.append(f"WARN  {tag} section {g['section']}: a row is only {g['filled']} full ({g['cards']})")
        for b in r["blank"]:
            lines.append(f"WARN  {tag} '{b['card']}' is {b['blank']} blank, stretched by a taller neighbour; pair it with a similar-height block")
    if not lines:
        lines.append("PASS  no overlaps, no cut-off text, rows full, no blank cards")
    return lines, failed


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("page")
    ap.add_argument("--widths", default="1120,480", help="viewport widths to test, comma-separated")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    chrome = find_chrome()
    page = Path(a.page).read_text(encoding="utf-8")
    results = {int(w): measure(page, int(w), chrome) for w in a.widths.split(",")}
    if a.json:
        print(json.dumps(results, indent=2))
        return 0
    lines, failed = report(results)
    print("\n".join(lines))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
