import json
import os
import unittest
import urllib.error

from github_data import load_stats, summarize
from tests.helpers import tempdir

REPOS = (
    [{"fork": False, "archived": False, "language": "Python"}] * 3
    + [{"fork": False, "archived": False, "language": "Jupyter Notebook"}]
    + [
        {"fork": True, "archived": False, "language": "C"},
        {"fork": False, "archived": True, "language": "Java"},
        {"fork": False, "archived": False, "language": None},
    ]
)


class GithubDataTest(unittest.TestCase):
    def setUp(self):
        self.cache_path = os.path.join(tempdir(), "cache.json")

    def test_summarize(self):
        s = summarize(REPOS)
        self.assertEqual(s["public_repos"], 5)
        self.assertEqual(s["languages"][0], ["Python", 75])

    def test_fallback_on_error(self):
        with open(self.cache_path, "w", encoding="utf-8") as f:
            json.dump({"public_repos": 9, "languages": [["Python", 60]], "fetched_at": "x"}, f)

        def boom(user, timeout=10.0):
            raise urllib.error.URLError("down")

        stats, cached = load_stats("u", self.cache_path, fetch=boom)
        self.assertTrue(cached)
        self.assertEqual(stats["public_repos"], 9)

    def test_offline_uses_cache_without_fetching(self):
        with open(self.cache_path, "w", encoding="utf-8") as f:
            json.dump({"public_repos": 7, "languages": [], "fetched_at": "x"}, f)

        def never(user, timeout=10.0):
            raise AssertionError("fetch must not run offline")

        stats, cached = load_stats("u", self.cache_path, fetch=never, offline=True)
        self.assertTrue(cached)
        self.assertEqual(stats["public_repos"], 7)

    def test_success_writes_cache(self):
        stats, cached = load_stats("u", self.cache_path, fetch=lambda user, timeout=10.0: REPOS)
        self.assertFalse(cached)
        with open(self.cache_path, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["public_repos"], 5)


if __name__ == "__main__":
    unittest.main()
