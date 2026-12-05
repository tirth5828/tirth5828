"""Animation building blocks shared by sections.

Convention: an element's base style is its FINAL frame; keyframes animate
from the start state into it (fill-mode both), so reduced motion shows the
finished picture.
"""

from svgkit import esc

CHAR_W = 0.6  # monospace advance, as a fraction of the font size


def typed_line(uid: str, x: float, y: float, text: str, size: float, cls: str,
               fill: str, cover: str, delay: float, dur: float) -> tuple[str, str]:
    """A monospace line that types itself once: a cover rect slides off in steps.

    Returns (svg, css).
    """
    width = len(text) * size * CHAR_W + 4
    n = max(len(text), 1)
    svg = (
        f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" font-size="{size}" fill="{fill}">{esc(text)}</text>'
        f'<rect class="cv{uid}" x="{x - 1:.1f}" y="{y - size:.1f}" width="{width:.1f}" '
        f'height="{size * 1.4:.1f}" fill="{cover}" transform="translate({width:.1f} 0)" opacity="0"/>'
    )
    css = (
        f".cv{uid}{{animation:cv{uid} {dur:.2f}s steps({n},end) {delay:.2f}s both}}"
        f"@keyframes cv{uid}{{from{{transform:translate(0px,0px);opacity:1}}"
        f"99%{{opacity:1}}to{{transform:translate({width:.1f}px,0px);opacity:0}}}}"
    )
    return svg, css


def loop_anim(cls: str, period: float, start: float, end: float, from_decl: str, to_decl: str,
              reset: tuple[float, float], timing: str = "ease-out") -> str:
    """A looping animation: hold `from` until start, move to `to` by end, hold, then
    return to `from` during the reset window, every `period` seconds."""
    pct = [100 * v / period for v in (start, end, reset[0], reset[1])]
    return (f".{cls}{{animation:{cls} {period:g}s {timing} 0s infinite}}"
            f"@keyframes {cls}{{0%,{pct[0]:.2f}%{{{from_decl}}}{pct[1]:.2f}%,{pct[2]:.2f}%{{{to_decl}}}"
            f"{pct[3]:.2f}%,100%{{{from_decl}}}}}")


def fade_in(cls: str, delay: float, dur: float = 0.6) -> str:
    return (f".{cls}{{animation:{cls} {dur:.2f}s ease-out {delay:.2f}s both}}"
            f"@keyframes {cls}{{from{{opacity:0}}to{{opacity:1}}}}")
