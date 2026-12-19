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
        {"type": "icon_array", "count": 3, "of": 20, "label": "x", "compare": {"count": 1}},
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
