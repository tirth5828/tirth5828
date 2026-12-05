"""Contact: a telegram that types itself."""

from sections.common import typed_line
from svgkit import Theme, svg_document

W, H = 840, 230


def render(profile: dict, stats: dict, theme: Theme) -> str:
    t = theme
    paper = "#f3ead3" if t.name == "light" else "#1c2128"
    ink = "#3b2f1e" if t.name == "light" else t.fg
    body = [
        f'<rect x="60" y="14" width="{W - 120}" height="{H - 28}" rx="4" fill="{paper}" stroke="{t.warn}" stroke-width="2"/>',
        f'<rect x="68" y="22" width="{W - 136}" height="{H - 44}" rx="2" fill="none" stroke="{t.warn}" stroke-opacity="0.5" stroke-dasharray="6 4"/>',
        f'<text x="{W / 2}" y="52" text-anchor="middle" class="mono" font-size="15" letter-spacing="4" fill="{t.warn}">TELEGRAM · NEW YORK</text>',
        f'<line x1="90" y1="64" x2="{W - 90}" y2="64" stroke="{t.warn}" stroke-opacity="0.6"/>',
    ]
    css = []
    msg = [
        f"TO: YOU  FROM: {profile['name'].upper()}",
        "HELLO AND THANKS FOR STOPPING BY STOP",
        f"{profile['contact_line'].upper()} STOP",
        "WEBSITE LINKEDIN MEDIUM EMAIL ARE JUST BELOW STOP",
    ]
    delay = 0.4
    for i, line in enumerate(msg):
        dur = 0.035 * len(line)
        s, c = typed_line(f"m{i}", 92, 98 + 30 * i, line, 14, "mono", ink, paper, delay, dur)
        body.append(s)
        css.append(c)
        delay += dur + 0.25
    body.append(f'<text class="stamp sans" x="{W - 100}" y="{H - 30}" text-anchor="end" font-size="13" font-weight="700" fill="{t.accent2}" transform="rotate(-6 {W - 160} {H - 34})">DELIVERED ✓</text>')
    css.append(f".stamp{{animation:stamp .35s ease-out {delay:.2f}s both}}"
               "@keyframes stamp{from{opacity:0}to{opacity:1}}")
    desc = " ".join(msg)
    return svg_document(W, H, "".join(body), "".join(css), "Contact telegram", desc)
