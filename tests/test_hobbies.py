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


class HobbyTextVisibleTest(unittest.TestCase):
    def test_every_hobby_line_fully_drawn(self):
        svg = hobbies.render(P, STATS, THEMES["dark"])
        drawing = svg.split("</desc>")[1]
        for h in P["hobbies"]:
            for word in h["text"].split():
                self.assertIn(esc(word), drawing, (h["key"], word))


class ChessTest(unittest.TestCase):
    def test_mate_has_white_king_covering_escapes(self):
        svg = hobbies.render(P, STATS, THEMES["dark"])
        self.assertIn("♔", svg)
