import unittest

from tests.helpers import load_profile


class ProfileShapeTest(unittest.TestCase):
    def test_profile_shape(self):
        p = load_profile()
        self.assertEqual(p["roles"], ["researcher", "builder", "ham radio operator", "archer"])
        self.assertEqual(len(p["hobbies"]), 7)
        self.assertEqual(
            {h["key"] for h in p["hobbies"]},
            {"radio", "archery", "spanish", "books", "chess", "basketball", "onetoworld"},
        )
        self.assertTrue(all(pr["status"] in ("LANDED", "ON TIME") for pr in p["projects"]))
        self.assertEqual(len(p["projects"]), 7)
        self.assertEqual(len(p["wip"]), 3)


if __name__ == "__main__":
    unittest.main()
