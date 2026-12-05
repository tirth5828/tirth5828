import unittest
import xml.etree.ElementTree as ET

from sections import projects
from svgkit import THEMES, esc, truncate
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


if __name__ == "__main__":
    unittest.main()
