#!/usr/bin/env python3
"""Audit an HTML page for "show, don't tell": does the picture carry the message?

    python3 check.py page.html [--json]

Works on any page: one made by build.py, a hand-written artifact, or a rendered
app screen saved as HTML. It reads only the static HTML (it does not run scripts),
so for pages that draw charts with JavaScript, render first and save the DOM.

Each check prints PASS, WARN or FAIL with the fix. Exit code 1 when anything FAILs.
The thresholds are judgment calls drawn from references/research.md; tune them per
mode with the flags (an analyst screen may legitimately carry more text).
"""
import argparse
import json
import re
import sys
from html.parser import HTMLParser

HIDDEN = {"script", "style", "title", "head", "noscript", "template"}
ASIDE = {"details", "footer", "figcaption", "table", "nav", "button"}  # allowed text, out of the reading path
BLOCK = {"p", "li", "div", "section", "article", "td", "blockquote", "dd", "span", "h1", "h2", "h3", "h4", "h5", "h6", "label"}
NUM = re.compile(r"(?<![\w.])[-+$€£]?\d[\d,]*(?:\.\d+)?\s?(?:%|[KMB]\b|k\b|x\b|×)?")
WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*|\d[\d,.]*%?")


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.h1 = []
        self.runs = []          # (text, in_svg, in_aside)
        self.visuals = 0        # data pictures: svg with a viewBox wider than an icon, canvas, img
        self.icons = 0
        self.cur_block = []
        self.blocks = []        # text of each block element, outside svg/aside
        self.skip_depth = 0
        self.dt_at = 0          # stack depth of an open decision table

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.stack.append(tag)
        if "narrow" in (a.get("class") or "").split():
            self.skip_depth = len(self.stack)  # build.py's phone copy of a picture: count each picture once
        if self.skip_depth:
            return
        if tag == "svg":
            vb = (a.get("viewbox") or "").split()
            w = float(vb[2]) if len(vb) == 4 else float(re.sub(r"[^\d.]", "", a.get("width") or "0") or 0)
            if a.get("aria-hidden") == "true" and w <= 64:
                self.icons += 1
            elif w > 64 or "viz" in (a.get("class") or ""):
                self.visuals += 1
            elif w:
                self.icons += 1
        elif tag in ("canvas", "img"):
            self.visuals += 1
        elif tag == "table" and "dt" in (a.get("class") or "").split():
            self.visuals += 1  # a decision table is a picture of rules: its cells are labels, not prose
            self.dt_at = len(self.stack)
        if tag in BLOCK:
            self._flush()

    def handle_endtag(self, tag):
        if tag in BLOCK:
            self._flush()
        while self.stack:
            t = self.stack.pop()
            if self.skip_depth and len(self.stack) < self.skip_depth:
                self.skip_depth = 0
            if self.dt_at and len(self.stack) < self.dt_at:
                self.dt_at = 0
            if t == tag:
                break

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def _in_dt(self):
        return bool(self.dt_at) and len(self.stack) >= self.dt_at

    def _flush(self):
        t = " ".join(self.cur_block).strip()
        if t:
            self.blocks.append(t)
        self.cur_block = []

    def handle_data(self, data):
        if not data.strip() or self.skip_depth or any(t in HIDDEN for t in self.stack):
            return
        in_svg = "svg" in self.stack or self._in_dt()
        in_aside = any(t in ASIDE for t in self.stack)
        self.runs.append((data.strip(), in_svg, in_aside))
        if "h1" in self.stack:
            self.h1.append(data.strip())
        if not in_svg and not in_aside:
            self.cur_block.append(data.strip())


def audit(html, max_words_per_visual=45, max_block_words=30, max_page_words=250):
    p = Page()
    p.feed(html)
    p._flush()
    body = [t for t, s, a in p.runs if not s and not a]
    on_pic = [t for t, s, a in p.runs if s]
    body_words = sum(len(WORD.findall(t)) for t in body)
    pic_words = sum(len(WORD.findall(t)) for t in on_pic)
    body_nums = sum(len(NUM.findall(t)) for t in body)
    title = " ".join(p.h1).strip()
    results = []

    def r(level, name, msg):
        results.append({"level": level, "check": name, "message": msg})

    # 1. Is there a picture at all, and does it outweigh the prose?
    if p.visuals == 0:
        r("FAIL", "pictures", "No data pictures (svg/canvas/img). Turn the main claims into visuals.")
    else:
        per = body_words / p.visuals
        lvl = "PASS" if per <= max_words_per_visual else "WARN" if per <= max_words_per_visual * 2 else "FAIL"
        r(lvl, "words per picture", f"{body_words} words of prose for {p.visuals} pictures ({per:.0f} per picture, "
          f"budget {max_words_per_visual}). Move words onto the pictures as labels, or cut them.")
    # 2. Words on the picture vs around it (spatial contiguity: labels belong on the visual).
    if p.visuals:
        share = pic_words / ((pic_words + body_words) or 1)
        lvl = "PASS" if share >= 0.4 else "WARN"
        r(lvl, "labels on the picture", f"{share:.0%} of reading words sit inside pictures. Aim for 40%+: "
          "label marks directly instead of explaining them in captions or paragraphs.")
    # 3. Text walls.
    walls = [b for b in p.blocks if len(WORD.findall(b)) > max_block_words]
    if walls:
        r("FAIL", "text walls", f"{len(walls)} text block(s) over {max_block_words} words, e.g. "
          f"\"{walls[0][:90]}...\". Split into a picture plus a one-line label.")
    else:
        r("PASS", "text walls", f"No text block over {max_block_words} words.")
    # 4. Numbers stated in prose instead of drawn.
    if p.visuals == 0 and body_nums:
        r("FAIL", "bare numbers", f"{body_nums} numbers in text and nothing drawn. Each comparison needs a picture.")
    elif body_nums > max(8, 4 * p.visuals):
        r("WARN", "bare numbers", f"{body_nums} numbers in prose for {p.visuals} pictures. Numbers that compare "
          "or add up belong in a visual (bars, waffle, pictogram), not in sentences.")
    else:
        r("PASS", "bare numbers", f"{body_nums} numbers written in prose (titles, headings, notes; "
          "pictures, the Numbers drawer and the footer don't count).")
    # 5. Page length.
    lvl = "PASS" if body_words <= max_page_words else "WARN"
    r(lvl, "page words", f"{body_words} words of prose on the page (budget {max_page_words}).")
    # 6. The title states the takeaway.
    if not title:
        r("FAIL", "takeaway title", "No <h1>. Readers spend the most time on the title; state the takeaway there.")
    else:
        n = len(WORD.findall(title))
        label_like = n < 4 or (title.istitle() and not re.search(r"\b(is|are|was|were|fell|rose|grew|cut|doubled|beat|miss|missed|\w+ed|\w+s)\b", title, re.I))
        if label_like:
            r("WARN", "takeaway title", f"Title \"{title}\" reads like a label. Write the message as a sentence, "
              "e.g. \"Returns fell 18% after the policy change\".")
        elif n > 16:
            r("WARN", "takeaway title", f"Title has {n} words; keep the takeaway under 16.")
        else:
            r("PASS", "takeaway title", f"\"{title}\"")
    return {"visuals": p.visuals, "icons": p.icons, "prose_words": body_words, "picture_words": pic_words,
            "prose_numbers": body_nums, "results": results,
            "ok": not any(x["level"] == "FAIL" for x in results)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("page")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--words-per-visual", type=int, default=45)
    ap.add_argument("--block-words", type=int, default=30)
    ap.add_argument("--page-words", type=int, default=250)
    a = ap.parse_args(argv)
    with open(a.page, encoding="utf-8") as f:
        rep = audit(f.read(), a.words_per_visual, a.block_words, a.page_words)
    if a.json:
        print(json.dumps(rep, indent=2))
    else:
        for x in rep["results"]:
            print(f"{x['level']:4}  {x['check']}: {x['message']}")
        print(f"\n{'OK' if rep['ok'] else 'NOT OK'}: {rep['visuals']} pictures, {rep['prose_words']} prose words, "
              f"{rep['picture_words']} words on pictures")
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
