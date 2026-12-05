import unittest
import xml.etree.ElementTree as ET

from sections import hobbies
from sections.hobbies import morse_timeline
from svgkit import THEMES, esc
from tests.helpers import P, STATS


class HobbiesTest(unittest.TestCase):
    def test_morse(self):
        self.assertEqual(morse_timeline("E"), [(True, 1), (False, 7)])
        self.assertEqual(morse_timeline("ET"), [(True, 1), (False, 3), (True, 3), (False, 7)])
        self.assertEqual(morse_timeline("A"), [(True, 1), (False, 1), (True, 3), (False, 7)])

    def test_tiles(self):
        for theme in THEMES.values():
            svg = hobbies.render(P, STATS, theme)
            ET.fromstring(svg)
            for h in P["hobbies"]:
                self.assertIn(esc(h["title"]), svg)
            for s in [P["callsign"], "Mucho gusto", esc(P["book"]["title"])]:
                self.assertIn(s, svg)


if __name__ == "__main__":
    unittest.main()
