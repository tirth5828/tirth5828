"""Small helpers shared by every section: themes, escaping, the SVG wrapper."""

from dataclasses import dataclass
from xml.sax.saxutils import escape

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    panel: str
    fg: str
    muted: str
    accent: str
    accent2: str
    ok: str
    warn: str


THEMES = {
    "dark": Theme("dark", "#0d1117", "#161b22", "#e6edf3", "#9da7b3",
                  "#58a6ff", "#f778ba", "#3fb950", "#d29922"),
    "light": Theme("light", "#ffffff", "#f6f8fa", "#1f2328", "#57606a",
                   "#0969da", "#bf3989", "#1a7f37", "#9a6700"),
}


def esc(s: str) -> str:
    return escape(str(s), {'"': "&quot;"})


def truncate(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def truncate_words(s: str, n: int) -> str:
    """Like truncate, but cuts at the last word boundary that fits."""
    if len(s) <= n:
        return s
    cut = s[: n - 1]
    if " " in cut:
        cut = cut[: cut.rfind(" ")]
    return cut.rstrip() + "…"


def _luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    chans = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in chans]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a_hex: str, b_hex: str) -> float:
    la, lb = sorted((_luminance(a_hex), _luminance(b_hex)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def svg_document(width: int, height: int, body: str, css: str, title: str, desc: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">'
        f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>'
        f"<style>.mono{{font-family:{MONO}}}.sans{{font-family:{SANS}}}{css}"
        "@media (prefers-reduced-motion: reduce){*{animation:none!important}}</style>"
        f"{body}</svg>\n"
    )
