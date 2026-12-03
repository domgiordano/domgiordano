"""Writes assets/certs-xomware.svg. Run: python3 scripts/certs.py. Certs as listed on dominickgiordano.com."""
import re
from pathlib import Path

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SANS = "'Helvetica Neue', Arial, sans-serif"
# Xomware: navy floor, cyan accent.
XOMWARE = dict(bg="#0a0a14", tile="#12121f", line="#1f2335", ink="#f4f3ef", muted="#8a8a9a", accent="#00b4d8", glow="#00b4d8")

ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 150
CARD_W, CARD_H, GAP = 440, 96, 40
X0 = (W - 2 * CARD_W - GAP) / 2

CERTS = [
    ("terraform", "#844FBA", "Terraform Associate (003)", "HASHICORP · 2025"),
    ("amazonwebservices", "#FF9900", "AWS Cloud Practitioner", "AMAZON WEB SERVICES · 2022"),
]


def card(i, slug, colour, name, issuer, t):
    x, y = X0 + i * (CARD_W + GAP), 36
    d = re.search(r'<path d="([^"]+)"', (ROOT / "assets" / "stack" / f"{slug}.svg").read_text()).group(1)
    # A slow sheen crosses each card, offset so the two don't flash together.
    return f"""<g>
      <rect x="{x}" y="{y}" width="{CARD_W}" height="{CARD_H}" rx="18" fill="{t["tile"]}" stroke="{t["line"]}"/>
      <rect x="{x + 20}" y="{y + 18}" width="60" height="60" rx="14" fill="{colour}" opacity="0.14"/>
      <g transform="translate({x + 32} {y + 30}) scale(1.5)" fill="{colour}"><path d="{d}"/></g>
      <text x="{x + 100}" y="{y + 44}" font-family="{SANS}" font-size="21" font-weight="800" fill="{t["ink"]}">{name}</text>
      <text x="{x + 100}" y="{y + 68}" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{t["muted"]}">{issuer}</text>
      <rect x="{x}" y="{y}" width="60" height="{CARD_H}" fill="url(#sheen)" clip-path="url(#c{i})">
        <animate attributeName="x" values="{x - 80};{x + CARD_W + 20};{x + CARD_W + 20}" keyTimes="0;0.35;1" dur="6s" begin="{i * 3}s" repeatCount="indefinite"/>
      </rect>
      <clipPath id="c{i}"><rect x="{x}" y="{y}" width="{CARD_W}" height="{CARD_H}" rx="18"/></clipPath>
    </g>"""


def render(t):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{t["glow"]}" stop-opacity="0"/><stop offset="0.5" stop-color="{t["glow"]}" stop-opacity="0.35"/>
      <stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <text x="{W / 2}" y="18" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{t["accent"]}">CERTIFIED</text>
  {"".join(card(i, *c, t) for i, c in enumerate(CERTS))}
</svg>
"""


(ROOT / "assets" / "certs-xomware.svg").write_text(render(XOMWARE))
