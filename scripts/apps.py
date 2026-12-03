"""Writes assets/tiles/<slug>.svg: one animated card per Xomware app. Run: python3 scripts/apps.py

One image per app so each stays its own link in the README. Colours and copy follow
xomware-frontend's src/app/data/apps.data.ts.
"""
import base64
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
W, H = 400, 124
BG, TILE, LINE, INK, MUTED = "#0a0a14", "#12121f", "#1f2335", "#f4f3ef", "#8a8a9a"
SANS = "'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

APPS = [
    ("xomify", "Xomify", "#9c0abf", "WEB + iOS", ["Your Spotify stats,", "wrapped your way."]),
    ("xomcloud", "XomCloud", "#ff6b35", "WEB", ["Your SoundCloud library,", "organized."]),
    ("xomper", "Xomper", "#00ffab", "WEB · iOS SOON", ["Fantasy football analytics", "for dynasty leagues."]),
    ("xomfit", "XomFit", "#34C759", "iOS · TESTFLIGHT", ["Social lifting tracker", "with AI workout plans."]),
    ("xomappetit", "Xom Appétit", "#ff6b6b", "WEB · BETA", ["Recipes, macros, and", "three loud chefs."]),
    ("today-in-sports", "Today In Sports", "#f5a524", "WEB", ["A daily sports history", "quiz, five questions."]),
    ("armchair-judge", "Armchair Judge", "#e83fd0", "WEB", ["Score TV competitions blind,", "then check the panel."]),
    ("curbside", "Curbside", "#14a05c", "WEB", ["Who lives where on your", "street, on a shared map."]),
    ("clt-dynasty", "CLT Dynasty", "#00A3B4", "DYNASTY LEAGUE", ["Live scores, playoffs", "and AI recaps."]),
    ("smirnoff-league", "Smirnoff League", "#3b5fd8", "SEASON LEAGUE", ["14 teams. Every zero", "means a Smirnoff Ice."]),
    ("uncle-mikes-pickem", "Uncle Mike's Pick Em", "#f6d32b", "SEASON POOL", ["Confidence picks, a Game", "of the Week, a death pool."]),
    ("reeses", "Reese's Playoff Challenge", "#F8B732", "ANNUAL POOL", ["Draft one player per", "playoff team."]),
    ("sun-god-derby", "Sun God Derby", "#e0263f", "ANNUAL POOL", ["Grant's Kentucky Derby pool.", "Tail or fade his picks."]),
]


def tile(i, slug, name, colour, tag, lines):
    icon = "data:image/png;base64," + base64.b64encode((ROOT / "assets" / "apps" / f"{slug}.png").read_bytes()).decode()
    # Stagger every loop by the tile's index so a grid of them never pulses in unison.
    off = f"{-(i * 0.7) % 6:.1f}s"
    body = "".join(f'<tspan x="112" dy="{0 if j == 0 else 18}">{escape(line)}</tspan>' for j, line in enumerate(lines))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <clipPath id="card"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16"/></clipPath>
    <clipPath id="icon"><rect x="24" y="28" width="68" height="68" rx="16"/></clipPath>
    <radialGradient id="glow" cx="0.15" cy="0.5" r="0.6">
      <stop offset="0" stop-color="{colour}" stop-opacity="0.32"/><stop offset="1" stop-color="{colour}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.07"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{TILE}"/>
    <rect width="{W}" height="{H}" fill="url(#glow)">
      <animate attributeName="opacity" values="0.55;1;0.55" dur="6s" begin="{off}" repeatCount="indefinite"/>
    </rect>
    <rect x="-120" y="0" width="90" height="{H}" fill="url(#sheen)" transform="skewX(-18)">
      <animate attributeName="x" values="-120;-120;{W + 80}" keyTimes="0;0.75;1" dur="8s" begin="{off}" repeatCount="indefinite"/>
    </rect>
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 2;0 -3;0 2" dur="4s" begin="{off}" repeatCount="indefinite"
        calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>
      <rect x="22" y="26" width="72" height="72" rx="18" fill="{colour}" opacity="0.25"/>
      <image href="{icon}" x="24" y="28" width="68" height="68" clip-path="url(#icon)" preserveAspectRatio="xMidYMid slice"/>
    </g>
    <text x="112" y="44" font-family="{SANS}" font-size="20" font-weight="800" letter-spacing="-0.3" fill="{INK}">{escape(name)}</text>
    <text y="68" font-family="{SANS}" font-size="14" fill="{MUTED}">{body}</text>
    <text x="112" y="{H - 14}" font-family="{MONO}" font-size="10.5" letter-spacing="1.6" fill="{colour}">{escape(tag)}</text>
    <rect x="0" y="{H - 3}" width="{W}" height="3" fill="{colour}" opacity="0.7"/>
  </g>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="none" stroke="{LINE}"/>
</svg>
"""


out = ROOT / "assets" / "tiles"
out.mkdir(exist_ok=True)
for i, app in enumerate(APPS):
    (out / f"{app[0]}.svg").write_text(tile(i, *app))
