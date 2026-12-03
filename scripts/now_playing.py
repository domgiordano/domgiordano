"""Writes dist/now-playing.svg from Xomify's public now-playing endpoint. Run: python3 scripts/now_playing.py"""
import base64
import json
import random
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

API = "https://api.xomify.xomware.com/music/public-now-playing?userId=12146721999"
W, H = 860, 220
BG, LINE, CYAN, PURPLE, INK, MUTED = "#0a0a14", "#1f2335", "#00b4d8", "#9c0abf", "#f4f3ef", "#8a8a9a"
FONT = "'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
ROOT = Path(__file__).resolve().parent.parent
ART = 140
ART_X, ART_Y = 48, (H - ART) / 2


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=15) as res:
        return res.read()


def ago(iso):
    mins = int((datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))).total_seconds() // 60)
    if mins < 60:
        return f"{max(mins, 1)}m ago"
    if mins < 60 * 24:
        return f"{mins // 60}h ago"
    return f"{mins // (60 * 24)}d ago"


def clip(text, n):
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def equalizer(playing):
    # A full-width spectrum along the bottom. Last-played keeps it moving, just lower and slower,
    # so the card still reads as music without claiming something is playing.
    rng = random.Random(3)
    peak, speed = (64, 1.0) if playing else (26, 1.8)
    out = []
    for i in range(72):
        x = 8 + i * 12
        lo = rng.uniform(4, 10)
        hi = rng.uniform(0.35, 1) * peak
        dur = rng.uniform(0.6, 1.4) * speed
        out.append(
            f'<rect x="{x}" y="{H - lo:.1f}" width="7" height="{lo:.1f}" rx="2">'
            f'<animate attributeName="height" values="{lo:.1f};{hi:.1f};{lo:.1f}" dur="{dur:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{H - lo:.1f};{H - hi:.1f};{H - lo:.1f}" dur="{dur:.2f}s" repeatCount="indefinite"/></rect>'
        )
    return f'<g fill="url(#eq)" opacity="{0.55 if playing else 0.35}">{"".join(out)}</g>'


def card(state):
    track = state.get("track")
    if not track:
        # 'none' from the API: say so rather than leaving an empty card that looks broken.
        return render("XOMIFY · NOTHING PLAYED YET", "Quiet on Xomify", "", None, False)
    art = "data:image/jpeg;base64," + base64.b64encode(fetch(track["albumArt"])).decode()
    playing = state["source"] == "playing" and state["isPlaying"]
    if playing:
        label = "XOMIFY · NOW PLAYING"
    elif state.get("playedAt"):
        label = f"XOMIFY · LAST PLAYED · {ago(state['playedAt'])}"
    else:
        label = "XOMIFY · LAST PLAYED"
    return render(label, track["name"], track["artist"], art, playing)


def render(label, name, artist, art, playing):
    icon = "data:image/png;base64," + base64.b64encode((ROOT / "assets" / "apps" / "xomify.png").read_bytes()).decode()
    cx, cy = ART_X + ART / 2 + 46, H / 2
    spin = (f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="4s" repeatCount="indefinite"/>'
            if playing else f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="24s" repeatCount="indefinite"/>')
    grooves = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#1c1c2a"/>' for r in (60, 52, 44, 36))
    cover = (f'<image href="{art}" x="{ART_X}" y="{ART_Y}" width="{ART}" height="{ART}" clip-path="url(#cover)" preserveAspectRatio="xMidYMid slice"/>'
             if art else f'<rect x="{ART_X}" y="{ART_Y}" width="{ART}" height="{ART}" rx="12" fill="{LINE}"/>')
    tx = ART_X + ART + 120
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <clipPath id="cover"><rect x="{ART_X}" y="{ART_Y}" width="{ART}" height="{ART}" rx="12"/></clipPath>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
    <radialGradient id="glow" cx="0.18" cy="0.5" r="0.55">
      <stop offset="0" stop-color="{PURPLE}" stop-opacity="0.45"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="eq" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{PURPLE}"/><stop offset="0.6" stop-color="#6a3de8"/><stop offset="1" stop-color="{CYAN}"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect width="{W}" height="{H}" fill="url(#glow)"/>
    {equalizer(playing)}
    <g>{spin}<circle cx="{cx}" cy="{cy}" r="66" fill="#06060c"/>{grooves}<circle cx="{cx}" cy="{cy}" r="16" fill="{PURPLE}"/><circle cx="{cx}" cy="{cy}" r="3" fill="{BG}"/></g>
    <rect x="{ART_X - 1}" y="{ART_Y - 1}" width="{ART + 2}" height="{ART + 2}" rx="13" fill="#000" opacity="0.5"/>
    {cover}
    <image href="{icon}" x="{tx}" y="44" width="22" height="22" clip-path="inset(0 round 5px)"/>
    <text x="{tx + 32}" y="60" font-family="{MONO}" font-size="12" letter-spacing="2.5" fill="{CYAN}">{escape(label)}</text>
    <text x="{tx}" y="108" font-family="{FONT}" font-size="34" font-weight="800" letter-spacing="-0.5" fill="{INK}">{escape(clip(name, 26))}</text>
    <text x="{tx}" y="140" font-family="{FONT}" font-size="19" fill="{MUTED}">{escape(clip(artist, 40))}</text>
    <rect width="{W}" height="{H}" rx="18" fill="none" stroke="{LINE}"/>
  </g>
</svg>
"""


out = ROOT / "dist" / "now-playing.svg"
out.parent.mkdir(exist_ok=True)
out.write_text(card(json.loads(fetch(API))))
