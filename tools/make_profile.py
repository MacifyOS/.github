#!/usr/bin/env python3
"""Draw the images of the organization profile: a banner and one card per project.

Everything is SVG rendered with Inkscape at 2x, so the README stays sharp on any screen.
Icons come from the sibling repositories (macify, dictado, artwork) checked out next to this one.

Usage: tools/make_profile.py
"""

from __future__ import annotations

import subprocess
import tempfile
from functools import cache
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "profile/images"
SIBLINGS = ROOT.parent

PEACH, ORCHID, INDIGO, NIGHT, CARD = "#FFB27A", "#C46BEA", "#4F6BF5", "#120F1D", "#1B1838"
MUTED = "#A9A4C8"
SPARK = "M0 -118 C9 -34 34 -9 118 0 C34 9 9 34 0 118 C-9 34 -34 9 -118 0 C-34 -9 -9 -34 0 -118 Z"


def gradient(id_: str, x1: float, y1: float, x2: float, y2: float, *colors: str) -> str:
    stops = "".join(f'<stop offset="{i / (len(colors) - 1):g}" stop-color="{c}"/>' for i, c in enumerate(colors))
    return (
        f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'gradientUnits="userSpaceOnUse">{stops}</linearGradient>'
    )


def glow(id_: str, cx: float, cy: float, r: float, color: str, opacity: float) -> str:
    return (
        f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{color}" stop-opacity="{opacity}"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
    )


def sparks(cx: float, cy: float, scale: float) -> str:
    """The brand mark: a gradient spark and a small peach one."""
    return (
        f'<g transform="translate({cx:g} {cy:g}) scale({scale:g})">'
        f'<path d="{SPARK}" transform="translate(-14 10) scale(0.92)" fill="url(#brand)"/>'
        f'<path d="{SPARK}" transform="translate(82 -82) scale(0.3)" fill="url(#ember)"/></g>'
    )


BRAND_DEFS = gradient("brand", -120, -100, 100, 120, PEACH, ORCHID, INDIGO) + gradient(
    "ember", 50, -114, 114, -50, "#FFD3A8", "#FF9A6B"
)


def render(svg: str, name: str, width: int) -> None:
    """Rasterize with Inkscape (a snap, so the temporary file lives under $HOME)."""
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".svg", dir=ROOT, delete=False) as tmp:
        tmp.write(svg)
    try:
        subprocess.run(
            ["inkscape", tmp.name, "--export-type=png", f"--export-width={width}", f"--export-filename={OUT / name}"],
            check=True,
            capture_output=True,
        )
    finally:
        Path(tmp.name).unlink()


INTER = Path.home() / ".local/share/fonts/macify/Inter-Regular.otf"


@cache
def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(INTER), size)


def text_width(text: str, size: int) -> float:
    return font(size).getlength(text)


def chip(x: float, y: float, text: str, size: int = 22) -> tuple[str, float]:
    """A small glass label; returns its SVG and its width, measured with Inter itself."""
    width = text_width(text, size) + size * 1.6
    height = size * 1.9
    return (
        f'<rect x="{x}" y="{y}" width="{width:.0f}" height="{height:.0f}" rx="{height / 2:.0f}" '
        f'fill="#fff" fill-opacity="0.08" stroke="#fff" stroke-opacity="0.16"/>'
        f'<text x="{x + width / 2:.0f}" y="{y + height * 0.66:.0f}" text-anchor="middle" font-family="Inter" '
        f'font-size="{size}" fill="#E7E4F5">{text}</text>',
        width,
    )


def banner() -> str:
    w, h = 1280, 440
    defs = BRAND_DEFS + "".join(
        [
            glow("a", w * 0.12, h * 1.15, w * 0.45, INDIGO, 0.55),
            glow("b", w * 0.55, h * 1.3, w * 0.5, ORCHID, 0.45),
            glow("c", w * 0.92, h * 1.1, w * 0.4, PEACH, 0.40),
            glow("d", w * 0.5, -h * 0.4, w * 0.6, "#2A2360", 0.6),
        ]
    )
    body = [
        f'<clipPath id="r"><rect width="{w}" height="{h}" rx="28"/></clipPath><g clip-path="url(#r)">',
        f'<rect width="{w}" height="{h}" fill="{NIGHT}"/>',
        *(f'<rect width="{w}" height="{h}" fill="url(#{g})"/>' for g in "abcd"),
        *(
            f'<circle cx="{x * w:.0f}" cy="{y * h:.0f}" r="{r}" fill="#fff" fill-opacity="0.4"/>'
            for x, y, r in [(0.07, 0.15, 1.6), (0.21, 0.32, 1.1), (0.33, 0.1, 1.3), (0.68, 0.14, 1.2),
                            (0.81, 0.3, 1.6), (0.93, 0.12, 1.1), (0.45, 0.06, 1.0), (0.6, 0.36, 0.9)]
        ),
        sparks(344, 186, 0.78),
        '<text x="464" y="228" font-family="Inter" font-size="120" font-weight="700" letter-spacing="-4" '
        'fill="#fff">macify</text>',
        '<text x="864" y="228" font-family="Inter" font-size="120" font-weight="400" fill="#fff" '
        'fill-opacity="0.72">OS</text>',
        f'<text x="{w / 2}" y="318" text-anchor="middle" font-family="Inter" font-size="30" fill="{MUTED}">'
        "A calm desktop, based on Ubuntu.</text>",
    ]
    labels = ["Ubuntu 26.04", "GNOME", "Private by default", "Open source"]
    widths = [text_width(t, 22) + 22 * 1.6 for t in labels]
    x = (w - sum(widths) - 14 * (len(labels) - 1)) / 2
    for text in labels:
        svg, width = chip(x, 352, text)
        body.append(svg)
        x += width + 14
    body.append("</g>")
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><defs>{defs}</defs>{"".join(body)}</svg>'


def card(icon: str, title: str, lines: tuple[str, str], tags: list[str]) -> str:
    w, h = 620, 300
    defs = BRAND_DEFS + glow("g", w * 0.95, -h * 0.1, w * 0.7, ORCHID, 0.22)
    body = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="28" fill="{CARD}" stroke="#fff" '
        'stroke-opacity="0.08" stroke-width="2"/>',
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="28" fill="url(#g)"/>',
        icon,
        f'<text x="156" y="88" font-family="Inter" font-size="40" font-weight="600" fill="#fff">{title}</text>',
        f'<text x="156" y="128" font-family="Inter" font-size="23" fill="{MUTED}">{lines[0]}</text>',
        f'<text x="156" y="160" font-family="Inter" font-size="23" fill="{MUTED}">{lines[1]}</text>',
    ]
    x = 40.0
    for text in tags:
        svg, width = chip(x, 222, text, 19)
        body.append(svg)
        x += width + 10
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><defs>{defs}</defs>{"".join(body)}</svg>'


def image(path: Path) -> str:
    return f'<image x="36" y="40" width="96" height="96" href="{path.as_uri()}"/>'


def tile_with_sparks() -> str:
    return (
        '<rect x="36" y="40" width="96" height="96" rx="24" fill="#2A2450" stroke="#fff" stroke-opacity="0.12"/>'
        + sparks(84, 88, 0.3)
    )


def palette_icon() -> str:
    return (
        '<rect x="36" y="40" width="96" height="96" rx="24" fill="#2A2450" stroke="#fff" stroke-opacity="0.12"/>'
        f'<circle cx="72" cy="78" r="22" fill="{PEACH}" fill-opacity="0.95"/>'
        f'<circle cx="96" cy="78" r="22" fill="{ORCHID}" fill-opacity="0.85"/>'
        f'<circle cx="84" cy="100" r="22" fill="{INDIGO}" fill-opacity="0.85"/>'
    )


def main() -> None:
    render(banner(), "banner.png", 2560)
    cards = {
        "card-macify-os.png": card(
            tile_with_sparks(), "Macify OS", ("Ubuntu with Macify and Dictado built in,", "and its own boot and login."),
            ["Ubuntu 26.04", "ISO", "GRUB · Plymouth"],
        ),
        "card-macify.png": card(
            image(SIBLINGS / "macify/docs/assets/img/icon.svg"), "Macify",
            ("Menu bar, dock, Live Activities and", "Control Center for GNOME, in one click."),
            ["GNOME 50", "Python", "Reversible"],
        ),
        "card-dictado.png": card(
            image(SIBLINGS / "dictado/docs/assets/img/icon.svg"), "Dictado",
            ("Speak and it types. Whisper runs on", "your computer: nothing leaves it."),
            ["Linux", "Windows", "Offline"],
        ),
        "card-artwork.png": card(
            palette_icon(), "Artwork", ("The logo, colors and type, as editable", "SVGs anyone can reuse."),
            ["Inkscape", "CC BY-SA 4.0"],
        ),
    }
    for name, svg in cards.items():
        render(svg, name, 1240)
    print(f"Rendered {len(cards) + 1} images in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
