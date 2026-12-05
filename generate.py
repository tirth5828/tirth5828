"""Regenerate the profile: python generate.py [--offline] [--out DIR] [--cache FILE]."""

import argparse
import json
import os
import sys

from github_data import load_stats
from links import link_items, render_pill
from readme import SECTIONS, build_readme
from sections import contact, hero, hobbies, projects, receipt, research
from svgkit import THEMES

ROOT = os.path.dirname(os.path.abspath(__file__))
RENDER = {"hero": hero.render, "research": research.render, "projects": projects.render,
          "receipt": receipt.render, "hobbies": hobbies.render, "contact": contact.render}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--offline", action="store_true", help="use cache.json, no network")
    ap.add_argument("--out", default=ROOT, help="where to write README.md and assets/")
    ap.add_argument("--cache", default=os.path.join(ROOT, "cache.json"), help="GitHub stats cache (read and refreshed)")
    args = ap.parse_args(argv)

    with open(os.path.join(ROOT, "profile.json"), encoding="utf-8") as f:
        profile = json.load(f)
    try:
        stats, _ = load_stats(profile["username"], args.cache, offline=args.offline)
    except FileNotFoundError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2

    assets = os.path.join(args.out, "assets")
    os.makedirs(assets, exist_ok=True)
    for section in SECTIONS:
        for name, theme in THEMES.items():
            with open(os.path.join(assets, f"{section}-{name}.svg"), "w", encoding="utf-8", newline="\n") as f:
                f.write(RENDER[section](profile, stats, theme))
    for key, label, _ in link_items(profile):
        for name, theme in THEMES.items():
            with open(os.path.join(assets, f"link-{key}-{name}.svg"), "w", encoding="utf-8", newline="\n") as f:
                f.write(render_pill(key, label, theme))
    with open(os.path.join(args.out, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(build_readme(profile, stats))
    print(f"wrote README.md and {len(SECTIONS) * len(THEMES)} SVGs to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
