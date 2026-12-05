"""Projects: an airport departures board whose flaps settle row by row."""

from svgkit import Theme, esc, svg_document, truncate

W = 840
SIZE, PITCH = 14, 11.0
COLS = [("PROJECT", 28, 30), ("DESTINATION", 18, 370), ("STATUS", 7, 640)]


def _cells(x: float, y: float, n: int, fill: str) -> str:
    return "".join(f'<rect x="{x + i * PITCH - 1.5:.1f}" y="{y - SIZE - 3}" width="{PITCH - 1.5:.1f}" '
                   f'height="{SIZE + 8}" rx="1.5" fill="{fill}"/>' for i in range(n))


def palette(theme: Theme) -> dict:
    """The board stays dark in both themes, so it carries its own colours."""
    dark = theme.name == "dark"
    return {"board": "#0b0e13" if dark else "#1f2328", "cell": "#1c222b" if dark else "#2d333b",
            "text": "#f0e6c8", "landed": "#3fb950", "ontime": "#d29922"}


def render(profile: dict, stats: dict, theme: Theme) -> str:
    t = theme
    pal = palette(t)
    board, cell, text = pal["board"], pal["cell"], pal["text"]
    rows = profile["projects"]
    h = 104 + 38 * len(rows) + 24
    body = [f'<rect x="10" y="10" width="{W - 20}" height="{h - 20}" rx="12" fill="{board}"/>',
            f'<text x="30" y="52" class="sans" font-size="24" font-weight="700" fill="{text}">✈ DEPARTURES</text>',
            f'<text x="{W - 30}" y="52" text-anchor="end" class="mono" font-size="12" fill="#9da7b3">'
            f'GATE {esc(profile["username"].upper())} · ALL TIMES ARE NOW</text>']
    for label, _, x in COLS:
        body.append(f'<text x="{x}" y="86" class="mono" font-size="11" letter-spacing="2" fill="#9da7b3">{label}</text>')
    css = [".f{transform-box:fill-box;transform-origin:center;animation:flip .5s steps(4,end) both}"
           "@keyframes flip{0%{transform:scaleY(.05)}35%{transform:scaleY(1)}55%{transform:scaleY(.2)}100%{transform:scaleY(1)}}"]
    for r, pr in enumerate(rows):
        y = 120 + 38 * r
        status_fill = pal["landed"] if pr["status"] == "LANDED" else pal["ontime"]
        values = [truncate(pr["repo"].upper(), 28), truncate(pr["destination"].upper(), 18), pr["status"]]
        for c, ((_, n, x), value) in enumerate(zip(COLS, values)):
            body.append(_cells(x, y, n, cell))
            fill = status_fill if c == 2 else text
            delay = 0.3 + 0.35 * r + 0.15 * c
            body.append(f'<text class="f mono" x="{x}" y="{y}" font-size="{SIZE}" letter-spacing="{PITCH - SIZE * 0.6:.2f}" '
                        f'fill="{fill}" style="animation-delay:{delay:.2f}s">{esc(value)}</text>')
    desc = "Departures board of projects: " + "; ".join(
        f"{p['repo']} to {p['destination']}, {p['status']}" for p in rows) + "."
    return svg_document(W, h, "".join(body), "".join(css), "Projects: departures board", desc)
