import unittest
import xml.etree.ElementTree as ET

from sections import projects
from svgkit import THEMES, contrast, esc, truncate
from tests.helpers import P, STATS


class ProjectsTest(unittest.TestCase):
    def test_board(self):
        for theme in THEMES.values():
            svg = projects.render(P, STATS, theme)
            ET.fromstring(svg)
            self.assertIn("DEPARTURES", svg)
            for pr in P["projects"]:
                self.assertIn(esc(truncate(pr["repo"].upper(), 28)), svg)
                self.assertIn(esc(pr["destination"].upper()), svg)
                self.assertIn(pr["status"], svg)


    def test_board_colours_readable_in_both_themes(self):
        for theme in THEMES.values():
            pal = projects.palette(theme)
            for key in ("text", "landed", "ontime"):
                self.assertGreaterEqual(contrast(pal[key], pal["cell"]), 4.5, (theme.name, key))


if __name__ == "__main__":
    unittest.main()
