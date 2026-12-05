import unittest
import xml.etree.ElementTree as ET

from svgkit import THEMES, contrast, esc, svg_document, truncate


class SvgKitTest(unittest.TestCase):
    def test_escape(self):
        self.assertEqual(esc('U&ME <a> "q"'), 'U&amp;ME &lt;a&gt; &quot;q&quot;')

    def test_truncate(self):
        self.assertEqual(truncate("abcdefghij", 6), "abcde…")
        self.assertEqual(truncate("abc", 6), "abc")

    def test_contrast(self):
        for t in THEMES.values():
            self.assertGreaterEqual(contrast(t.fg, t.bg), 4.5, t.name)
            self.assertGreaterEqual(contrast(t.muted, t.bg), 4.5, t.name)
            self.assertGreaterEqual(contrast(t.fg, t.panel), 4.5, t.name)

    def test_document_parses(self):
        doc = svg_document(840, 100, "<text>Malmö U&amp;ME</text>", "", "T", "D")
        ET.fromstring(doc)
        self.assertIn("prefers-reduced-motion", doc)
        self.assertNotIn("http", doc.replace('xmlns="http://www.w3.org/2000/svg"', ""))


if __name__ == "__main__":
    unittest.main()
