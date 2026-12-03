"""Writes assets/banner.svg, a 5x7 LED dot-matrix sign. Run: python3 scripts/banner.py"""
from pathlib import Path

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "10001", "11001", "10101", "10011", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "·": ["00000", "00000", "00000", "00100", "00000", "00000", "00000"],
    " ": ["00000"] * 7,
}

W, H = 1200, 280
BG, OFF, ON, ON2 = "#0c0b0a", "#241d14", "#ffb21e", "#ff6a3d"
TITLE = "DOMINICK GIORDANO"
TICKER = "XOMWARE · APPS I ACTUALLY USE · SPOTIFY · FANTASY FOOTBALL · LIFTING · RECIPES · "


def cells(text):
    """(col, row) of every lit dot, 6 columns per glyph."""
    for i, ch in enumerate(text):
        for r, bits in enumerate(FONT[ch]):
            for c, bit in enumerate(bits):
                if bit == "1":
                    yield i * 6 + c, r


def title(pitch, x0, y0):
    # Columns light left to right like a sign powering on, hold, then blink out together and repeat.
    cols = {}
    for c, r in cells(TITLE):
        cols.setdefault(c, []).append(r)
    width = len(TITLE) * 6
    out = []
    for c, rows in sorted(cols.items()):
        on = 0.02 + 0.3 * c / width
        dots = "".join(f'<circle cx="{x0 + c * pitch}" cy="{y0 + r * pitch}" r="{pitch * 0.38:.1f}"/>' for r in rows)
        out.append(
            f'<g opacity="0">{dots}<animate attributeName="opacity" values="0;0;1;1;0.2;1;0;0" '
            f'keyTimes="0;{on:.3f};{on + 0.01:.3f};0.86;0.88;0.9;0.97;1" dur="10s" repeatCount="indefinite"/></g>'
        )
    return "\n    ".join(out), width * pitch


def ticker(pitch, y0):
    dots = "".join(f'<circle cx="{c * pitch}" cy="{y0 + r * pitch}" r="{pitch * 0.38:.1f}"/>' for c, r in cells(TICKER))
    span = len(TICKER) * 6 * pitch
    # Two copies side by side so the loop seam never shows.
    return (
        f'<g>{dots}<g transform="translate({span} 0)">{dots}</g>'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;{-span} 0" dur="{span / 60:.0f}s" repeatCount="indefinite"/></g>'
    )


def banner():
    big, small = 9, 5
    title_dots, title_w = title(big, 0, 0)
    tx = (W - title_w) / 2 + big / 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <pattern id="grid-big" width="{big}" height="{big}" patternUnits="userSpaceOnUse">
      <circle cx="{big / 2}" cy="{big / 2}" r="{big * 0.38:.1f}" fill="{OFF}"/>
    </pattern>
    <pattern id="grid-small" width="{small}" height="{small}" patternUnits="userSpaceOnUse">
      <circle cx="{small / 2}" cy="{small / 2}" r="{small * 0.38:.1f}" fill="{OFF}"/>
    </pattern>
    <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
      <feGaussianBlur stdDeviation="3" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <linearGradient id="hot" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{title_w}" y2="0">
      <stop offset="0" stop-color="{ON}"/><stop offset="0.5" stop-color="{ON2}"/><stop offset="1" stop-color="{ON}"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="{-title_w} 0;{title_w} 0" dur="6s" repeatCount="indefinite"/>
    </linearGradient>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>
    <clipPath id="ticker-window"><rect x="40" y="186" width="{W - 80}" height="{7 * small}"/></clipPath>
  </defs>

  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect x="{tx - big / 2}" y="{60 - big / 2}" width="{title_w}" height="{7 * big}" fill="url(#grid-big)"/>
    <g transform="translate({tx} 60)" fill="url(#hot)" filter="url(#glow)">
    {title_dots}
    </g>

    <rect x="40" y="186" width="{W - 80}" height="{7 * small}" fill="url(#grid-small)"/>
    <g clip-path="url(#ticker-window)">
      <g transform="translate(40 {186 + small / 2})" fill="{ON}" filter="url(#glow)">{ticker(small, 0)}</g>
    </g>

    <text x="40" y="160" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="13" letter-spacing="3" fill="#8a7a5c">SENIOR SOFTWARE ENGINEER · CHARLOTTE, NC</text>
    <text x="{W - 40}" y="160" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="13" letter-spacing="3" fill="#8a7a5c">XOMWARE.COM</text>
    <circle cx="{W - 40}" cy="250" r="4" fill="{ON2}">
      <animate attributeName="opacity" values="1;0.2;1" dur="1.2s" repeatCount="indefinite"/>
    </circle>
    <text x="{W - 52}" y="254" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" letter-spacing="2" fill="#8a7a5c">LIVE</text>
  </g>
</svg>
"""


root = Path(__file__).resolve().parent.parent
(root / "assets").mkdir(exist_ok=True)
(root / "assets" / "banner.svg").write_text(banner())
