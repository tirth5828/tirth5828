"""Hero: a terminal window that types itself."""

from sections.common import CHAR_W, typed_line
from svgkit import Theme, esc, svg_document

W, H = 840, 290
SLOT = 3.0  # seconds each role stays on screen in the loop


def _roles_loop(roles: list[str], x: float, y: float, size: float, theme: Theme, start: float) -> tuple[str, str]:
    cycle = SLOT * len(roles)
    active = 100 / len(roles)
    parts, css = [], []
    for k, role in enumerate(roles):
        width = len(role) * size * CHAR_W + 4
        n = max(len(role), 1)
        delay = start + SLOT * k
        parts.append(
            f'<g class="role r{k}" opacity="0">'
            f'<text x="{x}" y="{y}" class="mono" font-size="{size}" fill="{theme.accent2}">{esc(role)}</text>'
            f'<g class="tw{k}"><rect x="{x - 1}" y="{y - size}" width="2" height="{size * 1.3:.1f}" fill="{theme.fg}"/>'
            f'<rect x="{x + 2}" y="{y - size}" width="{width:.1f}" height="{size * 1.4:.1f}" fill="{theme.panel}"/></g></g>'
        )
        t1, t2, t3 = active * 0.35, active * 0.75, active * 0.95
        css.append(
            f".r{k}{{animation:r{k} {cycle}s linear {delay:.2f}s infinite}}"
            f"@keyframes r{k}{{0%,{active:.2f}%{{opacity:1}}{active + 0.01:.2f}%,100%{{opacity:0}}}}"
            f".tw{k}{{animation:tw{k} {cycle}s steps({n},end) {delay:.2f}s infinite}}"
            f"@keyframes tw{k}{{0%{{transform:translate(0px,0px)}}{t1:.2f}%,{t2:.2f}%{{transform:translate({width:.1f}px,0px)}}"
            f"{t3:.2f}%,100%{{transform:translate(0px,0px)}}}}"
        )
    joined = " · ".join(roles)
    parts.append(f'<text class="joined mono" x="{x}" y="{y}" font-size="{size}" fill="{theme.accent2}">{esc(joined)}</text>')
    css.append(".joined{animation:hide 1s linear infinite}@keyframes hide{from,to{opacity:0}}")
    return "".join(parts), "".join(css)


def render(profile: dict, stats: dict, theme: Theme) -> str:
    t = theme
    body, css = [], []
    body.append(f'<rect x="10" y="10" width="{W - 20}" height="{H - 20}" rx="12" fill="{t.panel}" stroke="{t.muted}" stroke-opacity="0.35"/>')
    for i, col in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        body.append(f'<circle cx="{34 + 20 * i}" cy="32" r="6" fill="{col}"/>')
    body.append(f'<text x="{W / 2}" y="37" text-anchor="middle" class="mono" font-size="12" fill="{t.muted}">{esc(profile["username"])} — ~/profile</text>')

    status = profile["status"]
    head, _, tail = status.rpartition(" · ")
    lines = [
        # (uid, x, y, text, size, cls, fill, delay, dur)
        ("a", 34, 72, "$ whoami", 15, "mono", t.muted, 0.3, 0.6),
        ("b", 34, 106, profile["name"], 26, "sans b", t.fg, 1.0, 0.5),
        ("c", 34, 142, "$ cat about.txt", 15, "mono", t.muted, 1.7, 0.7),
        ("d", 34, 168, profile["tagline"], 14, "mono", t.fg, 2.5, 2.0),
        ("e", 34, 204, "$ echo $ROLE", 15, "mono", t.muted, 4.7, 0.6),
    ]
    for uid, x, y, text, size, cls, fill, delay, dur in lines:
        s, c = typed_line(uid, x, y, text, size, cls, fill, t.panel, delay, dur)
        body.append(s)
        css.append(c)
    roles_svg, roles_css = _roles_loop(profile["roles"], 160, 204, 15, t, 5.4)
    body.append(f'<g class="rolesin">{roles_svg}</g>')
    css.append(roles_css + ".rolesin{animation:rolesin .3s linear 5.4s both}@keyframes rolesin{from{opacity:0}to{opacity:1}}")
    for uid, y, text in (("f", 240, head), ("g", 260, tail)):
        s, c = typed_line(uid, 34, y, text, 12, "mono", t.muted, t.panel, 5.6 if uid == "f" else 6.6, 1.0)
        body.append(s)
        css.append(c)
    css.append(".b{font-weight:700}")
    desc = f'{profile["name"]}. {profile["tagline"]} Roles: {", ".join(profile["roles"])}. {status}.'
    return svg_document(W, H, "".join(body), "".join(css), f'{profile["name"]}: terminal intro', desc)
