import re
import unittest
import xml.etree.ElementTree as ET

import links
from readme import build_readme
from svgkit import THEMES
from tests.helpers import P, STATS


class LinksTest(unittest.TestCase):
    def test_pill_svgs(self):
        for key, label, _ in links.link_items(P):
            for theme in THEMES.values():
                svg = links.render_pill(key, label, theme)
                ET.fromstring(svg)
                self.assertIn(label, svg)
                self.assertNotIn("http", svg.split("</desc>")[1])

    def test_readme_uses_pills_not_bare_links(self):
        md = build_readme(P, STATS)
        for key, label, url in links.link_items(P):
            self.assertRegex(md, rf'<a href="{re.escape(url)}"><picture>.*?assets/link-{key}-dark\.svg')
        self.assertIn('<a href="mailto:tjoshi1@mail.yu.edu">', md)
        self.assertNotIn("[Website](", md)
        self.assertNotIn("[LinkedIn](", md)


if __name__ == "__main__":
    unittest.main()
