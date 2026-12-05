"""Hobbies: seven tiles, each with its own small animation."""

from sections.common import fade_in
from svgkit import Theme, esc, svg_document

W = 840
TILE_W, TILE_H, GAP = 192, 228, 12
UNIT = 0.085  # seconds per Morse unit, as on the website

MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....",
    "I": "..", "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.",
    "Q": "--.-", "R": ".-.", "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..", "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
}


def morse_timeline(text: str) -> list[tuple[bool, int]]:
    letters = [c for c in text.upper() if c in MORSE]
    out: list[tuple[bool, int]] = []
    for li, ch in enumerate(letters):
        for si, sym in enumerate(MORSE[ch]):
            out.append((True, 1 if sym == "." else 3))
            if si < len(MORSE[ch]) - 1:
                out.append((False, 1))
        if li < len(letters) - 1:
            out.append((False, 3))
    out.append((False, 7))
    return out


def _wrap(text: str, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + ([cur] if cur else [])


def _radio(cx, cy, t, profile):
    tl = morse_timeline(profile["callsign"])
    total = sum(u for _, u in tl)
    frames, acc = [], 0
    for on, u in tl:
        frames.append(f"{100 * acc / total:.2f}%{{opacity:{1 if on else 0.12}}}")
        acc += u
    code = " ".join(MORSE[c] for c in profile["callsign"])
    svg = (f'<circle cx="{cx}" cy="{cy - 14}" r="22" fill="{t.warn}" opacity="0.18"/>'
           f'<circle class="lamp" cx="{cx}" cy="{cy - 14}" r="14" fill="{t.warn}"/>'
           f'<text x="{cx}" y="{cy + 26}" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="{t.fg}">{esc(profile["callsign"])}</text>'
           f'<text x="{cx}" y="{cy + 44}" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="{t.muted}">{esc(code)}</text>')
    css = (f".lamp{{animation:lamp {total * UNIT:.2f}s step-end infinite}}"
           f"@keyframes lamp{{{''.join(frames)}100%{{opacity:.12}}}}")
    return svg, css


def _archery(cx, cy, t, profile):
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>' for r, c in
                    ((40, "#e6edf3" if t.name == "dark" else "#ffffff"), (32, "#1f2328"), (24, "#3a7bd5"),
                     (16, "#e5534b"), (8, "#f2cc60")))
    arrows, css = [], []
    for i, (dx, dy) in enumerate(((2, -3), (-6, 5), (9, 7))):
        x, y = cx + dx, cy + dy
        arrows.append(f'<g class="ar{i}"><line x1="{x}" y1="{y}" x2="{x + 30}" y2="{y - 18}" stroke="{t.fg}" stroke-width="2.5"/>'
                      f'<path d="M{x + 26},{y - 22} l8,0 l-4,8 z" fill="{t.accent2}"/></g>')
        css.append(f".ar{i}{{animation:ar .45s cubic-bezier(.2,.8,.3,1) {1.0 + 0.6 * i:.2f}s both}}")
    css.append("@keyframes ar{from{opacity:0;transform:translate(70px,-42px)}to{opacity:1}}")
    return rings + "".join(arrows), "".join(css)


def _spanish(cx, cy, t, profile):
    card = f'<rect x="{cx - 70}" y="{cy - 34}" width="140" height="68" rx="8" fill="{t.bg}" stroke="{t.accent}"/>'
    svg = (card + f'<text class="es-front sans" x="{cx}" y="{cy + 5}" text-anchor="middle" font-size="15" fill="{t.fg}" opacity="0">Nice to meet you</text>'
           f'<text class="es-back sans" x="{cx}" y="{cy + 6}" text-anchor="middle" font-size="19" font-weight="700" fill="{t.accent}">Mucho gusto</text>')
    css = (".es-front,.es-back{transform-box:fill-box;transform-origin:center}"
           ".es-front{animation:esf 3s linear .6s both}@keyframes esf{0%,60%{opacity:1;transform:scaleX(1)}75%,100%{opacity:0;transform:scaleX(0)}}"
           ".es-back{animation:esb 3s linear .6s both}@keyframes esb{0%,75%{opacity:0;transform:scaleX(0)}90%{opacity:1;transform:scaleX(1)}}")
    return svg, css


def _books(cx, cy, t, profile):
    title_lines = _wrap(profile["book"]["title"], 16)
    lines = "".join(f'<text x="{cx + 6}" y="{cy - 22 + 15 * i}" text-anchor="middle" class="sans" font-size="11" font-weight="700" fill="#f4efe4">{esc(s)}</text>'
                    for i, s in enumerate(title_lines))
    svg = (f'<g class="book"><rect x="{cx - 50}" y="{cy - 44}" width="112" height="88" rx="4" fill="#7a3e2b"/>'
           f'<rect x="{cx - 50}" y="{cy - 44}" width="10" height="88" rx="2" fill="#5a2c1f"/>{lines}'
           f'<text x="{cx + 6}" y="{cy + 34}" text-anchor="middle" class="sans" font-size="10" fill="#e9d8c4">{esc(profile["book"]["author"])}</text></g>'
           )
    css = ".book{animation:book .6s ease-out .8s both}@keyframes book{from{opacity:0;transform:translate(0px,12px)}}"
    return svg, css


def _chess(cx, cy, t, profile):
    s = 20
    light, dark = ("#eeeed2", "#769656")
    squares = "".join(f'<rect x="{cx - 2 * s + c * s}" y="{cy - 2 * s + r * s}" width="{s}" height="{s}" fill="{light if (r + c) % 2 == 0 else dark}"/>'
                      for r in range(4) for c in range(4))
    king = f'<text x="{cx - 2 * s + 0.5 * s}" y="{cy - 2 * s + 0.82 * s}" text-anchor="middle" font-size="17" fill="#1f2328">♚</text>'
    rook = f'<text x="{cx - 2 * s + 3.5 * s}" y="{cy - 2 * s + 0.82 * s}" text-anchor="middle" font-size="17" fill="#ffffff" stroke="#1f2328" stroke-width="0.6">♖</text>'
    wking = f'<text x="{cx - 2 * s + 1.5 * s}" y="{cy - 2 * s + 2.82 * s}" text-anchor="middle" font-size="17" fill="#ffffff" stroke="#1f2328" stroke-width="0.6">♔</text>'
    svg = (squares + king + wking + f'<g class="rook">{rook}</g>'
           f'<text class="mate mono" x="{cx + 2 * s + 6}" y="{cy - 2 * s + 15}" font-size="13" font-weight="700" fill="{t.accent2}">#</text>')
    css = (f".rook{{animation:rook .8s ease-in-out 1.2s both}}@keyframes rook{{from{{transform:translate(0px,{3 * s}px)}}}}"
           + fade_in("mate", 2.1, 0.3))
    return svg, css


def _basketball(cx, cy, t, profile):
    hoop_x, hoop_y = cx + 40, cy - 22
    svg = (f'<rect x="{hoop_x + 18}" y="{hoop_y - 30}" width="5" height="44" fill="{t.muted}"/>'
           f'<line x1="{hoop_x - 14}" y1="{hoop_y}" x2="{hoop_x + 18}" y2="{hoop_y}" stroke="#e5534b" stroke-width="3"/>'
           f'<path d="M{hoop_x - 12},{hoop_y} l5,16 h14 l5,-16" fill="none" stroke="{t.muted}" stroke-width="1"/>'
           f'<g class="bx"><g class="by"><circle cx="{hoop_x + 2}" cy="{hoop_y + 5}" r="9" fill="#e0823d"/>'
           f'<path d="M{hoop_x - 7},{hoop_y + 5} h18 M{hoop_x + 2},{hoop_y - 4} v18" stroke="#5a2c1f" stroke-width="1"/></g></g>'
           f'<line x1="{cx - 70}" y1="{cy + 40}" x2="{cx + 70}" y2="{cy + 40}" stroke="{t.muted}" stroke-opacity="0.5"/>')
    css = (".bx{animation:bx 1.2s linear 1s both}@keyframes bx{from{transform:translate(-110px,0px)}}"
           ".by{animation:by 1.2s 1s both}@keyframes by{0%{transform:translate(0px,48px);animation-timing-function:ease-out}"
           "55%{transform:translate(0px,-34px);animation-timing-function:ease-in}100%{transform:translate(0px,0px)}}")
    return svg, css


def _onetoworld(cx, cy, t, profile):
    r = 38
    svg = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t.accent}" fill-opacity="0.15" stroke="{t.accent}" stroke-width="1.5"/>'
           f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 0.45}" ry="{r}" fill="none" stroke="{t.accent}" stroke-opacity="0.6"/>'
           f'<line x1="{cx - r}" y1="{cy}" x2="{cx + r}" y2="{cy}" stroke="{t.accent}" stroke-opacity="0.6"/>'
           f'<path d="M{cx - r * 0.9},{cy - r * 0.45} Q{cx},{cy - r * 0.62} {cx + r * 0.9},{cy - r * 0.45}" fill="none" stroke="{t.accent}" stroke-opacity="0.6"/>'
           f'<g class="pin"><path d="M{cx - 12},{cy - 14} c0,-9 14,-9 14,0 c0,7 -7,12 -7,16 c0,-4 -7,-9 -7,-16 z" fill="{t.accent2}"/>'
           f'<circle cx="{cx - 5}" cy="{cy - 14}" r="2.5" fill="{t.bg}"/></g>'
           f'<text x="{cx + 10}" y="{cy - 10}" class="sans" font-size="10" font-weight="700" fill="{t.fg}">NYC</text>')
    css = ".pin{animation:pin .7s cubic-bezier(.3,1.6,.5,1) 1.1s both}@keyframes pin{from{opacity:0;transform:translate(0px,-34px)}}"
    return svg, css


DRAW = {"radio": _radio, "archery": _archery, "spanish": _spanish, "books": _books,
        "chess": _chess, "basketball": _basketball, "onetoworld": _onetoworld}


def _positions(n: int) -> list[tuple[float, float]]:
    rows = [list(range(min(4, n)))]
    if n > 4:
        rows.append(list(range(4, n)))
    pos = []
    for r, idxs in enumerate(rows):
        row_w = len(idxs) * TILE_W + (len(idxs) - 1) * GAP
        x0 = (W - row_w) / 2
        for j, _ in enumerate(idxs):
            pos.append((x0 + j * (TILE_W + GAP), 16 + r * (TILE_H + GAP)))
    return pos


def render(profile: dict, stats: dict, theme: Theme) -> str:
    t = theme
    tiles = profile["hobbies"]
    body, css = [], []
    for i, (h, (x, y)) in enumerate(zip(tiles, _positions(len(tiles)))):
        cls = f"tile{i}"
        icon, icss = DRAW[h["key"]](x + TILE_W / 2, y + 68, t, profile)
        text_lines = "".join(f'<text x="{x + 16}" y="{y + 160 + 15 * k}" class="sans" font-size="11.5" fill="{t.muted}">{esc(s)}</text>'
                             for k, s in enumerate(_wrap(h["text"], 31)[:5]))
        body.append(f'<g class="{cls}"><rect x="{x}" y="{y}" width="{TILE_W}" height="{TILE_H}" rx="12" fill="{t.panel}" stroke="{t.muted}" stroke-opacity="0.3"/>'
                    f'{icon}<text x="{x + 16}" y="{y + 140}" class="sans" font-size="15" font-weight="700" fill="{t.fg}">{esc(h["title"])}</text>{text_lines}</g>')
        css.append(fade_in(cls, 0.1 * i, 0.4) + icss)
    rows = 2 if len(tiles) > 4 else 1
    h_total = 16 + rows * TILE_H + (rows - 1) * GAP + 16
    desc = "Hobbies: " + "; ".join(f"{h['title']}: {h['text']}" for h in tiles)
    return svg_document(W, h_total, "".join(body), "".join(css), "Off the clock: hobbies", desc)
