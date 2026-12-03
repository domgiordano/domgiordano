"""Writes dist/now-playing.svg from Xomify's public now-playing endpoint. Run: python3 scripts/now_playing.py"""
import base64
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

API = "https://api.xomify.xomware.com/music/public-now-playing?userId=12146721999"
W, H = 600, 150
BG, CARD_LINE, CYAN, PURPLE, INK, MUTED = "#0a0a14", "#1f2335", "#00b4d8", "#9c0abf", "#f4f3ef", "#8a8a9a"
FONT = "'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
ROOT = Path(__file__).resolve().parent.parent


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


def bars(playing):
    # Equalizer bounces while a track is playing; when it's the last-played fallback it lies flat and dim.
    out = []
    for i, (lo, hi, dur) in enumerate([(4, 18, 0.9), (6, 24, 0.7), (3, 14, 1.1), (5, 22, 0.8)]):
        x = 548 + i * 9
        if playing:
            anim = (f'<animate attributeName="height" values="{lo};{hi};{lo}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="y" values="{120 - lo};{120 - hi};{120 - lo}" dur="{dur}s" repeatCount="indefinite"/>')
            out.append(f'<rect x="{x}" y="{120 - lo}" width="5" height="{lo}" rx="1.5" fill="{PURPLE}">{anim}</rect>')
        else:
            out.append(f'<rect x="{x}" y="117" width="5" height="3" rx="1.5" fill="{MUTED}" opacity="0.5"/>')
    return "".join(out)


def card(state):
    track = state.get("track")
    if not track:
        # 'none' from the API: say so rather than leaving an empty card that looks broken.
        return render("NOTHING ON XOMIFY YET", "No recent plays", "", None, False)
    art = "data:image/jpeg;base64," + base64.b64encode(fetch(track["albumArt"])).decode()
    playing = state["source"] == "playing" and state["isPlaying"]
    label = "NOW PLAYING" if playing else f"LAST PLAYED · {ago(state['playedAt'])}" if state.get("playedAt") else "LAST PLAYED"
    return render(label, track["name"], track["artist"], art, playing)


def render(label, name, artist, art, playing):
    cover = (f'<image href="{art}" x="20" y="20" width="110" height="110" clip-path="url(#cover)" preserveAspectRatio="xMidYMid slice"/>'
             if art else f'<rect x="20" y="20" width="110" height="110" rx="10" fill="{CARD_LINE}"/>')
    spin = (f'<animateTransform attributeName="transform" type="rotate" from="0 75 75" to="360 75 75" dur="6s" repeatCount="indefinite"/>'
            if playing else "")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <clipPath id="cover"><rect x="20" y="20" width="110" height="110" rx="10"/></clipPath>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath>
    <radialGradient id="glow" cx="0.15" cy="0.5" r="0.7">
      <stop offset="0" stop-color="{PURPLE}" stop-opacity="0.28"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect width="{W}" height="{H}" fill="url(#glow)"/>
    <g>{spin}<circle cx="75" cy="75" r="60" fill="#05050b" stroke="{CARD_LINE}"/><circle cx="75" cy="75" r="44" fill="none" stroke="#1a1a2e"/></g>
    {cover}
    <text x="152" y="44" font-family="{MONO}" font-size="11" letter-spacing="2.5" fill="{CYAN}">{escape(label)}</text>
    <text x="152" y="80" font-family="{FONT}" font-size="24" font-weight="700" fill="{INK}">{escape(clip(name, 30))}</text>
    <text x="152" y="106" font-family="{FONT}" font-size="16" fill="{MUTED}">{escape(clip(artist, 40))}</text>
    <text x="152" y="128" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="{MUTED}" opacity="0.7">via Xomify</text>
    {bars(playing)}
    <rect width="{W}" height="{H}" rx="14" fill="none" stroke="{CARD_LINE}"/>
  </g>
</svg>
"""


out = ROOT / "dist" / "now-playing.svg"
out.parent.mkdir(exist_ok=True)
out.write_text(card(json.loads(fetch(API))))
