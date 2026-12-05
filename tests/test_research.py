import re
import unittest
import xml.etree.ElementTree as ET

from sections import research
from sections.research import dissolve_order
from svgkit import THEMES, esc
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
