"""Erzeugt assets/banner.svg mit eingebetteten (gesubsetteten) Schriften.

Texte, Farben, Stil und Schriften oben in CONFIG anpassen, dann:
    pip install fonttools brotli
    python tools/make_banner.py

Stile:
    "club"      animiert: Laser, Equalizer und Bass-Puls im Takt von CONFIG["bpm"]
    "mountains" statisch: Nachthimmel mit Bergsilhouette
"""
import base64
import io
import random
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent

CONFIG = {
    "output": ROOT / "assets" / "banner.svg",
    "style": "club",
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
    # nur für "club"
    "bpm": 140,
    "seed": 2013,
    "club": {
        "bg": ["#03030a", "#0a0a1f", "#12061f"],
        "neon": ["#2dd4bf", "#a855f7", "#ec4899"],
        "bars": 56,
        "lasers": 6,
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


def font_css(cfg: dict) -> str:
    name_font = subset_font_b64(cfg["font_name"], cfg["name"])
    lines_font = subset_font_b64(cfg["font_lines"], "".join(cfg["lines"]))
    return (
        f'@font-face {{ font-family: "BannerName"; src: url(data:font/woff2;base64,{name_font}) format("woff2"); }}\n'
        f'      @font-face {{ font-family: "BannerLines"; src: url(data:font/woff2;base64,{lines_font}) format("woff2"); }}'
    )


def text_lines(cfg: dict) -> tuple[str, str]:
    l1, l2 = (cfg["lines"] + ["", ""])[:2]
    return l1, l2


# ---------------------------------------------------------------- mountains --
def build_mountains(cfg: dict) -> str:
    w, h, c = cfg["width"], cfg["height"], cfg["colors"]
    l1, l2 = text_lines(cfg)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{cfg['name']} · {l1}">
  <defs>
    <style>
      {font_css(cfg)}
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


# --------------------------------------------------------------------- club --
def club_lasers(cfg: dict, beat: float) -> str:
    w, k = cfg["width"], cfg["club"]
    rnd = random.Random(cfg["seed"])
    out = []
    n = k["lasers"]
    for i in range(n):
        x = round(w * (i + 0.5) / n)
        color = k["neon"][i % len(k["neon"])]
        sweep = rnd.randint(18, 34)
        dur = round(beat * rnd.choice([8, 12, 16]), 3)
        delay = round(-beat * rnd.randint(0, 16), 3)
        direction = "alternate" if i % 2 else "alternate-reverse"
        out.append(
            f'<polygon points="{x},-6 {x - 5},330 {x + 5},330" fill="{color}" opacity="0.55" '
            f'style="transform-origin:{x}px -6px;--a:-{sweep}deg;--b:{sweep}deg;'
            f'animation:sweep {dur}s ease-in-out {delay}s infinite {direction}"/>'
        )
    return "\n    ".join(out)


def club_bars(cfg: dict, beat: float) -> str:
    w, h, k = cfg["width"], cfg["height"], cfg["club"]
    rnd = random.Random(cfg["seed"] + 1)
    n = k["bars"]
    step = w / n
    bw = step * 0.62
    out = []
    for i in range(n):
        x = round(i * step + (step - bw) / 2, 1)
        # in der Mitte höher, zu den Rändern flacher
        center = 1 - abs((i + 0.5) / n - 0.5) * 1.3
        bh = round(30 + 62 * center * rnd.uniform(0.55, 1.0), 1)
        dur = round(beat * rnd.choice([1, 2, 2, 4]), 3)
        delay = round(-rnd.uniform(0, dur), 3)
        out.append(
            f'<rect x="{x}" y="{h - bh}" width="{round(bw, 1)}" height="{bh}" rx="2" '
            f'style="animation:eq {dur}s ease-in-out {delay}s infinite alternate"/>'
        )
    return "\n      ".join(out)


def build_club(cfg: dict) -> str:
    w, h, c, k = cfg["width"], cfg["height"], cfg["colors"], cfg["club"]
    l1, l2 = text_lines(cfg)
    beat = 60 / cfg["bpm"]
    n0, n1, n2 = (k["neon"] + k["neon"] * 2)[:3]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{cfg['name']} · {l1}">
  <defs>
    <style>
      {font_css(cfg)}
      .name  {{ font-family: "BannerName", sans-serif; font-size: 80px; letter-spacing: 12px; }}
      .line1 {{ font-family: "BannerLines", sans-serif; font-size: 27px; letter-spacing: 4px; }}
      .line2 {{ font-family: "BannerLines", sans-serif; font-size: 20px; letter-spacing: 5px; }}
      .bars rect {{ transform-box: fill-box; transform-origin: 50% 100%; }}
      .kick {{ transform-box: fill-box; transform-origin: center; animation: kick {beat:.3f}s ease-out infinite; }}
      .flicker {{ animation: flicker 7s linear infinite; }}
      @keyframes sweep {{ from {{ transform: rotate(var(--a)); }} to {{ transform: rotate(var(--b)); }} }}
      @keyframes eq {{ from {{ transform: scaleY(0.25); }} to {{ transform: scaleY(1); }} }}
      @keyframes kick {{ 0% {{ opacity: 0.95; transform: scale(1.08); }} 100% {{ opacity: 0.35; transform: scale(0.92); }} }}
      @keyframes flicker {{ 0%, 41%, 43%, 45%, 100% {{ opacity: 1; }} 42%, 44% {{ opacity: 0.55; }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{k['bg'][0]}"/><stop offset="0.5" stop-color="{k['bg'][1]}"/><stop offset="1" stop-color="{k['bg'][2]}"/>
    </linearGradient>
    <linearGradient id="txt" x1="0" y1="0" x2="1" y2="0" spreadMethod="reflect">
      <stop offset="0" stop-color="{n0}"/><stop offset="0.5" stop-color="{n1}"/><stop offset="1" stop-color="{n2}"/>
      <animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="2 0" dur="{beat * 32:.3f}s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="barfill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{n1}"/><stop offset="1" stop-color="{n0}" stop-opacity="0.15"/>
    </linearGradient>
    <radialGradient id="pulse">
      <stop offset="0" stop-color="{n1}" stop-opacity="0.55"/><stop offset="0.6" stop-color="{n2}" stop-opacity="0.12"/><stop offset="1" stop-color="{n2}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.15" stop-color="#fff"/><stop offset="0.85" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <mask id="edges"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>
    <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
      <feGaussianBlur stdDeviation="7" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="beam"><feGaussianBlur stdDeviation="2.2"/></filter>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#bg)"/>
  <g filter="url(#beam)" style="mix-blend-mode:screen">
    {club_lasers(cfg, beat)}
  </g>
  <ellipse class="kick" cx="{w // 2}" cy="118" rx="420" ry="120" fill="url(#pulse)"/>
  <g mask="url(#edges)">
    <g class="bars" fill="url(#barfill)" opacity="0.8">
      {club_bars(cfg, beat)}
    </g>
  </g>
  <text x="{w // 2}" y="112" text-anchor="middle" class="name flicker" fill="url(#txt)" filter="url(#glow)">{cfg['name']}</text>
  <text x="{w // 2}" y="158" text-anchor="middle" class="line1" fill="{c['line_1']}">{l1}</text>
  <text x="{w // 2}" y="190" text-anchor="middle" class="line2" fill="{c['line_2']}">{l2}</text>
</svg>
"""


STYLES = {"club": build_club, "mountains": build_mountains}


if __name__ == "__main__":
    svg = STYLES[CONFIG["style"]](CONFIG)
    CONFIG["output"].write_text(svg, encoding="utf-8")
    print(f"geschrieben: {CONFIG['output']} ({CONFIG['style']}, {len(svg) // 1024} KB)")
