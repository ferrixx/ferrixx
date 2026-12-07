"""Erzeugt assets/banner.svg mit eingebetteten (gesubsetteten) Schriften.

Texte, Farben und Schriften oben in CONFIG anpassen, dann:
    pip install fonttools brotli
    python tools/make_banner.py
"""
import base64
import io
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent

CONFIG = {
    "output": ROOT / "assets" / "banner.svg",
    "width": 1200,
    "height": 300,
    "name": "FERRIXX",
    "lines": [
        "Event Organizer · Developer · DJ · Nightlife",
        "since 2013 · born in 2002",
    ],
    # Schriftdateien (woff2/ttf, z. B. aus @fontsource/orbitron bzw. @fontsource/rajdhani)
    "font_name": ROOT / "tools" / "fonts" / "orbitron-latin-800-normal.woff2",
    "font_lines": ROOT / "tools" / "fonts" / "rajdhani-latin-600-normal.woff2",
    "colors": {
        "sky": ["#0f172a", "#134e4a", "#065f46"],
        "name": ["#5eead4", "#a7f3d0"],
        "line_1": "#e2e8f0",
        "line_2": "#94a3b8",
    },
}


def subset_font_b64(path: Path, text: str) -> str:
    """Schrift auf die benötigten Zeichen reduzieren und als base64-woff2 zurückgeben."""
    font = TTFont(path)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def build_svg(cfg: dict) -> str:
    w, h, c = cfg["width"], cfg["height"], cfg["colors"]
    name_font = subset_font_b64(cfg["font_name"], cfg["name"])
    lines_font = subset_font_b64(cfg["font_lines"], "".join(cfg["lines"]))
    l1, l2 = (cfg["lines"] + ["", ""])[:2]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{cfg['name']} · {l1}">
  <defs>
    <style>
      @font-face {{ font-family: "BannerName"; src: url(data:font/woff2;base64,{name_font}) format("woff2"); }}
      @font-face {{ font-family: "BannerLines"; src: url(data:font/woff2;base64,{lines_font}) format("woff2"); }}
      .name  {{ font-family: "BannerName", sans-serif; font-size: 78px; letter-spacing: 10px; }}
      .line1 {{ font-family: "BannerLines", sans-serif; font-size: 27px; letter-spacing: 3px; }}
      .line2 {{ font-family: "BannerLines", sans-serif; font-size: 21px; letter-spacing: 3px; }}
    </style>
    <linearGradient id="sky" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{c['sky'][0]}"/><stop offset="0.55" stop-color="{c['sky'][1]}"/><stop offset="1" stop-color="{c['sky'][2]}"/>
    </linearGradient>
    <linearGradient id="txt" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{c['name'][0]}"/><stop offset="1" stop-color="{c['name'][1]}"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#sky)"/>
  <g fill="#e2e8f0" opacity="0.7">
    <circle cx="90" cy="40" r="1.6"/><circle cx="210" cy="75" r="1.2"/><circle cx="330" cy="30" r="1.8"/>
    <circle cx="880" cy="45" r="1.4"/><circle cx="990" cy="80" r="1.1"/><circle cx="1120" cy="35" r="1.7"/>
    <circle cx="760" cy="25" r="1.2"/><circle cx="460" cy="60" r="1"/>
  </g>
  <path d="M0 240 L120 170 L210 225 L330 150 L450 230 L560 180 L680 235 L800 160 L930 225 L1050 175 L1200 230 L1200 300 L0 300 Z" fill="#064e3b" opacity="0.85"/>
  <path d="M0 270 L90 230 L190 265 L300 220 L420 268 L540 235 L660 272 L780 228 L900 266 L1020 232 L1200 270 L1200 300 L0 300 Z" fill="#022c22"/>
  <text x="{w // 2}" y="112" text-anchor="middle" class="name" fill="url(#txt)">{cfg['name']}</text>
  <text x="{w // 2}" y="160" text-anchor="middle" class="line1" fill="{c['line_1']}">{l1}</text>
  <text x="{w // 2}" y="194" text-anchor="middle" class="line2" fill="{c['line_2']}">{l2}</text>
</svg>
"""


if __name__ == "__main__":
    CONFIG["output"].write_text(build_svg(CONFIG), encoding="utf-8")
    print(f"geschrieben: {CONFIG['output']}")
