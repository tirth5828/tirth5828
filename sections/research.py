"""Research: a profile card that 'unlearns' itself, then a residual audit."""

import random

from sections.common import CHAR_W, fade_in, typed_line
from svgkit import Theme, esc, svg_document, truncate

W, H = 840, 530
NOISE = "░▒▓"
DISSOLVE_START, DISSOLVE_LEN = 2.0, 3.5


def dissolve_order(text: str, seed: int = 5828) -> list[int]:
    order = list(range(len(text)))
    random.Random(f"{seed}:{text}").shuffle(order)
    return order


def _dissolving_line(text: str, x: float, y: float, size: float, fill: str, noise_fill: str,
                     seed: int) -> str:
    order = dissolve_order(text, seed)
    rank = {idx: r for r, idx in enumerate(order)}
    rng = random.Random(f"glyph:{seed}:{text}")
    step = DISSOLVE_LEN / max(len(text), 1)
    cw = size * CHAR_W
    out = []
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        d = DISSOLVE_START + rank[i] * step
        cx = x + i * cw
        out.append(f'<text class="o mono" x="{cx:.1f}" y="{y}" font-size="{size}" fill="{fill}" '
                   f'style="animation-delay:{d:.2f}s">{esc(ch)}</text>'
                   f'<text class="n mono" x="{cx:.1f}" y="{y}" font-size="{size}" fill="{noise_fill}" '
                   f'style="animation-delay:{d:.2f}s">{rng.choice(NOISE)}</text>')
    return "".join(out)


def _audit_items(profile: dict) -> tuple[list[str], list[str]]:
    left = [f"{p['venue']} · {p['award']}" if p.get("award") else p["venue"] for p in profile["papers"]]
    right = list(profile["extras"])
    return left, right


def render(profile: dict, stats: dict, theme: Theme) -> str:
    t = theme
    body, css = [], []
    body.append(f'<rect x="10" y="10" width="{W - 20}" height="{H - 20}" rx="12" fill="{t.panel}" stroke="{t.muted}" stroke-opacity="0.35"/>')
    s, c = typed_line("u", 34, 44, f"$ unlearn --target {profile['username']} --method everything", 14,
                      "mono", t.muted, t.panel, 0.2, 1.0)
    body.append(s)
    css.append(c)

    card = [(profile["name"], 30, 96), ("MS in AI · Yeshiva University · New York", 16, 128),
            ("privacy · re-identification · machine unlearning", 16, 154)]
    body.append(f'<rect x="28" y="62" width="{W - 56}" height="110" rx="8" fill="{t.bg}" stroke="{t.accent}" stroke-opacity="0.5"/>')
    for k, (text, size, y) in enumerate(card):
        body.append(_dissolving_line(text, 46, y, size, t.fg, t.muted, 5828 + k))
    css.append(".o{opacity:.14;animation:o .5s ease-in both}@keyframes o{from{opacity:1}}"
               ".n{opacity:.9;animation:n .5s ease-out both}@keyframes n{from{opacity:0}}")

    bar_x, bar_y, bar_w = 34, 196, 620
    body.append(f'<text x="{bar_x}" y="{bar_y - 6}" class="mono" font-size="12" fill="{t.muted}">forgetting tirth5828 …</text>'
                f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="14" rx="7" fill="none" stroke="{t.muted}"/>'
                f'<rect class="bar" x="{bar_x + 2}" y="{bar_y + 2}" width="{(bar_w - 4) * 0.97:.1f}" height="10" rx="5" fill="{t.accent2}"/>'
                f'<text class="pct mono" x="{bar_x + bar_w + 14}" y="{bar_y + 12}" font-size="14" fill="{t.fg}">97% forgotten</text>')
    css.append(f".bar{{transform-box:fill-box;transform-origin:left center;animation:bar {DISSOLVE_LEN}s ease-in-out {DISSOLVE_START}s both}}"
               "@keyframes bar{from{transform:scaleX(0)}}")
    css.append(fade_in("pct", DISSOLVE_START + DISSOLVE_LEN + 0.1))

    top = 248
    body.append(f'<text class="ah sans" x="34" y="{top}" font-size="17" font-weight="700" fill="{t.ok}">Residual audit: what survived unlearning</text>')
    css.append(fade_in("ah", 6.0))
    left, right = _audit_items(profile)
    for col, items, x in ((0, left, 34), (1, right, 430)):
        for i, item in enumerate(items):
            cls = f"a{col}{i}"
            y = top + 30 + 24 * i
            body.append(f'<text class="{cls} mono" x="{x}" y="{y}" font-size="13" fill="{t.fg}">'
                        f'<tspan fill="{t.ok}">✓ </tspan>{esc(truncate(item, 50))}</text>')
            css.append(fade_in(cls, 6.2 + 0.15 * (i + col * len(left)), 0.4))

    py = top + 30 + 24 * max(len(left), len(right)) + 22
    body.append(f'<text class="pl mono" x="34" y="{py}" font-size="14" fill="{t.accent}">'
                f'&gt; Re-identified from residuals: {esc(profile["name"])} · confidence 0.97</text>')
    body.append(f'<text class="pz sans" x="34" y="{py + 30}" font-size="18" font-style="italic" fill="{t.fg}">Unlearning is not deletion.</text>')
    css.append(fade_in("pl", 8.6) + fade_in("pz", 9.4, 0.8))

    desc = ("A profile card dissolves as a bar fills to 97% forgotten. Residual audit, what survived: "
            + "; ".join(left + right) + f". Re-identified from residuals: {profile['name']}, confidence 0.97. "
            "Unlearning is not deletion.")
    return svg_document(W, H, "".join(body), "".join(css), "Research: the unlearning card", desc)
