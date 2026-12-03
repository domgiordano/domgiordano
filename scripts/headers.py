"""Writes assets/headers/<slug>.svg: section headers in the Xomware style. Run: python3 scripts/headers.py"""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
W, H = 1040, 104
BG, CYAN, CYAN_LIGHT, INK, MUTED = "#0a0a14", "#00b4d8", "#48cae4", "#f4f3ef", "#8a8a9a"
SANS = "'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

HEADERS = [
    ("apps", "XOMWARE · 8 APPS", "The apps"),
    ("pools", "XOMWARE · 5 LEAGUES + POOLS", "Leagues and pools"),
]


def header(eyebrow, title):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
    <radialGradient id="light" cx="0.5" cy="0" r="0.7">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0.22"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rule" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset="0.5" stop-color="{CYAN_LIGHT}"/>
      <stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-0.6 0;0.6 0;-0.6 0" dur="7s" repeatCount="indefinite"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect width="{W}" height="{H}" fill="url(#light)"/>
    <text x="{W / 2}" y="34" text-anchor="middle" font-family="{MONO}" font-size="14" letter-spacing="3.5" fill="{CYAN}">{escape(eyebrow)}</text>
    <text x="{W / 2}" y="74" text-anchor="middle" font-family="{SANS}" font-size="36" font-weight="800" letter-spacing="-0.8" fill="{INK}">{escape(title)}</text>
    <rect x="{W / 2 - 160}" y="{H - 10}" width="320" height="3" rx="1.5" fill="url(#rule)"/>
  </g>
</svg>
"""


out = ROOT / "assets" / "headers"
out.mkdir(exist_ok=True)
for slug, eyebrow, title in HEADERS:
    (out / f"{slug}.svg").write_text(header(eyebrow, title))
