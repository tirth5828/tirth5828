"""Builds README.md: one <picture> per section, then real Markdown links."""

from links import link_items

SECTIONS = ["hero", "research", "projects", "receipt", "hobbies", "contact"]

ALT = {
    "hero": "A terminal types: whoami, Tirth Joshi, and what I work on.",
    "research": "A profile card dissolves as a bar fills to 97% forgotten; a residual audit lists the papers and awards that survived.",
    "projects": "An airport departures board listing my projects, their venues and status.",
    "receipt": "A New York deli receipt itemising my roles, the A&A platform numbers and my GitHub stats.",
    "hobbies": "Seven tiles: ham radio, archery, Spanish, books, chess, basketball and One To World.",
    "contact": "A telegram: ask me about math, poetry, or where to find good food in New York.",
}


def picture(section: str) -> str:
    return (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark)" srcset="assets/{section}-dark.svg">\n'
        f'  <img src="assets/{section}-light.svg" alt="{ALT[section]}" width="100%">\n'
        "</picture>"
    )


def _links_line(profile: dict) -> str:
    """A centred row of pill buttons, each a real link around a themed image."""
    rows = []
    for key, label, url in link_items(profile):
        rows.append(f'<a href="{url}"><picture><source media="(prefers-color-scheme: dark)" '
                    f'srcset="assets/link-{key}-dark.svg"><img src="assets/link-{key}-light.svg" '
                    f'alt="{label}" height="36"></picture></a>')
    return '<p align="center">\n' + "\n".join(rows) + "\n</p>"


def _paper(p: dict) -> str:
    award = f" **{p['award']}.**" if p.get("award") else ""
    links = " · ".join(f"[{x['label']}]({x['url']})" for x in p["links"])
    title = p["title"] if p["title"][-1] in ".?!" else p["title"] + "."
    where = p["where"][:1].upper() + p["where"][1:]
    head = f"- **{p['venue']}.**{award} *{title}* {p['authors']}. {where}."
    return head + (f"<br>{links}" if links else "")


def build_readme(profile: dict, stats: dict) -> str:
    out = [picture("hero"), "", _links_line(profile), "", "## Research", "", picture("research"), ""]
    out += [_paper(p) for p in profile["papers"]]
    out += ["", "**Work in progress**", ""]
    out += [f"- **{w['area']}.** *{w['title']}.* {w['note']}" for w in profile["wip"]]
    out += ["", "**Selections, reviewing and writing**", ""] + [f"- {e}" for e in profile["extras"]]
    out += ["", "## Projects", "", picture("projects"), "", "| Repository | What it is |", "| --- | --- |"]
    out += [f"| [{p['repo']}]({p['url']}) | {p['description']} |" for p in profile["projects"]]
    out += ["", "## Experience", "", picture("receipt"), ""]
    out += [f"- **{e['role']}**, {e['org']} ({e['years']}). {e['line']}" for e in profile["experience"]]
    out += ["", "## Off the clock", "", picture("hobbies"), ""]
    out += [f"- **{h['title']}.** {h['text']}" for h in profile["hobbies"]]
    out += ["", "## Say hello", "", picture("contact"), "", _links_line(profile), ""]
    return "\n".join(out)
