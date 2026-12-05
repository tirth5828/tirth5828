import re
import unittest
import xml.etree.ElementTree as ET

from sections import contact, hero
from svgkit import THEMES, esc
from tests.helpers import P, STATS


class HeroContactTest(unittest.TestCase):
    def test_hero(self):
        for theme in THEMES.values():
            svg = hero.render(P, STATS, theme)
            ET.fromstring(svg)
            for s in ["whoami", "Tirth Joshi", P["tagline"], *P["roles"],
                      "researcher · builder · ham radio operator · archer", "January 2027"]:
                self.assertIn(esc(s), svg)

    def test_contact(self):
        for theme in THEMES.values():
            svg = contact.render(P, STATS, theme)
            ET.fromstring(svg)
            self.assertIn("STOP", svg)
            self.assertIn(esc(P["contact_line"].upper()), svg)
            self.assertNotIn("http", svg.split("</desc>")[1])


if __name__ == "__main__":
    unittest.main()


class HeroPhaseTest(unittest.TestCase):
    def test_roles_start_in_order_after_the_line_appears(self):
        svg = hero.render(P, STATS, THEMES["dark"])
        delays = [float(d) for d in re.findall(r"\.r\d\{animation:r\d [\d.]+s linear ([\d.]+)s infinite", svg)]
        self.assertEqual(delays, [5.4, 8.4, 11.4, 14.4])
