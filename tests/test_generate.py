import json
import os
import unittest
import xml.etree.ElementTree as ET

import generate
from readme import SECTIONS
from tests.helpers import P, STATS, tempdir

THEMES_ = ("dark", "light")


def out_with_cache() -> str:
    out = tempdir()
    with open(os.path.join(out, "cache.json"), "w", encoding="utf-8") as f:
        json.dump(dict(STATS, fetched_at="2026-12-05T00:00:00Z"), f)
    return out


def run(out: str) -> int:
    return generate.main(["--offline", "--out", out, "--cache", os.path.join(out, "cache.json")])


class GenerateTest(unittest.TestCase):
    def test_end_to_end(self):
        out = out_with_cache()
        self.assertEqual(run(out), 0)
        for s in SECTIONS:
            for t in THEMES_:
                f = os.path.join(out, "assets", f"{s}-{t}.svg")
                ET.parse(f)
                self.assertLess(os.path.getsize(f), 100_000)
        with open(os.path.join(out, "README.md"), encoding="utf-8") as f:
            md = f.read()
        for s in SECTIONS:
            self.assertEqual(md.count(f'srcset="assets/{s}-dark.svg"'), 1, s)
        urls = [P["links"]["website"], P["links"]["linkedin"], P["links"]["medium"]]
        urls += [l["url"] for p in P["papers"] for l in p["links"]] + [pr["url"] for pr in P["projects"]]
        for url in urls:
            self.assertIn(url, md)
        for w in P["wip"]:
            self.assertIn(w["title"], md)

    def test_deterministic(self):
        a, b = out_with_cache(), out_with_cache()
        run(a)
        run(b)
        rels = ["README.md"] + [f"assets/{s}-{t}.svg" for s in SECTIONS for t in THEMES_]
        for rel in rels:
            with open(os.path.join(a, rel), "rb") as fa, open(os.path.join(b, rel), "rb") as fb:
                self.assertEqual(fa.read(), fb.read(), rel)


    def test_default_cache_is_repo_root(self):
        self.assertEqual(generate.main(["--offline", "--out", tempdir()]), 0)

    def test_no_cache_anywhere_exits_2(self):
        out = tempdir()
        self.assertEqual(generate.main(["--offline", "--out", out, "--cache", os.path.join(out, "nope.json")]), 2)

    def test_extras_have_their_own_label(self):
        out = out_with_cache()
        run(out)
        with open(os.path.join(out, "README.md"), encoding="utf-8") as f:
            md = f.read()
        label = md.index("**Selections, reviewing and writing**")
        self.assertLess(md.index(P["wip"][-1]["title"]), label)
        self.assertLess(label, md.index(P["extras"][0]))

    def test_paper_line_punctuation(self):
        out = out_with_cache()
        run(out)
        with open(os.path.join(out, "README.md"), encoding="utf-8") as f:
            md = f.read()
        self.assertIn("*Compositional Non-face Re-identification Pressure Under Cumulative Vision Releases.* Tirth Joshi, Honggang Wang.", md)
        self.assertIn("Tirth Joshi. Also presented at DuckAI 2025", md)


if __name__ == "__main__":
    unittest.main()
