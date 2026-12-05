"""Research: a profile card that 'unlearns' itself, then a residual audit. Loops."""

import random

from sections.common import CHAR_W, loop_anim
from svgkit import Theme, esc, svg_document, truncate_words

W = 840
AUDIT_SIZE = 13
COL_X = (34, 430)
NOISE = "░▒▓"
DISSOLVE_START, DISSOLVE_LEN = 2.0, 3.5
PERIOD = 15.0
RESET = (13.6, 14.6)  # everything returns to the start state here, then replays


def dissolve_order(text: str, seed: int = 5828) -> list[int]:
    order = list(range(len(text)))
    random.Random(f"{seed}:{text}").shuffle(order)
    return order


def _dissolving_line(text: str, x: float, y: float, size: float, fill: str, noise_fill: str,
                     seed: int, buckets: set) -> str:
    """Each character fades to a noise glyph at a time from dissolve_order, bucketed to 0.1 s."""
    order = dissolve_order(text, seed)
    rank = {idx: r for r, idx in enumerate(order)}
    rng = random.Random(f"glyph:{seed}:{text}")
    step = DISSOLVE_LEN / max(len(text), 1)
    cw = size * CHAR_W
    out = []
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        b = round((DISSOLVE_START + rank[i] * step) * 10)
        buckets.add(b)
        cx = x + i * cw
        out.append(f'<text class="o mono o{b}" x="{cx:.1f}" y="{y}" font-size="{size}" fill="{fill}">{esc(ch)}</text>'
                   f'<text class="n mono n{b}" x="{cx:.1f}" y="{y}" font-size="{size}" fill="{noise_fill}">{rng.choice(NOISE)}</text>')
    return "".join(out)


def _audit_items(profile: dict) -> tuple[list[str], list[str]]:
    left = [f"{p['venue']} · {p['award']}" if p.get("award") else p["venue"] for p in profile["papers"]]
    right = list(profile["extras"])
    return left, right


def _fade(cls: str, start: float, dur: float = 0.5) -> str:
    return loop_anim(cls, PERIOD, start, start + dur, "opacity:0", "opacity:1", RESET)


def _col_cap(x: float, right_edge: float) -> int:
    """Characters that fit between x and right_edge after the '✓ ' prefix."""
    return int((right_edge - x) / (AUDIT_SIZE * CHAR_W)) - 2


def render(profile: dict, stats: dict, theme: Theme) -> str:
    t = theme
    body, css = [], []
    left, right = _audit_items(profile)
    top = 248
    py = top + 30 + 24 * max(len(left), len(right)) + 22
    H = py + 62
    body.append(f'<rect x="10" y="10" width="{W - 20}" height="{H - 20}" rx="12" fill="{t.panel}" stroke="{t.muted}" stroke-opacity="0.35"/>')

    cmd = f"$ unlearn --target {profile['username']} --method everything"
    cmd_w = len(cmd) * 14 * CHAR_W + 4
    body.append(f'<text x="34" y="44" class="mono" font-size="14" fill="{t.muted}">{esc(cmd)}</text>'
                f'<clipPath id="panel"><rect x="10" y="10" width="{W - 20}" height="{H - 20}" rx="12"/></clipPath>'
                f'<g clip-path="url(#panel)"><rect class="cmd" x="33" y="30" width="{cmd_w:.1f}" height="20" fill="{t.panel}" '
                f'transform="translate({cmd_w:.1f} 0)"/></g>')
    css.append(loop_anim("cmd", PERIOD, 0.2, 1.2, "transform:translate(0px,0px)",
                         f"transform:translate({cmd_w:.1f}px,0px)", RESET, f"steps({len(cmd)},end)"))

    card = [(profile["name"], 30, 96), ("MS in AI · Yeshiva University · New York", 16, 128),
            ("privacy · re-identification · machine unlearning", 16, 154)]
    body.append(f'<rect x="28" y="62" width="{W - 56}" height="110" rx="8" fill="{t.bg}" stroke="{t.accent}" stroke-opacity="0.5"/>')
    buckets: set = set()
    for k, (text, size, y) in enumerate(card):
        body.append(_dissolving_line(text, 46, y, size, t.fg, t.muted, 5828 + k, buckets))
    css.append(".o{opacity:.14}.n{opacity:.9}")
    for b in sorted(buckets):
        s = b / 10
        css.append(loop_anim(f"o{b}", PERIOD, s, s + 0.5, "opacity:1", "opacity:.14", RESET, "ease-in"))
        css.append(loop_anim(f"n{b}", PERIOD, s, s + 0.5, "opacity:0", "opacity:.9", RESET))

    bar_x, bar_y, bar_w = 34, 196, 620
    body.append(f'<text x="{bar_x}" y="{bar_y - 6}" class="mono" font-size="12" fill="{t.muted}">forgetting {esc(profile["username"])} …</text>'
                f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="14" rx="7" fill="none" stroke="{t.muted}"/>'
                f'<rect class="bar" x="{bar_x + 2}" y="{bar_y + 2}" width="{(bar_w - 4) * 0.97:.1f}" height="10" rx="5" fill="{t.accent2}"/>'
                f'<text class="pct mono" x="{bar_x + bar_w + 14}" y="{bar_y + 12}" font-size="14" fill="{t.fg}">97% forgotten</text>')
    css.append(".bar{transform-box:fill-box;transform-origin:left center}"
               + loop_anim("bar", PERIOD, DISSOLVE_START, DISSOLVE_START + DISSOLVE_LEN,
                           "transform:scaleX(0)", "transform:scaleX(1)", RESET, "ease-in-out"))
    css.append(_fade("pct", DISSOLVE_START + DISSOLVE_LEN + 0.1))

    body.append(f'<text class="ah sans" x="34" y="{top}" font-size="17" font-weight="700" fill="{t.ok}">Residual audit: what survived unlearning</text>')
    css.append(_fade("ah", 6.0))
    caps = (_col_cap(COL_X[0], COL_X[1] - 10), _col_cap(COL_X[1], W - 20))
    for col, items, x in ((0, left, COL_X[0]), (1, right, COL_X[1])):
        for i, item in enumerate(items):
            cls = f"a{col}{i}"
            y = top + 30 + 24 * i
            body.append(f'<text class="{cls} mono" x="{x}" y="{y}" font-size="13" fill="{t.fg}">'
                        f'<tspan fill="{t.ok}">✓ </tspan>{esc(truncate_words(item, caps[col]))}</text>')
            css.append(_fade(cls, 6.2 + 0.15 * (i + col * len(left)), 0.4))

    body.append(f'<text class="pl mono" x="34" y="{py}" font-size="14" fill="{t.accent}">'
                f'&gt; Re-identified from residuals: {esc(profile["name"])} · confidence 0.97</text>')
    body.append(f'<text class="pz sans" x="34" y="{py + 30}" font-size="18" font-style="italic" fill="{t.fg}">Unlearning is not deletion.</text>')
    css.append(_fade("pl", 8.6) + _fade("pz", 9.4, 0.8))

    desc = ("A profile card dissolves as a bar fills to 97% forgotten. Residual audit, what survived: "
            + "; ".join(left + right) + f". Re-identified from residuals: {profile['name']}, confidence 0.97. "
            "Unlearning is not deletion. The animation replays.")
    return svg_document(W, H, "".join(body), "".join(css), "Research: the unlearning card", desc)
