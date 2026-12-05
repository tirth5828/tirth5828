"""Link buttons: small pill SVGs (dark + light) wrapped in real links in the README."""

from sections.common import CHAR_W
from svgkit import Theme, esc, svg_document

H = 36


def link_items(profile: dict) -> list[tuple[str, str, str]]:
    l = profile["links"]
    return [("website", "Website", l["website"]), ("linkedin", "LinkedIn", l["linkedin"]),
            ("medium", "Medium", l["medium"]), ("email", "Email", f"mailto:{l['email']}")]


def _icon(key: str, x: float, y: float, t: Theme) -> str:
    c = t.accent
    if key == "website":
        return (f'<circle cx="{x + 8}" cy="{y + 8}" r="7.5" fill="none" stroke="{c}" stroke-width="1.6"/>'
                f'<ellipse cx="{x + 8}" cy="{y + 8}" rx="3.2" ry="7.5" fill="none" stroke="{c}" stroke-width="1.3"/>'
                f'<line x1="{x + 0.5}" y1="{y + 8}" x2="{x + 15.5}" y2="{y + 8}" stroke="{c}" stroke-width="1.3"/>')
    if key == "linkedin":
        return (f'<rect x="{x}" y="{y}" width="16" height="16" rx="3" fill="{c}"/>'
                f'<text x="{x + 8}" y="{y + 12.5}" text-anchor="middle" class="sans" font-size="11" font-weight="700" fill="{t.panel}">in</text>')
    if key == "medium":
        return (f'<circle cx="{x + 4.5}" cy="{y + 8}" r="4.5" fill="{c}"/>'
                f'<ellipse cx="{x + 11.5}" cy="{y + 8}" rx="2.2" ry="4.3" fill="{c}"/>'
                f'<ellipse cx="{x + 15.2}" cy="{y + 8}" rx="0.8" ry="3.8" fill="{c}"/>')
    return (f'<rect x="{x}" y="{y + 2}" width="16" height="12" rx="2" fill="none" stroke="{c}" stroke-width="1.6"/>'
            f'<polyline points="{x + 0.8},{y + 3} {x + 8},{y + 9} {x + 15.2},{y + 3}" fill="none" stroke="{c}" stroke-width="1.6"/>')


def render_pill(key: str, label: str, theme: Theme) -> str:
    t = theme
    w = int(16 + 16 + 10 + len(label) * 14 * CHAR_W + 18)
    body = (f'<rect x="1" y="1" width="{w - 2}" height="{H - 2}" rx="{(H - 2) / 2}" fill="{t.panel}" '
            f'stroke="{t.muted}" stroke-opacity="0.45"/>'
            + _icon(key, 16, (H - 16) / 2, t)
            + f'<text x="42" y="{H / 2 + 5}" class="mono" font-size="14" font-weight="600" fill="{t.fg}">{esc(label)}</text>')
    return svg_document(w, H, body, "", f"{label} link", f"{label} button")
