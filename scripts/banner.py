"""Writes assets/banner-xomware.svg: the xomware.com factory floor, app crates on a belt under the Xomware X.

Run: python3 scripts/banner.py. Images are inlined as data URIs because GitHub's image proxy
blocks anything an SVG fetches on its own.
"""
import base64
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 300
BG, FLOOR_LINE, CYAN, CYAN_LIGHT, INK, MUTED = "#0a0a14", "#1f2335", "#00b4d8", "#48cae4", "#f4f3ef", "#8a8a9a"
BELT_TOP, BELT_SIDE = "#2b3044", "#1b1f2e"
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# Same order as the xomware.com directory.
APPS = ["xomify", "xomcloud", "xomper", "sun-god-derby", "reeses", "smirnoff-league", "clt-dynasty",
        "uncle-mikes-pickem", "xomappetit", "today-in-sports", "armchair-judge", "curbside", "xomfit"]

CYCLE = 16.0
GAP = CYCLE / len(APPS)
ICON = 52
COS, SIN = math.cos(math.radians(30)), math.sin(math.radians(30))
START = (620.0, 397.5)
LENGTH = 830.0
END = (START[0] + LENGTH * COS, START[1] - LENGTH * SIN)
MID = ((START[0] + END[0]) / 2, (START[1] + END[1]) / 2)
BELT_W = 70  # across the belt, along the other iso axis
LINE = f"M{START[0]:.1f} {START[1]:.1f} L{END[0]:.1f} {END[1]:.1f}"


def data_uri(path):
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()


def belt():
    # Top face runs along one iso axis and is BELT_W deep along the other, centred on the crate path.
    across = (BELT_W / 2 * COS, BELT_W / 2 * SIN)
    a = (START[0] - across[0], START[1] - across[1])
    b = (END[0] - across[0], END[1] - across[1])
    c = (END[0] + across[0], END[1] + across[1])
    d = (START[0] + across[0], START[1] + across[1])
    top = " ".join(f"{x:.1f},{y:.1f}" for x, y in (a, b, c, d))
    side = " ".join(f"{x:.1f},{y:.1f}" for x, y in (d, c, (c[0], c[1] + 14), (d[0], d[1] + 14)))
    # Slats move at crate speed: one 24px dash period per (24 / belt speed) seconds.
    period = 24 / (LENGTH / CYCLE)
    return (
        f'<polygon points="{side}" fill="{BELT_SIDE}"/><polygon points="{top}" fill="{BELT_TOP}"/>'
        f'<path d="{LINE}" stroke="#3a4160" stroke-width="{BELT_W - 8}" stroke-dasharray="2 22" fill="none">'
        f'<animate attributeName="stroke-dashoffset" values="0;-24" dur="{period:.3f}s" repeatCount="indefinite"/></path>'
    )


def crates():
    out = []
    for i, app in enumerate(APPS):
        uri = data_uri(ROOT / "assets" / "apps" / f"{app}.png")
        # Negative begin puts every crate mid-belt from the first frame instead of queueing at the start.
        out.append(
            f'<g><animateMotion path="{LINE}" dur="{CYCLE}s" begin="{-i * GAP:.3f}s" repeatCount="indefinite"/>'
            f'<g transform="translate({-ICON / 2} {-ICON - 4})">'
            f'<ellipse cx="{ICON / 2}" cy="{ICON + 4}" rx="{ICON / 2}" ry="7" fill="#000" opacity="0.45"/>'
            f'<rect width="{ICON}" height="{ICON}" rx="12" fill="#12121f" stroke="#2f3550"/>'
            f'<image href="{uri}" width="{ICON}" height="{ICON}" clip-path="url(#icon)" preserveAspectRatio="xMidYMid slice"/>'
            f"</g></g>"
        )
    return "\n    ".join(out)


def stamp():
    # A crate reaches the belt's midpoint at t = CYCLE/2 mod GAP; the press lands then, once per crate.
    hit = (CYCLE / 2 % GAP) / GAP
    x, y = MID
    top = y - ICON - 4 - 88
    xw = data_uri(ROOT / "assets" / "xomware-x.png")
    return f"""<circle cx="{x:.1f}" cy="{y - ICON / 2:.1f}" r="12" fill="none" stroke="{CYAN}" stroke-width="2" opacity="0">
      <animate attributeName="r" values="12;12;46" keyTimes="0;{hit:.3f};1" dur="{GAP:.4f}s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;0;0.8;0" keyTimes="0;{hit - 0.001:.3f};{hit:.3f};1" dur="{GAP:.4f}s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{x:.1f}" cy="{top + 40:.1f}" r="58" fill="url(#xglow)"/>
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 -6;0 -6;0 14;0 -6;0 -6"
        keyTimes="0;{max(hit - 0.14, 0.01):.3f};{hit:.3f};{min(hit + 0.18, 0.99):.3f};1" dur="{GAP:.4f}s" repeatCount="indefinite"/>
      <image href="{xw}" x="{x - 40:.1f}" y="{top:.1f}" width="80" height="80"/>
    </g>"""


def monogram():
    d = (ROOT / "assets" / "dg.svg").read_text().split(' d="')[1].split('"')[0]
    # pathLength=1 lets one dash cover the whole stroke whatever its real length.
    return f"""<g transform="translate(64 34) scale(0.24)">
      <path transform="translate(14 96)" d="{d}" fill="none" stroke="{INK}" stroke-width="22" stroke-miterlimit="10"
        pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1">
        <animate attributeName="stroke-dashoffset" values="1;0;0;1" keyTimes="0;0.25;0.85;1" dur="10s" repeatCount="indefinite"/>
      </path>
    </g>"""


svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <pattern id="iso-a" width="32" height="32" patternUnits="userSpaceOnUse" patternTransform="rotate(30)">
      <line x1="0" y1="0" x2="32" y2="0" stroke="{FLOOR_LINE}" stroke-width="2"/>
    </pattern>
    <pattern id="iso-b" width="32" height="32" patternUnits="userSpaceOnUse" patternTransform="rotate(-30)">
      <line x1="0" y1="0" x2="32" y2="0" stroke="{FLOOR_LINE}" stroke-width="2"/>
    </pattern>
    <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0.25" stop-color="#fff" stop-opacity="0"/><stop offset="0.7" stop-color="#fff" stop-opacity="1"/>
    </linearGradient>
    <mask id="floor"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
    <radialGradient id="worklight" cx="0.77" cy="0" r="0.6">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0.22"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="xglow">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0.45"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{CYAN}"/><stop offset="0.5" stop-color="{CYAN_LIGHT}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0.2"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-0.5 0;0.5 0;-0.5 0" dur="8s" repeatCount="indefinite"/>
    </linearGradient>
    <clipPath id="icon"><rect width="{ICON}" height="{ICON}" rx="12"/></clipPath>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>
  </defs>

  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <g mask="url(#floor)"><rect width="{W}" height="{H}" fill="url(#iso-a)"/><rect width="{W}" height="{H}" fill="url(#iso-b)"/></g>
    <rect width="{W}" height="{H}" fill="url(#worklight)"/>

    {belt()}
    {crates()}
    {stamp()}

    {monogram()}
    <text x="64" y="166" font-family="'Helvetica Neue', Arial, sans-serif" font-size="56" font-weight="800" fill="{INK}" letter-spacing="-1.5">Dominick Giordano</text>
    <rect x="66" y="186" width="300" height="4" rx="2" fill="url(#sweep)"/>
    <text x="64" y="226" font-family="{FONT_MONO}" font-size="18" fill="{MUTED}">apps I actually use, built under <tspan fill="{CYAN}">Xomware</tspan></text>
    <text x="64" y="262" font-family="{FONT_MONO}" font-size="12" letter-spacing="2.5" fill="{MUTED}">SENIOR SOFTWARE ENGINEER · CHARLOTTE, NC</text>
  </g>
</svg>
"""

(ROOT / "assets" / "banner-xomware.svg").write_text(svg)
