"""Writes assets/stack-xomware.svg: two belts of stack tiles sliding past each other. Run: python3 scripts/stack.py

Glyphs are Simple Icons (CC0) in assets/stack/. Azure has no Simple Icons glyph any more, so it gets a lettered tile.
"""
import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
W, H = 1040, 276
BG, TILE, LINE, CYAN, MUTED = "#0a0a14", "#12121f", "#1f2335", "#00b4d8", "#8a8a9a"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SIZE, PITCH = 92, 128

ROWS = [
    [("TypeScript", "typescript", "#3178C6"), ("Python", "python", "#3776AB"), ("Java", "openjdk", "#ED8B00"),
     ("Swift", "swift", "#F05138"), ("SQL", "postgresql", "#4169E1"), ("Node.js", "nodedotjs", "#5FA04E"),
     ("FastAPI", "fastapi", "#009688"), ("Angular", "angular", "#DD0031"), ("React", "react", "#61DAFB")],
    [("AWS", "amazonwebservices", "#FF9900"), ("Azure", None, "#0078D4"), ("Google Cloud", "googlecloud", "#4285F4"),
     ("Terraform", "terraform", "#844FBA"), ("Docker", "docker", "#2496ED"), ("Claude", "claude", "#D97757"),
     ("SwiftUI", "swift", "#0A84FF"), ("Postgres", "postgresql", "#336791"), ("Node.js", "nodedotjs", "#5FA04E")],
]


def glyph(slug, colour):
    if slug is None:
        return f'<text x="{SIZE / 2}" y="{SIZE / 2 + 4}" text-anchor="middle" font-family="\'Helvetica Neue\', Arial, sans-serif" font-size="26" font-weight="800" fill="{colour}">Az</text>'
    d = re.search(r'<path d="([^"]+)"', (ROOT / "assets" / "stack" / f"{slug}.svg").read_text()).group(1)
    return f'<g transform="translate({SIZE / 2 - 20} {SIZE / 2 - 29}) scale({40 / 24})" fill="{colour}"><path d="{d}"/></g>'


def tile(i, name, slug, colour):
    return (
        f'<g transform="translate({i * PITCH} 0)">'
        f'<rect width="{SIZE}" height="{SIZE}" rx="16" fill="{TILE}" stroke="{LINE}"/>'
        f'<rect width="{SIZE}" height="3" y="{SIZE - 3}" rx="1.5" fill="{colour}" opacity="0.8"/>'
        f'{glyph(slug, colour)}'
        f'<text x="{SIZE / 2}" y="{SIZE - 12}" text-anchor="middle" font-family="{MONO}" font-size="12.5" letter-spacing="0.3" fill="{MUTED}">{escape(name)}</text>'
        f"</g>"
    )


def row(items, y, reverse):
    span = len(items) * PITCH
    # Two copies back to back; sliding exactly one span makes the loop seamless.
    tiles = "".join(tile(i, *it) for i, it in enumerate(items + items))
    values = f"{-span} 0;0 0" if reverse else f"0 0;{-span} 0"
    return (
        f'<g transform="translate(0 {y})"><g>{tiles}'
        f'<animateTransform attributeName="transform" type="translate" values="{values}" dur="{len(items) * 2.6:.1f}s" repeatCount="indefinite"/>'
        f"</g></g>"
    )


svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>
    <linearGradient id="edges" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.12" stop-color="#fff"/>
      <stop offset="0.88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <mask id="fade"><rect width="{W}" height="{H}" fill="url(#edges)"/></mask>
    <radialGradient id="light" cx="0.5" cy="0" r="0.8">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0.14"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect width="{W}" height="{H}" fill="url(#light)"/>
    <text x="{W / 2}" y="32" text-anchor="middle" font-family="{MONO}" font-size="14" letter-spacing="3" fill="{CYAN}">BUILDING WITH</text>
    <g mask="url(#fade)">
      {row(ROWS[0], 52, False)}
      {row(ROWS[1], 162, True)}
    </g>
  </g>
</svg>
"""

(ROOT / "assets" / "stack-xomware-v2.svg").write_text(svg)
