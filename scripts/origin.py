"""Writes assets/origin-xomware.svg, a terminal that types out the Xomware origin story. Run: python3 scripts/origin.py"""
from pathlib import Path
from xml.sax.saxutils import escape

W, H = 1200, 450
BG, BAR, DIM, ACCENT, PROMPT, TEXT = "#0a0a14", "#12121f", "#8a8a9a", "#48cae4", "#00b4d8", "#e8e8f0"
FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SIZE, CHAR, LEAD = 21, 12.64, 35  # CHAR is the advance of a 21px monospace glyph (0.6em)
CYCLE = 22

# (prompt?, text, colour). Prompt lines type out; output lines appear at once, like a real shell.
LINES = [
    (True, "whoami", TEXT),
    (False, "dom  ·  software engineer  ·  charlotte, nc", DIM),
    (True, "cat xomware/origin.txt", TEXT),
    (False, "Xomware started in high school, as a project my AP Computer Science", TEXT),
    (False, "teacher gave us. It's where coding stuck. I've kept building on it ever", TEXT),
    (False, "since, and kept the name too: youthful, a little childish, and pure", TEXT),
    (False, "high school creativity.", TEXT),
    (True, "ls xomware/apps | wc -l", TEXT),
    (False, "12+  live, from idea to App Store", ACCENT),
]


def lines():
    out, t, y = [], 0.6, 92
    for i, (prompt, text, colour) in enumerate(LINES):
        typing = len(text) * 0.045 if prompt else 0.05
        start, end = t / CYCLE, (t + typing) / CYCLE
        x = 48 + (2 * CHAR if prompt else 0)
        width = len(text) * CHAR + 4
        out.append(
            f'<clipPath id="l{i}"><rect x="{x}" y="{y - SIZE}" height="{SIZE + 8}" width="0">'
            f'<animate attributeName="width" values="0;0;{width:.0f};{width:.0f};0" '
            f'keyTimes="0;{start:.4f};{end:.4f};0.96;1" dur="{CYCLE}s" repeatCount="indefinite"/></rect></clipPath>'
        )
        if prompt:
            out.append(
                f'<text x="48" y="{y}" fill="{PROMPT}" opacity="0">$<animate attributeName="opacity" values="0;0;1;1;0" '
                f'keyTimes="0;{max(start - 0.005, 0.0001):.4f};{start:.4f};0.96;1" dur="{CYCLE}s" repeatCount="indefinite"/></text>'
            )
        out.append(f'<text x="{x}" y="{y}" fill="{colour}" clip-path="url(#l{i})">{escape(text)}</text>')
        t += typing + (0.5 if prompt else 0.35)
        y += LEAD
    cursor_y = y - SIZE + 2
    out.append(
        f'<text x="48" y="{y}" fill="{PROMPT}" opacity="0">$<animate attributeName="opacity" values="0;0;1;1;0" '
        f'keyTimes="0;{t / CYCLE:.4f};{t / CYCLE + 0.001:.4f};0.96;1" dur="{CYCLE}s" repeatCount="indefinite"/></text>'
        f'<rect x="{48 + 2 * CHAR}" y="{cursor_y}" width="{CHAR}" height="{SIZE}" fill="{ACCENT}">'
        f'<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>'
    )
    return "\n    ".join(out)


svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
    <linearGradient id="scan" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{ACCENT}" stop-opacity="0.06"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#card)" font-family="{FONT}" font-size="{SIZE}">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect width="{W}" height="40" fill="{BAR}"/>
    <circle cx="26" cy="20" r="6" fill="#ff5f57"/><circle cx="46" cy="20" r="6" fill="#febc2e"/><circle cx="66" cy="20" r="6" fill="#28c840"/>
    <text x="{W / 2}" y="26" text-anchor="middle" font-size="15" letter-spacing="3" fill="{DIM}">XOMWARE // ORIGIN</text>
    {lines()}
    <rect x="0" y="-80" width="{W}" height="80" fill="url(#scan)">
      <animate attributeName="y" values="-80;{H}" dur="5s" repeatCount="indefinite"/>
    </rect>
  </g>
</svg>
"""

root = Path(__file__).resolve().parent.parent
(root / "assets" / "origin-xomware-v2.svg").write_text(svg)
