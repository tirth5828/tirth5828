import unittest
import xml.etree.ElementTree as ET

from sections import receipt
from sections.receipt import barcode
from svgkit import THEMES, esc
from tests.helpers import P


class ReceiptTest(unittest.TestCase):
    def test_barcode(self):
        b = barcode("Tirth Joshi")
        self.assertEqual(len(b), 40)
        self.assertEqual(b, barcode("Tirth Joshi"))
        self.assertTrue(set(b) <= {1, 2, 3})

    def test_receipt(self):
        stats = {"public_repos": 42, "languages": [["Python", 61], ["Jupyter Notebook", 20]]}
        for theme in THEMES.values():
            svg = receipt.render(P, stats, theme)
            ET.fromstring(svg)
            for e in P["experience"]:
                self.assertIn(esc(e["org"]), svg)
            for n in P["numbers"]:
                self.assertIn(esc(n["value"]), svg)
            for s in ["42", "Python", "61%", "TOTAL", "1 good hire"]:
                self.assertIn(s, svg)


if __name__ == "__main__":
    unittest.main()
