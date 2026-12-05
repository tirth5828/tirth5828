import re
import unittest
import xml.etree.ElementTree as ET

from sections import research
from sections.research import dissolve_order
from svgkit import THEMES, esc
import copy
import html

from tests.helpers import P, STATS


class ResearchTest(unittest.TestCase):
    def test_dissolve_order_is_stable_permutation(self):
        o = dissolve_order("Tirth Joshi")
        self.assertEqual(sorted(o), list(range(11)))
        self.assertEqual(o, dissolve_order("Tirth Joshi"))
        self.assertNotEqual(o, list(range(11)))

    def test_research_content(self):
        for theme in THEMES.values():
            svg = research.render(P, STATS, theme)
            ET.fromstring(svg)
            for s in ["97%", "Residual audit", "Re-identified from residuals",
                      "confidence 0.97", "Unlearning is not deletion."]:
                self.assertIn(s, svg)
            for paper in P["papers"]:
                self.assertIn(esc(paper["venue"]), svg)
            for w in P["wip"]:
                self.assertNotIn(esc(w["title"]), svg)


if __name__ == "__main__":
    unittest.main()


class ResearchLoopTest(unittest.TestCase):
    def test_every_animation_loops(self):
        svg = research.render(P, STATS, THEMES["dark"])
        decls = re.findall(r"animation:([^;}]+)", svg)
        self.assertGreater(len(decls), 10)
        for d in decls:
            if d.strip() == "none!important":
                continue
            self.assertIn("infinite", d, d)


class ResearchClipTest(unittest.TestCase):
    def test_command_cover_is_clipped_to_panel(self):
        svg = research.render(P, STATS, THEMES["dark"])
        self.assertIn('<clipPath id="panel">', svg)
        self.assertRegex(svg, r'<g clip-path="url\(#panel\)"><rect class="cmd"')


class ResearchLayoutTest(unittest.TestCase):
    def test_audit_items_fit_their_column_and_cut_at_words(self):
        p = copy.deepcopy(P)
        long = "Writing: a four-part series on quantum machine learning for engineers, on Medium"
        p["extras"] = [long]
        svg = research.render(p, STATS, THEMES["dark"])
        items = re.findall(r'<text class="a\d+ mono" x="(\d+)"[^>]*><tspan[^>]*>✓ </tspan>(.*?)</text>', svg)
        self.assertTrue(items)
        for x, text in items:
            text = html.unescape(text)
            self.assertLessEqual(int(x) + (len(text) + 2) * 13 * 0.6, 820, text)
        cut = html.unescape(items[-1][1])
        self.assertTrue(cut.endswith("…"))
        prefix = cut[:-1].rstrip()
        self.assertTrue(long.startswith(prefix) and long[len(prefix)] == " ", cut)

    def test_height_grows_with_more_papers(self):
        p = copy.deepcopy(P)
        p["papers"] = p["papers"] + p["papers"][:2]
        svg = research.render(p, STATS, THEMES["dark"])
        height = int(re.search(r'height="(\d+)"', svg).group(1))
        pz_y = float(re.search(r'<text class="pz sans" x="\d+" y="([\d.]+)"', svg).group(1))
        self.assertLessEqual(pz_y + 20, height - 10)
