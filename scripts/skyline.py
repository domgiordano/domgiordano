"""Writes dist/skyline.svg: the last year of contributions as an isometric city on the Xomware floor.

Run: GH_TOKEN=... python3 scripts/skyline.py <login>
"""
import json
import math
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

LOGIN = sys.argv[1]
ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 460
BG, FLOOR, FLOOR_LINE, CYAN, INK, MUTED = "#0a0a14", "#161a26", "#1f2335", "#00b4d8", "#f4f3ef", "#8a8a9a"
FONT = "'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
# Top, left and right face per level; each is the Xomware cyan ramp, sides darkened for the light from above.
LEVELS = [
    ("#0a4a5c", "#062f3b", "#083c4b"),
    ("#00708a", "#004556", "#005a6f"),
    ("#0096c7", "#005c7a", "#007aa2"),
    ("#48cae4", "#1f7f92", "#2fa6bd"),
]
S = 12
C, HALF = S * math.cos(math.radians(30)), S * 0.5
OX, OY = 500, 404
CYCLE = 14.0

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  totalContributions weeks { contributionDays { contributionCount date } } } } } }"""


def calendar():
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": f"bearer {os.environ['GH_TOKEN']}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=20) as res:
        return json.load(res)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def point(w, d, z=0.0):
    return OX + (w + d) * C, OY + (d - w) * HALF - z


def poly(points, fill):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" fill="{fill}"/>'


def cube(w, d, z, colours):
    # Inset so neighbours keep a hairline gap, like crates on a floor.
    k = 0.12
    a, b = w + k, w + 1 - k
    e, f = d + k, d + 1 - k
    top = [point(a, e, z), point(b, e, z), point(b, f, z), point(a, f, z)]
    left = [point(a, e, z), point(a, f, z), point(a, f), point(a, e)]
    right = [point(a, f, z), point(b, f, z), point(b, f), point(a, f)]
    return poly(left, colours[1]) + poly(right, colours[2]) + poly(top, colours[0])


def counter(total, fill, x, y):
    """The total ticks up alongside the towers, holds, then resets with them. Discrete frames: SVG can't tween text."""
    frames, n = [], 24
    for i in range(1, n + 1):
        p = i / n
        value = round(total * (1 - (1 - p) ** 3))
        start = 0.02 + 0.45 * (i - 1) / n
        end = 0.02 + 0.45 * i / n if i < n else 0.95
        frames.append(
            f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="84" font-weight="800" letter-spacing="-3" fill="{fill}" opacity="0">'
            f'{value:,}<animate attributeName="opacity" values="0;1;0" keyTimes="0;{start:.4f};{end:.4f}" calcMode="discrete" '
            f'dur="{CYCLE}s" repeatCount="indefinite"/></text>'
        )
    return "".join(frames)


def streak(days):
    best = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        best = max(best, run)
    return best


def render(cal):
    weeks = cal["weeks"]
    days = [d for wk in weeks for d in wk["contributionDays"]]
    counts = sorted(d["contributionCount"] for d in days if d["contributionCount"])
    cap = counts[int(len(counts) * 0.95)] if counts else 1
    busiest = max(days, key=lambda d: d["contributionCount"])

    floor, towers, marker = [], [], ""
    cells = [(w, d, day) for w, wk in enumerate(weeks) for d, day in enumerate(wk["contributionDays"])]
    # Far to near: higher week index is further back, higher weekday is closer.
    for w, d, day in sorted(cells, key=lambda c: (c[1] - c[0], c[0])):
        n = day["contributionCount"]
        if not n:
            floor.append(cube(w, d, 1.5, (FLOOR, FLOOR_LINE, FLOOR_LINE)))
            continue
        ratio = min(n / cap, 1)
        z = 5 + 62 * ratio ** 0.6
        colours = LEVELS[min(int(ratio * 4), 3)]
        t0 = 0.02 + w * 0.009
        towers.append(
            f'<g opacity="0">{cube(w, d, z, colours)}'
            f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{t0:.3f};{t0 + 0.03:.3f};0.95;1" dur="{CYCLE}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 -60;0 -60;0 0;0 0;0 0" '
            f'keyTimes="0;{t0:.3f};{t0 + 0.03:.3f};0.95;1" dur="{CYCLE}s" repeatCount="indefinite" calcMode="spline" '
            f'keySplines="0 0 1 1;0.2 0.8 0.3 1;0 0 1 1;0 0 1 1"/></g>'
        )
        if day is busiest:
            x, y = point(w + 0.5, d + 0.5, z)
            lift = min(100, y - 14)
            # Appears once its tower has landed, and clears with the rest at the end of the loop.
            t1 = t0 + 0.05
            marker = (
                f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{t1:.3f};{t1 + 0.02:.3f};0.95;1" '
                f'dur="{CYCLE}s" repeatCount="indefinite"/>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="none" stroke="{CYAN}" stroke-width="2">'
                f'<animate attributeName="r" values="4;22" dur="1.6s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0.9;0" dur="1.6s" repeatCount="indefinite"/></circle>'
                f'<line x1="{x:.1f}" y1="{y - 6:.1f}" x2="{x:.1f}" y2="{y - lift + 24:.1f}" stroke="{CYAN}" stroke-dasharray="2 3"/>'
                f'<rect x="{x - 58:.1f}" y="{y - lift:.1f}" width="116" height="24" rx="12" fill="{BG}" stroke="{CYAN}"/>'
                f'<text x="{x:.1f}" y="{y - lift + 17:.1f}" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{CYAN}">'
                f'{n} IN A DAY</text></g>'
            )

    busy_day = date.fromisoformat(busiest["date"]).strftime("%b %-d")
    total = f'{cal["totalContributions"]:,}'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="20"/></clipPath>
    <radialGradient id="light" cx="0.68" cy="0.1" r="0.7">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0.16"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="num" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{INK}"/><stop offset="0.5" stop-color="#48cae4"/><stop offset="1" stop-color="{INK}"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="5s" repeatCount="indefinite"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect width="{W}" height="{H}" fill="url(#light)"/>
    {"".join(floor)}
    {"".join(towers)}
    {marker}
    <text x="56" y="118" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{CYAN}">THE LAST YEAR, IN COMMITS</text>
    {counter(cal["totalContributions"], "url(#num)", 52, 200)}
    <text x="56" y="236" font-family="{FONT}" font-size="20" fill="{MUTED}">contributions and counting…</text>
    <g font-family="{MONO}" font-size="14" fill="{INK}">
      <text x="56" y="300"><tspan fill="{CYAN}">▲</tspan>  busiest day · {busy_day} · {busiest["contributionCount"]}</text>
      <text x="56" y="330"><tspan fill="{CYAN}">▲</tspan>  longest streak · {streak(days)} days</text>
      <text x="56" y="360"><tspan fill="{CYAN}">▲</tspan>  {cal["totalContributions"] / len(days):.0f} a day, on average</text>
    </g>
  </g>
</svg>
"""


out = ROOT / "dist" / "skyline.svg"
out.parent.mkdir(exist_ok=True)
out.write_text(render(calendar()))
