"""Experience and numbers: an NYC deli receipt that prints line by line."""

import hashlib

from svgkit import Theme, esc, svg_document

W = 840
COLS = 44          # characters per receipt line
SIZE, LH = 13, 21  # font size, line height
PAPER_W = 400


def barcode(seed_text: str, bars: int = 40) -> list[int]:
    digest = hashlib.sha256(seed_text.encode("utf-8")).digest()
    return [digest[i % len(digest)] % 3 + 1 for i in range(bars)]


def _leader(left: str, right: str) -> str:
    dots = max(COLS - len(left) - len(right) - 2, 2)
    return f"{left} {'.' * dots} {right}"


def _lines(profile: dict, stats: dict) -> list[tuple[str, str]]:
    """(kind, text) pairs; kind picks the style."""
    out = [("title", "TIRTH'S DELI · NYC"), ("sub", f"order #{profile['username']} · made fresh"), ("rule", "")]
    out.append(("head", "EXPERIENCE"))
    for e in profile["experience"]:
        out.append(("item", _leader(f"1x {e['role']}", e["years"])))
        out.append(("note", f"   {e['org']}"))
    out.append(("rule", ""))
    out.append(("head", "HOUSE SPECIAL: THE A&A PLATFORM"))
    for n in profile["numbers"]:
        label = n["label"].replace(" on the A&A platform", "")
        out.append(("item", _leader(label, n["value"])))
    out.append(("rule", ""))
    out.append(("head", "FROM THE GITHUB COUNTER"))
    out.append(("item", _leader("public repos", str(stats["public_repos"]))))
    for name, pct in stats["languages"]:
        out.append(("item", _leader(name, f"{pct}%")))
    out.append(("note", "   languages by share of repos"))
    out.append(("rule", ""))
    out.append(("total", _leader("TOTAL", "1 good hire")))
    return out


def render(profile: dict, stats: dict, theme: Theme) -> str:
    t = theme
    paper = "#fbf8f1" if t.name == "light" else "#f4efe4"
    ink, faint = "#24211c", "#6b645a"
    lines = _lines(profile, stats)
    x0 = (W - PAPER_W) / 2
    top = 26
    paper_h = 40 + LH * len(lines) + 90
    h = top + paper_h + 30
    zig = " ".join(f"{x0 + i * 10:.0f},{top + paper_h + (6 if i % 2 else 0)}" for i in range(PAPER_W // 10 + 1))
    body = [f'<polygon points="{x0},{top} {x0 + PAPER_W},{top} {" ".join(reversed(zig.split()))}" '
            f'fill="{paper}" stroke="{t.muted}" stroke-opacity="0.4"/>']
    css = [".p{animation:p .25s ease-out both}@keyframes p{from{opacity:0;transform:translate(0px,-4px)}}"]
    tx = x0 + 22
    for i, (kind, text) in enumerate(lines):
        y = top + 34 + LH * i
        delay = 0.3 + 0.11 * i
        style = f'style="animation-delay:{delay:.2f}s"'
        if kind == "rule":
            body.append(f'<line class="p" {style} x1="{tx}" y1="{y - 5}" x2="{x0 + PAPER_W - 22}" y2="{y - 5}" '
                        f'stroke="{faint}" stroke-dasharray="4 3"/>')
            continue
        attrs = {"title": (f'x="{W / 2}" text-anchor="middle" font-size="17" font-weight="700"', ink),
                 "sub": (f'x="{W / 2}" text-anchor="middle" font-size="12"', faint),
                 "head": (f'x="{tx}" font-size="{SIZE}" font-weight="700"', ink),
                 "item": (f'x="{tx}" font-size="{SIZE}"', ink),
                 "note": (f'x="{tx}" font-size="12"', faint),
                 "total": (f'x="{tx}" font-size="{SIZE + 1}" font-weight="700"', ink)}[kind]
        body.append(f'<text class="p mono" {style} {attrs[0]} y="{y}" fill="{attrs[1]}" xml:space="preserve">{esc(text)}</text>')
    by = top + 34 + LH * len(lines) + 4
    bx = tx
    bars = []
    for i, wdt in enumerate(barcode(profile["name"])):
        if i % 2 == 0:
            bars.append(f'<rect x="{bx:.1f}" y="{by}" width="{wdt * 1.6:.1f}" height="36" fill="{ink}"/>')
        bx += wdt * 1.6 + 1.2
    bdelay = 0.3 + 0.11 * len(lines)
    body.append(f'<g class="p" style="animation-delay:{bdelay:.2f}s">{"".join(bars)}</g>')
    body.append(f'<text class="p mono" style="animation-delay:{bdelay + 0.2:.2f}s" x="{W / 2}" y="{by + 58}" '
                f'text-anchor="middle" font-size="12" fill="{faint}">thank you, come again</text>')
    desc = "Receipt: " + "; ".join(text.strip() for kind, text in lines if text) + "."
    return svg_document(W, int(h), "".join(body), "".join(css), "Experience and numbers: a deli receipt", desc)
