"""Tests for the info-design builder and checker.

    python3 -m unittest discover -s plugins/info-design/tests
"""
import json
import re
import sys
import unittest
import xml.dom.minidom
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "info-design"
sys.path.insert(0, str(SKILL / "scripts"))

import build  # noqa: E402
import check  # noqa: E402
from icons import ICONS  # noqa: E402

GALLERY = {
    "title": "Every block renders from one test dataset",
    "source": "test", "date": "today",
    "blocks": [
        {"type": "hero", "value": 1240, "unit": "orders", "compare": {"value": 1350, "label": "target"}, "spark": [1, 2, 3]},
        {"type": "waffle", "parts": [{"label": "A", "value": 62}, {"label": "B", "value": 18}], "total": 100},
        {"type": "icon_array", "count": 3, "of": 20, "label": "x", "panel_title": "with", "compare": {"count": 1, "panel_title": "without"}},
        {"type": "icon_array", "count": 140, "of": 1000, "icon": "dot", "label": "x"},
        {"type": "pictogram", "icon": "car", "rows": [{"label": "N", "value": 12400}, {"label": "S", "value": 8300}]},
        {"type": "bars", "rows": [{"label": "a", "value": 3}, {"label": "b", "value": 0}], "target": {"value": 2}},
        {"type": "trend", "x": ["a", "b", "c"], "series": [{"name": "s", "values": [1, None, 3]}],
         "annotations": [{"x": "c", "text": "peak"}], "forecast_from": 1, "zero": False},
        {"type": "slope", "rows": [{"label": "a", "from": 1, "to": 2}, {"label": "b", "from": 2, "to": 1}]},
        {"type": "scale", "items": [{"label": "small", "value": 1}, {"label": "big", "value": 4000}]},
        {"type": "progress", "rows": [{"label": "a", "value": 18, "target": 20}, {"label": "b", "value": 2, "target": 3, "better": "down"}]},
        {"type": "flow", "steps": [{"label": "a", "icon": "cart", "status": "good"}, {"label": "b"}], "arrows": False},
        {"type": "flow", "funnel": True, "steps": [{"label": "a", "value": 100}, {"label": "b", "value": 0}]},
        {"type": "timeline", "events": [{"date": "2025-01", "label": "a"}, {"date": "2025-01-02", "label": "b"}],
         "spans": [{"from": "2025-01", "to": "2025-06", "label": "s"}]},
        {"type": "versus", "rows": [{"label": "a", "a": 1, "b": 2}, {"label": "b", "a": 0, "b": 0}]},
        {"type": "stack", "parts": ["x", "y"], "rows": [{"label": "r", "values": [1, 3]}, {"label": "z", "values": [0, 0]}]},
        {"type": "heatgrid", "rows": ["r"], "cols": ["a", "b", "c", "d"], "values": [["good", None, 5, "act"]]},
        {"type": "callout", "text": "short", "big": "1 of 3"},
    ],
}


GALLERY["blocks"] += [
    {"type": "regions", "areas": [{"label": "Email", "split": ["Free", "Paying"],
                                   "items": [{"badge": 1, "label": "…refund…", "side": "both", "value": 3}],
                                   "rest": [{"side": 1, "label": "Anything else", "value": 9}]}]},
    {"type": "track", "item": {"text": "Refund"}, "stops": [{"label": "1", "state": "hit"}, {"label": "2"}],
     "result": {"label": "Billing"}},
    {"type": "flowbands", "links": [{"from": "Email", "to": "Billing", "value": 3}, {"from": "Chat", "to": "Sales", "value": 2}]},
    {"type": "decision_table", "columns": ["Subject"], "rows": [{"id": 1, "when": [{"contains": "refund"}], "then": {"label": "Billing"}}]},
]
for _b in GALLERY["blocks"]:
    _b["span"] = "full"  # one block per row, so no part-empty row warnings


def svgs(page):
    return re.findall(r"<svg.*?</svg>", page, re.S)


class BuildTests(unittest.TestCase):
    def test_every_block_renders_well_formed_svg(self):
        page, warnings = build.build(json.loads(json.dumps(GALLERY)))
        self.assertEqual(warnings, [])
        for s in svgs(page):
            xml.dom.minidom.parseString(s)  # raises on malformed markup
        for t in build.RENDER:
            self.assertIn(f"k-{t}", page, f"block {t} missing from the gallery test")

    def test_every_used_icon_is_defined(self):
        page, _ = build.build(json.loads(json.dumps(GALLERY)))
        used = set(re.findall(r'href="#i-([\w-]+)"', page))
        defined = set(re.findall(r'<symbol id="i-([\w-]+)"', page))
        self.assertTrue(used)
        self.assertEqual(used - defined, set())

    def test_icons_are_valid_paths(self):
        for name, d in ICONS.items():
            self.assertRegex(d, r"^M[\d\s.,MLHVCSQTAZmlhvcsqtaz-]+$", name)

    def test_waffle_cells_always_sum_to_100(self):
        for vals in ([33, 33, 34], [1, 1, 1], [62, 18, 11], [0.4, 0.4, 99.2]):
            self.assertEqual(sum(build.largest_remainder(vals, 100)), 100)

    def test_numbers_in_one_picture_share_a_scale(self):
        self.assertEqual(build.fmt(8300, "cars", 12400), "8.3K cars")
        self.assertEqual(build.fmt(12400, "cars", 12400), "12.4K cars")
        self.assertEqual(build.fmt(900, "", 10000), "900")  # small values stay plain
        self.assertEqual(build.fmt(4.2e6, "$"), "$4.2M")
        self.assertEqual(build.fmt(-3, "$"), "-$3")
        self.assertEqual(build.fmt(17, "¢"), "17¢")
        self.assertEqual(build.fmt(61, "%"), "61%")

    def test_nice_unit_is_round(self):
        self.assertEqual(build.nice_unit(620), 1000)
        self.assertEqual(build.nice_unit(130), 200)
        self.assertEqual(build.nice_unit(0.3), 1)

    def test_three_level_status(self):
        self.assertEqual(build.status_of(20, 20), "good")
        self.assertEqual(build.status_of(18.5, 20), "watch")
        self.assertEqual(build.status_of(10, 20), "act")
        self.assertEqual(build.status_of(2, 3, "down"), "good")
        self.assertEqual(build.status_of(4, 3, "down"), "act")

    def test_scale_encodes_area_not_radius(self):
        page, _ = build.build({"title": "Areas scale by value here", "source": "t",
                               "blocks": [{"type": "scale", "items": [{"label": "a", "value": 1}, {"label": "b", "value": 4}]}]})
        radii = sorted(float(r) for r in re.findall(r'<circle [^>]*r="([\d.]+)"', page))
        self.assertAlmostEqual(radii[1] / radii[0], 2.0, places=1)  # 4x the value = 2x the radius

    def test_warnings_fire(self):
        spec = {"title": "Report", "blocks": [
            {"type": "hero", "value": 3},
            {"type": "callout", "text": " ".join(["word"] * 40)}]}
        _, warnings = build.build(spec)
        text = " ".join(warnings)
        self.assertIn("looks like a label", text)
        self.assertIn("no 'compare'", text)
        self.assertIn("callout has 40 words", text)
        self.assertIn("only number tiles", text)
        self.assertIn("no 'source'", text)

    def test_unknown_icon_falls_back_with_warning(self):
        _, warnings = build.build({"title": "Icons fall back to a dot", "source": "t",
                                   "blocks": [{"type": "pictogram", "icon": "unicorn", "rows": [{"label": "a", "value": 3}]}]})
        self.assertTrue(any("unknown icon 'unicorn'" in w for w in warnings))

    def test_missing_field_is_a_clear_error(self):
        with self.assertRaises(SystemExit) as e:
            build.build({"title": "A waffle with no parts fails", "blocks": [{"type": "waffle"}]})
        self.assertIn("missing field", str(e.exception))

    def test_every_picture_has_text_alternative(self):
        page, _ = build.build(json.loads(json.dumps(GALLERY)))
        for s in svgs(page):
            if 'class="viz"' in s:
                self.assertRegex(s, r'aria-label="[^"]+"')


class ColdTestFixes(unittest.TestCase):
    """Regressions for what the first cold test of the skill found."""

    def page(self, *blocks, **spec):
        return build.build(dict({"title": "A test page states its point", "source": "t"}, blocks=list(blocks), **spec))

    def test_docs_list_every_icon(self):
        doc = (SKILL / "references" / "blocks.md").read_text()
        listed = set(re.search(r"Icons \(`icon` fields\): (.*)\.", doc)[1].split(", "))
        self.assertEqual(listed, set(ICONS))

    def test_money_keeps_cents(self):
        self.assertEqual(build.fmt(16.5, "$"), "$16.50")
        self.assertEqual(build.fmt(1785, "$"), "$1,785")

    def test_part_empty_row_warns(self):
        _, w = self.page({"type": "hero", "value": 1, "compare": {"value": 2}}, {"type": "bars", "rows": [{"label": "a", "value": 1}]})
        self.assertTrue(any("only 2/6 full" in x for x in w), w)
        _, w = self.page(*[{"type": "hero", "value": 1, "compare": {"value": 2}}] * 3)
        self.assertFalse(any("full" in x for x in w), w)

    def test_scale_under_two_times_says_percent_of(self):
        page, _ = self.page({"type": "scale", "unit": "$", "span": "full",
                             "items": [{"label": "Budget", "value": 6.8e6}, {"label": "Reserve", "value": 4.4e6}]})
        self.assertIn("Reserve = 65% of budget", page)
        page, _ = self.page({"type": "scale", "unit": "$", "span": "full",
                             "items": [{"label": "Budget", "value": 6.8e6}, {"label": "Refunds", "value": 2.1e6}]})
        self.assertIn("Budget: 3.2× as much as refunds", page)

    def test_icon_array_compares_many_groups(self):
        page, w = self.page({"type": "icon_array", "count": 18, "of": 100, "icon": "dot", "panel_title": "Eastside", "span": "full",
                             "compare": [{"count": 37, "panel_title": "Downtown"}, {"count": 41, "panel_title": "Northgate"}]})
        for t in ("Eastside", "Downtown", "Northgate", "41 in 100"):
            self.assertIn(t, page)
        self.assertEqual(w, [])

    def test_hero_reference_bars(self):
        page, _ = self.page({"type": "hero", "value": 412000, "compare": {"value": 356000, "label": "2025"},
                             "refs": [{"value": 430000, "label": "2019 record"}], "span": "full"})
        self.assertIn("2019 record", page)
        self.assertIn("430K", page)

    def test_pictogram_key_shows_each_icon(self):
        page, _ = self.page({"type": "pictogram", "icon": "child", "per_icon": 5000, "span": "full",
                             "rows": [{"label": "a", "value": 21000}, {"label": "b", "value": 37000, "icon": "person"}]})
        key = page[page.rfind("= 5,000") - 400:]
        self.assertIn("#i-child", key)
        self.assertIn("#i-person", key)

    def test_timeline_alternates_and_keeps_labels_off_markers(self):
        page, _ = self.page({"type": "timeline", "events": [
            {"date": "2026-03", "label": "Closed", "icon": "flag"}, {"date": "2026-08", "label": "Reopens", "icon": "home"},
            {"date": "2027-02", "label": "Vote", "icon": "flag"}], "spans": [{"from": "2026-03", "to": "2026-07", "label": "Shut"}]})
        tl = svgs(page)[-1] if "k-timeline" in page else ""
        axis = float(re.search(r'<line x1="10" x2="\d+" y1="([\d.]+)"', tl)[1])
        ys = {lab: float(y) for y, lab in re.findall(r'<text x="[\d.]+" y="([\d.]+)"[^>]*>(Closed|Reopens|Vote)<', tl)}
        self.assertLess(ys["Closed"], axis - 12)      # above, clear of the 12px marker
        self.assertGreater(ys["Reopens"], axis + 12)  # below
        self.assertLess(ys["Vote"], axis - 12)

    def test_theme_can_be_forced(self):
        page, _ = build.build({"title": "Theme is forced for screenshots", "source": "t", "blocks": []}, theme="dark")
        self.assertIn('data-theme="dark"', page)


class SecondColdTestFixes(unittest.TestCase):
    """Regressions for what the second cold test found."""

    def page(self, *blocks):
        return build.build({"title": "A test page states its point", "source": "t", "blocks": list(blocks)})[0]

    def test_percentages_change_in_points(self):
        page = self.page({"type": "hero", "value": 18, "unit": "%", "better": "down", "span": "full",
                          "compare": {"value": 46, "label": "last spring"}})
        self.assertIn("28 points vs last spring", page)
        self.assertNotIn("61%", page)

    def test_slope_starts_at_zero_by_default(self):
        page = self.page({"type": "slope", "rows": [{"label": "a", "from": 46, "to": 18}]})
        ys = [float(y) for y in re.findall(r'<circle cx="[\d.]+" cy="([\d.]+)"', page)]
        floor = 260 - 14  # where a zoomed scale would put the smaller value
        # From zero, 18 of 46 sits about 61% of the way down, well above the floor.
        self.assertLess(max(ys), floor - 60)

    def test_annotation_place_is_respected(self):
        page = self.page({"type": "trend", "x": ["a", "b"], "series": [{"values": [10, 9.9]}],
                          "annotations": [{"x": "a", "text": "Note", "place": "above"}]})
        dot = float(re.search(r'<circle cx="[\d.]+" cy="([\d.]+)" r="5"', page)[1])
        label = float(re.search(r'<text x="[\d.]+" y="([\d.]+)"[^>]*>Note<', page)[1])
        self.assertLess(label, dot)

    def test_trend_can_label_its_start(self):
        page = self.page({"type": "trend", "x": ["2022", "2026"], "unit": "%", "label_start": True,
                          "series": [{"name": "High school", "values": [34, 27]}]})
        self.assertIn(">34%<", page)

    def test_bar_value_jumps_past_the_target_line(self):
        page = self.page({"type": "bars", "unit": "%", "target": {"value": 80, "label": "goal"},
                          "rows": [{"label": "a", "value": 74}, {"label": "b", "value": 49}]})
        drawn = [x for x in svgs(page) if 'class="viz"' in x]
        self.assertEqual(len(drawn), 2)  # wide and narrow
        for pic in drawn:
            tx = float(re.search(r'<line x1="([\d.]+)"', pic)[1])
            vx = float(re.search(r'<text x="([\d.]+)"[^>]*>74%<', pic)[1])
            self.assertFalse(vx - 3 <= tx <= vx + build.tw("74%", 13) + 3, (vx, tx))


class AppScreenTestFixes(unittest.TestCase):
    """Regressions from redoing an app screen (a rules screen in an existing app)."""

    def test_long_bar_labels_go_above_the_bars(self):
        page = build.build({"title": "A test page states its point", "source": "t", "blocks": [
            {"type": "bars", "span": "half", "rows": [{"label": "61 Savings account cash moves out", "value": 26},
                                                      {"label": "60 HSA card", "value": 56}]},
            {"type": "bars", "span": "half", "rows": [{"label": "a", "value": 1}]}]})[0]
        pic = [x for x in svgs(page) if 'class="viz"' in x][0]
        label = re.search(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*>61 Savings account cash moves out<', pic)
        bars = [(float(x), float(y)) for x, y in re.findall(r'<rect x="([\d.]+)" y="([\d.]+)"', pic)]
        self.assertTrue(all(x == 0 for x, _ in bars))  # bars start at the left edge, under their labels
        self.assertTrue(any(y > float(label[2]) for _, y in bars))

    def test_palette_takes_on_an_apps_look(self):
        page, w = build.build({"title": "A test page states its point", "source": "t", "font": "Poppins",
                               "palette": {"bg": "#0d1222", "accent": "#41d1ff", "bogus": "#000"},
                               "blocks": [{"type": "callout", "big": "x", "text": "y", "span": "full"}]})
        self.assertIn("--bg:#0d1222", page)
        self.assertIn("color-scheme:dark", page)
        self.assertIn("font-family:Poppins", page)
        self.assertNotIn('class="toggle"', page)  # one look, no switch
        self.assertNotIn("querySelector('.toggle')", page)
        self.assertTrue(any("unknown key 'bogus'" in x for x in w), w)

    def test_finance_icons_exist(self):
        import icons
        self.assertIn("card", icons.ICONS)
        self.assertIn("bank", icons.ICONS)


@unittest.skipUnless(any(Path(p).exists() for p in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",)) or
                     __import__("shutil").which("google-chrome") or __import__("shutil").which("chromium"), "needs Chrome")
class RenderedQaTests(unittest.TestCase):
    def test_qa_catches_overlap_and_cut_off_text(self):
        import qa
        page, _ = build.build({"title": "A broken page for the layout check", "source": "t",
                               "blocks": [{"type": "bars", "rows": [{"label": "a", "value": 1}]}]})
        bad = ('<svg class="viz" viewBox="0 0 400 60"><text x="10" y="30" font-size="14">Council votes on it</text>'
               '<text x="40" y="32" font-size="14">Closed for repairs</text>'
               '<text x="330" y="50" font-size="14">This label runs far past the edge</text></svg>')
        page = page.replace('<details class="nums">', bad + '<details class="nums">', 1)
        lines, failed = qa.report({1120: qa.measure(page, 1120, qa.find_chrome())})
        self.assertTrue(failed)
        self.assertTrue(any("collides" in x for x in lines), lines)
        self.assertTrue(any("cut off" in x for x in lines), lines)

    def test_qa_catches_text_running_onto_a_bar(self):
        import qa
        page, _ = build.build({"title": "A label runs onto its bar", "source": "t",
                               "blocks": [{"type": "bars", "rows": [{"label": "a", "value": 1}]}]})
        bad = ('<svg class="viz" viewBox="0 0 400 60"><text x="10" y="30" font-size="14">61 Savings cash moves</text>'
               '<rect x="150" y="14" width="200" height="22"/></svg>')
        page = page.replace('<details class="nums">', bad + '<details class="nums">', 1)
        lines, failed = qa.report({1120: qa.measure(page, 1120, qa.find_chrome())})
        self.assertTrue(failed)
        self.assertTrue(any("a bar" in x for x in lines), lines)

    def test_qa_allows_text_on_regions_and_hidden_lines(self):
        import qa
        page, _ = build.build({"title": "Text sits on a region on purpose", "source": "t",
                               "blocks": [{"type": "bars", "rows": [{"label": "a", "value": 1}]}]})
        ok = ('<svg class="viz" viewBox="0 0 400 200"><rect x="0" y="0" width="200" height="200" fill="#333"/>'
              '<text x="150" y="100" font-size="14">straddles a panel</text>'
              '<line x1="0" x2="400" y1="160" y2="160" stroke="#888"/><circle cx="200" cy="160" r="18" fill="#222"/>'
              '<text x="200" y="165" font-size="13" text-anchor="middle">43</text></svg>')
        page = page.replace('<details class="nums">', ok + '<details class="nums">', 1)
        lines, failed = qa.report({1120: qa.measure(page, 1120, qa.find_chrome())})
        self.assertFalse(failed, lines)

    def test_qa_catches_a_line_through_a_label(self):
        import qa
        page, _ = build.build({"title": "A line runs through a value label", "source": "t",
                               "blocks": [{"type": "bars", "rows": [{"label": "a", "value": 1}]}]})
        bad = ('<svg class="viz" viewBox="0 0 400 60"><text x="100" y="30" font-size="14" font-weight="700">74%</text>'
               '<line x1="113" x2="113" y1="0" y2="60" stroke="black"/></svg>')
        page = page.replace('<details class="nums">', bad + '<details class="nums">', 1)
        lines, failed = qa.report({1120: qa.measure(page, 1120, qa.find_chrome())})
        self.assertTrue(failed)
        self.assertTrue(any("a line" in x for x in lines), lines)

    def test_examples_render_clean(self):
        import qa
        for html_file in sorted((SKILL / "examples").glob("*.html")):
            with self.subTest(html_file.name):
                res = {w: qa.measure(html_file.read_text(), w, qa.find_chrome()) for w in (1120, 480)}
                lines, failed = qa.report(res)
                self.assertFalse(failed, lines)
                self.assertFalse([x for x in lines if x.startswith("WARN")], lines)


class CheckTests(unittest.TestCase):
    BAD = ("<html><body><h1>Quarterly Report</h1><div>Revenue $4.2M</div><div>Orders 1,240</div>"
           "<p>Revenue grew 17% compared to last year, reaching $4.2M, while orders came in at 1,240, which is 8% below "
           "the target of 1,350. The north region sold 12,400 cars, the south 8,300, and the west 3,100 this quarter.</p>"
           "</body></html>")

    def test_text_page_fails(self):
        rep = check.audit(self.BAD)
        self.assertFalse(rep["ok"])
        failed = {r["check"] for r in rep["results"] if r["level"] == "FAIL"}
        self.assertEqual(failed, {"pictures", "text walls", "bare numbers"})
        self.assertTrue(any(r["check"] == "takeaway title" and r["level"] == "WARN" for r in rep["results"]))

    def test_built_gallery_passes(self):
        page, _ = build.build(json.loads(json.dumps(GALLERY)))
        rep = check.audit(page)
        self.assertTrue(rep["ok"], rep["results"])
        self.assertGreaterEqual(rep["visuals"], len(GALLERY["blocks"]) - 1)

    def test_numbers_drawer_and_footer_do_not_count_as_prose(self):
        page = ('<h1>Signups doubled after the campaign</h1><svg class="viz" viewBox="0 0 400 100"><text>a</text></svg>'
                "<details><summary>Numbers</summary><table><tr><td>" + "x " * 200 + "</td></tr></table></details>"
                "<footer>" + "y " * 200 + "</footer>")
        self.assertEqual(check.audit(page)["prose_words"], 5)


class InformationBlockTests(unittest.TestCase):
    """Blocks for information without numbers: regions, track, flowbands, decision_table."""

    def page(self, *blocks):
        return build.build({"title": "A test page states its point", "source": "t", "blocks": list(blocks)})

    REGIONS = {"type": "regions", "gap_label": "No rule",
               "areas": [{"label": "Email", "split": ["Free", "Paying"],
                          "items": [{"badge": 15, "label": "…charge…", "side": "both", "value": 60, "id": "15"},
                                    {"badge": 10, "label": "…refund…", "inside": "15", "value": 140},
                                    {"badge": 20, "label": "Reset…", "side": 1, "value": 0}],
                          "rest": [{"side": 1, "label": "Anything else", "value": 310}]},
                         {"label": "Chat", "items": [{"badge": 40, "label": "…pricing…", "value": 75}],
                          "rest": [{"label": "Anything else in chat", "value": 180}]}]}

    def test_regions_show_gaps_catch_alls_nesting_and_dead_items(self):
        page, w = self.page(self.REGIONS)
        self.assertEqual(w, [])
        wide, narrow = [x for x in svgs(page) if 'class="viz"' in x][:2]
        for pic in (wide, narrow):
            self.assertIn(">No rule<", pic)  # the uncovered side is named
            self.assertIn(">Anything else in chat<", pic)  # a whole-area catch-all is labelled
            self.assertIn('stroke-dasharray="5 4"', pic)  # the rule that matches nothing is dashed
        # rule 10 is drawn inside rule 15's box
        box = lambda badge: re.search(rf'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"[^>]*/><circle[^>]*/><text[^>]*>{badge}<', wide)
        outer, inner = [tuple(map(float, box(b).groups())) for b in (15, 10)]
        self.assertTrue(outer[0] < inner[0] and outer[1] < inner[1] and inner[0] + inner[2] < outer[0] + outer[2]
                        and inner[1] + inner[3] < outer[1] + outer[3], (outer, inner))

    def test_regions_warn_on_bad_nesting_and_long_labels(self):
        b = json.loads(json.dumps(self.REGIONS))
        b["areas"][0]["items"][1]["inside"] = "99"
        b["areas"][1]["items"][0]["label"] = "a very long label that cannot possibly fit inside its little box at all"
        _, w = self.page(b)
        self.assertTrue(any("isn't an item" in x for x in w), w)
        self.assertTrue(any("too long for its box" in x for x in w), w)

    def test_track_walks_to_the_first_match(self):
        page, w = self.page({"type": "track", "item": {"label": "A new email", "text": "Refund"},
                             "stops": [{"label": "5", "state": "miss"}, {"label": "10", "state": "hit"}, {"label": "15", "state": "skip", "text": "would match too"}, {"label": "90"}],
                             "result": {"label": "Billing"}})
        self.assertEqual(w, [])
        self.assertIn("10 matches first: Billing", page)
        for pic in [x for x in svgs(page) if 'class="viz"' in x]:  # wide and narrow
            self.assertIn("✓ match", pic)
            self.assertIn("would match too", pic)
            self.assertIn(">Billing<", pic)

    def test_flowbands_conserve_amounts(self):
        page, w = self.page({"type": "flowbands", "links": [{"from": "A", "to": "X", "value": 30}, {"from": "A", "to": "Y", "value": 10},
                                                             {"from": "B", "to": "X", "value": 20}]})
        self.assertEqual(w, [])
        self.assertIn(">A  40<", page)
        self.assertIn(">X  50<", page)
        self.assertEqual(svgs(page)[1].count("<path"), 3)

    def test_decision_table_encodes_match_kinds_and_flags(self):
        page, w = self.page({"type": "decision_table", "columns": ["Plan", "Subject"], "outcome": "Goes to",
                             "rows": [{"id": 10, "when": ["any", {"contains": "refund"}], "then": {"label": "Billing", "color": "c1"}, "value": 140},
                                      {"id": 20, "when": ["any", {"starts": "Reset"}], "then": {"label": "Account"}, "value": 0, "flag": "routes nothing"},
                                      {"id": 90, "when": ["paying", {"any": True}], "then": {"label": "Support"}, "value": 310}]})
        self.assertEqual(w, [])
        for want in ("…refund…", "Reset…", ">anything<", "⚠ routes nothing", "contains", "starts with", "catch-all"):
            self.assertIn(want, page)
        _, w = self.page({"type": "decision_table", "columns": ["A", "B"], "rows": [{"id": 1, "when": ["x"], "then": {"label": "y"}}]})
        self.assertTrue(any("1 conditions for 2 columns" in x for x in w), w)


class ThirdColdTestFixes(unittest.TestCase):
    """Regressions from the policy cold test (information with no counts)."""

    def page(self, *blocks):
        return build.build({"title": "A test page states its point", "source": "t", "blocks": list(blocks)})

    def test_dead_item_without_a_count_says_unused(self):
        page, _ = self.page({"type": "regions", "areas": [{"label": "A", "items": [{"label": "Software", "dead": True}],
                                                           "rest": [{"label": "else"}]}]})
        self.assertIn("⚠ unused", page)
        self.assertNotIn("⚠ 0", page)

    def test_skip_text_stays_above_its_stop(self):
        page, _ = self.page({"type": "track", "item": {"text": "x"},
                             "stops": [{"label": "a", "state": "hit"}, {"label": "b", "state": "skip", "text": "would match too, never asked"},
                                       {"label": "c"}, {"label": "d"}, {"label": "e"}, {"label": "f"}, {"label": "g"}, {"label": "h"}]})
        wide = [x for x in svgs(page) if 'class="viz"' in x][0]
        dot = float(re.search(r'<circle cx="[\d.]+" cy="([\d.]+)" r="17" class="f-bg o-accent"', wide)[1])
        ys = [float(y) for y, t in re.findall(r'<text x="[\d.]+" y="([\d.]+)"[^>]*class="t-accent"[^>]*>([^<]+)<', wide) if t != "b"]
        self.assertTrue(ys and all(y < dot for y in ys), (dot, ys))

    def test_implied_condition_is_drawn_and_explained(self):
        page, _ = self.page({"type": "decision_table", "columns": ["Receipt"],
                             "rows": [{"id": "a", "when": ["none"], "then": {"label": "Finance"}},
                                      {"id": "b", "when": [{"implied": "attached"}], "then": {"label": "Travel"}}]})
        self.assertIn('class="implied"', page)
        self.assertIn("true by order", page)

    def test_check_counts_a_decision_table_as_a_picture(self):
        page, _ = self.page({"type": "decision_table", "columns": ["Subject"],
                             "rows": [{"id": 1, "when": [{"contains": "refund"}], "then": {"label": "Billing"}}]})
        rep = check.audit(page)
        self.assertEqual(rep["visuals"], 1)
        self.assertGreater(rep["picture_words"], 0)

    def test_amber_category_next_to_amber_flags_warns(self):
        _, w = self.page({"type": "decision_table", "columns": ["S"],
                          "rows": [{"id": 1, "when": ["x"], "then": {"label": "IT", "color": "c3"}, "value": 0, "flag": "unused"}]})
        self.assertTrue(any("c3 is amber" in x for x in w), w)


class ExampleTests(unittest.TestCase):
    def test_examples_build_clean_and_pass_the_check(self):
        specs = sorted((SKILL / "examples").glob("*.json"))
        self.assertGreaterEqual(len(specs), 3)
        for spec in specs:
            with self.subTest(spec.name):
                page, warnings = build.build(json.loads(spec.read_text()))
                self.assertEqual(warnings, [])
                rep = check.audit(page)
                self.assertTrue(rep["ok"], rep["results"])
                committed = spec.with_suffix(".html")
                self.assertTrue(committed.exists(), f"rebuild {committed.name}")
                self.assertEqual(committed.read_text(), page, f"{committed.name} is stale: rebuild it")
                self.assertTrue(spec.with_suffix(".txt").exists(), "each example keeps its source text")


if __name__ == "__main__":
    unittest.main()
