"""Lädt die Connect-Badges einmalig von shields.io und legt sie lokal unter assets/badges/ ab.

So hängt das README beim Anzeigen nicht von shields.io bzw. GitHubs Bild-Proxy ab.
Badges in BADGES anpassen, dann:
    python tools/make_badges.py
Die README-Zeilen zum Einfügen werden am Ende ausgegeben.
"""
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "badges"
STYLE = "for-the-badge"

# (Dateiname, Label, Text, Farbe, simple-icons-Logo, Link)
BADGES = [
    ("website", "Website", "ferrixx.de", "0d9488", "googlechrome", "https://ferrixx.de"),
    ("github", "GitHub", "ferrixx", "181717", "github", "https://github.com/ferrixx"),
    ("instagram", "Instagram", "justin_i._", "E4405F", "instagram", "https://www.instagram.com/justin_i._"),
    ("instagram-2fast", "Instagram", "2fast_techno", "E4405F", "instagram", "https://www.instagram.com/2fast_techno/"),
    ("discord", "Discord", "Join", "5865F2", "discord", "https://discord.gg/mDYH6G8"),
    ("youtube", "YouTube", "ferrixx", "FF0000", "youtube", "https://www.youtube.com/channel/UCAU4m_RlJoD6-3PA2woHHXg"),
    ("twitch", "Twitch", "ferrixx", "9146FF", "twitch", "https://www.twitch.tv/ferrixx"),
    ("steam", "Steam", "ferrixx", "000000", "steam", "https://steamcommunity.com/id/ferrixx"),
]


def esc(part: str) -> str:
    """shields.io-Escaping: '-' -> '--', '_' -> '__', dann URL-encoden."""
    return urllib.parse.quote(part.replace("-", "--").replace("_", "__"))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    lines = []
    for name, label, text, color, logo, link in BADGES:
        url = (
            f"https://img.shields.io/badge/{esc(label)}-{esc(text)}-{color}"
            f"?style={STYLE}&logo={logo}&logoColor=white"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "make-badges"})
        with urllib.request.urlopen(req, timeout=20) as r:
            svg = r.read()
        if not svg.lstrip().startswith(b"<svg"):
            raise SystemExit(f"keine SVG-Antwort für {name}")
        (OUT / f"{name}.svg").write_bytes(svg)
        alt = f"{label} {text}"
        lines.append(f'<a href="{link}"><img src="assets/badges/{name}.svg" alt="{alt}" /></a>')
        print(f"geschrieben: assets/badges/{name}.svg")
    print("\n".join(["", "README:"] + lines))


if __name__ == "__main__":
    main()
