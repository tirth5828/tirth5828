import json
import os
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_profile() -> dict:
    with open(os.path.join(ROOT, "profile.json"), encoding="utf-8") as f:
        return json.load(f)


def tempdir() -> str:
    return tempfile.mkdtemp(prefix="profile-test-")


P = load_profile()
STATS = {
    "public_repos": 42,
    "languages": [["Python", 61], ["Jupyter Notebook", 20], ["JavaScript", 9], ["Java", 5]],
}
