#!/usr/bin/env python3
"""
Ionity Partition Master - Icon Pack Generator
=============================================
Generates the Ionity Global-branded icon pack for Partition Master.

Brand tokens: https://index.ionity.co.za  (ionity-tokens.json v1.1.0)
  - purple #5746E3  |  teal #00D4B8  |  cyan #00D2FF
  - surface bg #0B0D12  |  surface-1 #151922  |  border #242B38
  - brand gradient: #5746E3 -> #00D4B8 -> #00D2FF

Author: Johan Wilhelm van Antwerp | Ionity Global (Pty) Ltd - Policy 986 AED
Outputs: SVG sources (hand-authored) + PNG/ICO/WebP/SVG renders.
"""
from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "icons"
SVG = ICONS / "svg"
PNG = ICONS / "png"
ICO = ICONS / "ico"
WEB = ICONS / "web"

for d in (SVG, PNG, ICO, WEB):
    d.mkdir(parents=True, exist_ok=True)

# --- Brand tokens (from ionity-tokens.json v1.1.0) -------------------------
PURPLE = (87, 70, 227)
TEAL = (0, 212, 184)
CYAN = (0, 210, 255)
BG = (11, 13, 18)
SURFACE1 = (21, 25, 34)
BORDER = (36, 43, 56)
INK = (6, 6, 30)
TEXT = (231, 235, 242)
MUTED = (139, 147, 164)

SIZES = [16, 24, 32, 48, 64, 128, 256, 512, 1024]


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))


def gradient_color(t):
    """Brand gradient: purple -> teal -> cyan, t in [0,1]."""
    if t <= 0.5:
        return lerp(PURPLE, TEAL, t / 0.5)
    return lerp(TEAL, CYAN, (t - 0.5) / 0.5)


def rounded_rect_mask(size, radius, inset=0):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle(
        [inset, inset, size - 1 - inset, size - 1 - inset],
        radius=radius,
        fill=255,
    )
    return m


def make_gradient(size):
    """Diagonal brand gradient canvas."""
    g = Image.new("RGB", (size, size))
    px = g.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * (size - 1))
            t = min(1.0, max(0.0, t))
            px[x, y] = gradient_color(t)
    return g


def draw_stack_layer(d, S, i, alpha=255):
    """One disk/plate in the partition stack (a machined slab with side wall)."""
    w = S * 0.62
    h = S * 0.105
    x0 = (S - w) / 2
    y0 = S * 0.215 + i * (S * 0.148)
    x1 = x0 + w
    y1 = y0 + h
    r = h / 2
    depth = S * 0.034
    # side / depth (darker band under the top face)
    d.rounded_rectangle([x0, y0 + depth, x1, y1 + depth], radius=r,
                        fill=(*BG, min(255, alpha + 60)))
    # top face
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=(255, 255, 255, alpha))
    # inner groove for depth
    d.line([x0 + w * 0.20, y0 + h * 0.66, x1 - w * 0.20, y0 + h * 0.66],
           fill=(*BG, 90), width=max(1, int(S * 0.006)))


def render_icon(size, variant="main"):
    """Render a single icon at given size. variant: main|small|mono|plate"""
    S = size
    if variant == "small":
        # simplified for <=48px: fewer marks, bolder
        pass

    grad = make_gradient(S).convert("RGBA")
    mask = rounded_rect_mask(S, radius=max(2, int(S * 0.23)))
    icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    icon.paste(grad, (0, 0), mask)

    # dark inner field for contrast (slight vignette)
    vig = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.rounded_rectangle([S * 0.055, S * 0.055, S * 0.945, S * 0.945],
                         radius=int(S * 0.19), fill=(*BG, 205))
    vig.putalpha(Image.composite(vig.getchannel("A"), Image.new("L", (S, S), 0),
                                 rounded_rect_mask(S, radius=max(2, int(S * 0.23)))))
    icon = Image.alpha_composite(icon, vig)

    d = ImageDraw.Draw(icon, "RGBA")

    # brand gradient -> transparent overlay won't help with ImageDraw; draw white/teal accents
    accent = (0, 244, 214, 255) if variant != "mono" else (255, 255, 255, 255)

    # --- partition stack: 4 plates (drawn bottom-up so each sits on the next) ----
    n_layers = 4 if S >= 64 else 3
    for i in range(n_layers - 1, -1, -1):
        a = 255 - i * 12
        draw_stack_layer(d, S, i, alpha=a)

    # accent slot on the 2nd layer (the "active" partition)
    w = S * 0.62
    h = S * 0.105
    x0 = (S - w) / 2
    for idx, frac, col in ((0, 0.22, (255, 255, 255, 150)),
                           (1, 0.34, accent),
                           (2, 0.46, (255, 255, 255, 115)),
                           (3, 0.26, (255, 255, 255, 95))):
        if idx >= n_layers:
            continue
        y0 = S * 0.215 + idx * (S * 0.148)
        d.rounded_rectangle([x0 + w * 0.075, y0 + h * 0.28,
                             x0 + w * 0.075 + w * frac, y0 + h * 0.72],
                            radius=h * 0.22, fill=col)

    # --- crown: brand node mark ------------------------------------------------------
    # central orb with orbit ring on top
    cx, cy = S * 0.5, S * 0.085
    r = S * 0.030
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=accent)
    d.ellipse([cx - r * 2.4, cy - r * 2.4, cx + r * 2.4, cy + r * 2.4],
              outline=(255, 255, 255, 170), width=max(1, int(S * 0.012)))

    # --- wordmark for large sizes ------------------------------------------------------
    if S >= 512:
        try:
            from PIL import ImageFont
            font_path = None
            for cand in [
                r"C:\Windows\Fonts\SegUIVar.ttf",
                r"C:\Windows\Fonts\segoeuib.ttf",
                r"C:\Windows\Fonts\segoeui.ttf",
                r"C:\Windows\Fonts\arialbd.ttf",
            ]:
                if os.path.exists(cand):
                    font_path = cand
                    break
            if font_path:
                f = ImageFont.truetype(font_path, int(S * 0.075))
                text = "IONITY"
                tb = d.textbbox((0, 0), text, font=f)
                tw = tb[2] - tb[0]
                d.text(((S - tw) / 2, S * 0.845), text, font=f, fill=(255, 255, 255, 210))
                f2 = ImageFont.truetype(font_path, int(S * 0.043))
                t2 = "PARTITION MASTER"
                tb2 = d.textbbox((0, 0), t2, font=f2)
                tw2 = tb2[2] - tb2[0]
                d.text(((S - tw2) / 2, S * 0.925), t2, font=f2, fill=(180, 240, 250, 200))
        except Exception:
            pass

    # final outer ring
    d.rounded_rectangle([S * 0.02, S * 0.02, S * 0.98, S * 0.98],
                        radius=int(S * 0.22),
                        outline=(255, 255, 255, 40), width=max(1, int(S * 0.008)))
    return icon


# --- hand-authored SVG sources -------------------------------------------------------------
SVG_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{w}" viewBox="0 0 512 512" role="img" aria-label="Ionity Partition Master">
  <title>Ionity Partition Master</title>
  <desc>Ionity Global (Pty) Ltd - Partition Master. Policy 986 AED. (c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2</desc>
  <defs>
    <linearGradient id="ionGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#5746E3"/>
      <stop offset="50%" stop-color="#00D4B8"/>
      <stop offset="100%" stop-color="#00D2FF"/>
    </linearGradient>
    <linearGradient id="ionField" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0B0D12"/>
      <stop offset="100%" stop-color="#06061E"/>
    </linearGradient>
    <filter id="soft" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="6"/>
    </filter>
  </defs>
  <rect x="8" y="8" width="496" height="496" rx="112" fill="url(#ionGrad)"/>
  <rect x="40" y="40" width="432" height="432" rx="92" fill="url(#ionField)" opacity="0.94"/>
  <!-- orbit crown: Ionity node mark -->
  <circle cx="256" cy="86" r="14" fill="#00F4D6"/>
  <circle cx="256" cy="86" r="34" fill="none" stroke="#E7EBF2" stroke-opacity="0.55" stroke-width="6"/>
  <!-- partition stack: machined slabs with side walls -->
  <g>
    <rect x="100" y="170" width="312" height="58" rx="29" fill="#0B0D12"/>
    <rect x="100" y="138" width="312" height="58" rx="29" fill="#FFFFFF"/>
    <rect x="100" y="258" width="312" height="58" rx="29" fill="#0B0D12"/>
    <rect x="100" y="226" width="312" height="58" rx="29" fill="#FFFFFF"/>
    <rect x="100" y="346" width="312" height="58" rx="29" fill="#0B0D12"/>
    <rect x="100" y="314" width="312" height="58" rx="29" fill="#FFFFFF"/>
    <rect x="100" y="434" width="312" height="58" rx="29" fill="#0B0D12"/>
    <rect x="100" y="402" width="312" height="58" rx="29" fill="#FFFFFF"/>
  </g>
  <!-- active partition slot (teal) + fill rails -->
  <rect x="126" y="162" width="60" height="26" rx="13" fill="#FFFFFF" fill-opacity="0.55"/>
  <rect x="126" y="250" width="104" height="26" rx="13" fill="#00F4D6"/>
  <rect x="126" y="338" width="140" height="26" rx="13" fill="#FFFFFF" fill-opacity="0.42"/>
  <rect x="126" y="426" width="76" height="26" rx="13" fill="#FFFFFF" fill-opacity="0.30"/>
  <g fill="none" stroke="#0B0D12" stroke-opacity="0.55" stroke-width="5">
    <path d="M150 196 H 362"/><path d="M150 284 H 362"/><path d="M150 372 H 362"/><path d="M150 460 H 362"/>
  </g>
  <rect x="44" y="44" width="424" height="424" rx="88" fill="none" stroke="#FFFFFF" stroke-opacity="0.12" stroke-width="4"/>
</svg>
"""


def write_svgs():
    names = {
        "partition-master.svg": 512,
        "partition-master-1024.svg": 1024,
        "partition-master-256.svg": 256,
        "partition-master-64.svg": 64,
    }
    for name, w in names.items():
        (SVG / name).write_text(SVG_TEMPLATE.replace("{w}", str(w)), encoding="utf-8")
    # monochrome mark (Policy-safe, white on transparent)
    mono = """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Ionity Partition Master - monochrome</title>
  <g fill="#FFFFFF">
    <circle cx="256" cy="86" r="14"/><circle cx="256" cy="86" r="34" fill="none" stroke="#FFFFFF" stroke-width="6"/>
    <rect x="112" y="150" width="288" height="52" rx="26"/>
    <rect x="112" y="222" width="288" height="52" rx="26"/>
    <rect x="112" y="294" width="288" height="52" rx="26"/>
    <rect x="112" y="366" width="288" height="52" rx="26"/>
  </g>
</svg>
"""
    (SVG / "partition-master-mono.svg").write_text(mono, encoding="utf-8")


def write_wordmark():
    """Horizontal wordmark: node mark + IONITY PARTITION MASTER."""
    wm = """<svg xmlns="http://www.w3.org/2000/svg" width="960" height="240" viewBox="0 0 960 240">
  <title>Ionity Partition Master - wordmark</title>
  <defs>
    <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#5746E3"/><stop offset="50%" stop-color="#00D4B8"/><stop offset="100%" stop-color="#00D2FF"/>
    </linearGradient>
  </defs>
  <rect x="24" y="24" width="192" height="192" rx="46" fill="url(#g)"/>
  <rect x="44" y="44" width="152" height="152" rx="38" fill="#0B0D12" opacity="0.92"/>
  <g fill="#0B0D12">
    <rect x="66" y="86" width="108" height="20" rx="10"/>
    <rect x="66" y="114" width="108" height="20" rx="10"/>
    <rect x="66" y="142" width="108" height="20" rx="10"/>
    <rect x="66" y="170" width="108" height="20" rx="10"/>
  </g>
  <g fill="#FFFFFF">
    <rect x="66" y="68" width="108" height="20" rx="10"/>
    <rect x="66" y="96" width="108" height="20" rx="10"/>
    <rect x="66" y="124" width="108" height="20" rx="10"/>
    <rect x="66" y="152" width="108" height="20" rx="10"/>
  </g>
  <rect x="74" y="101" width="40" height="10" rx="5" fill="#00F4D6"/>
  <circle cx="120" cy="66" r="7" fill="#00F4D6"/>
  <text x="260" y="126" font-family="'Segoe UI', 'Inter', system-ui, sans-serif" font-size="64" font-weight="700" fill="#FFFFFF">IONITY</text>
  <text x="260" y="176" font-family="'Segoe UI', 'Inter', system-ui, sans-serif" font-size="28" font-weight="600" letter-spacing="6" fill="#8B93A4">PARTITION MASTER</text>
  <rect x="260" y="190" width="420" height="3" rx="1.5" fill="url(#g)" opacity="0.9"/>
</svg>
"""
    (ROOT / "assets" / "partition-master-wordmark.svg").write_text(wm, encoding="utf-8")


def write_pngs():
    for size in SIZES:
        icon = render_icon(size)
        icon.save(PNG / f"partition-master-{size}.png")
        if size in (16, 24, 32, 48):
            icon.save(ICO / f"partition-master-{size}.ico", format="ICO",
                      sizes=[(size, size)])
    # multi-resolution ico
    base = render_icon(256)
    base.save(ICO / "partition-master.ico", format="ICO",
              sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    # WebP
    for size in (64, 128, 256, 512):
        render_icon(size).save(WEB / f"partition-master-{size}.webp", format="WEBP", quality=92)
    # favicon
    render_icon(64).save(WEB / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])


def write_preview():
    """Comparison preview sheet."""
    sheet = Image.new("RGBA", (1280, 720), (*BG, 255))
    d = ImageDraw.Draw(sheet)
    x = 40
    for size in (16, 32, 64, 128, 256):
        ic = render_icon(size)
        sheet.alpha_composite(ic, (x, 80))
        x += size + 32
    # title
    try:
        from PIL import ImageFont
        f = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 44)
        d.text((40, 470), "IONITY  PARTITION MASTER", font=f, fill=(255, 255, 255, 255))
        f2 = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 20)
        d.text((40, 540), "Icon pack preview  |  Ionity Global (Pty) Ltd  |  Policy 986 AED  |  2018-2026 TM2", font=f2, fill=(139, 147, 164, 255))
    except Exception:
        pass
    sheet.save(ROOT / "assets" / "icon-pack-preview.png")


if __name__ == "__main__":
    write_svgs()
    write_wordmark()
    write_pngs()
    write_preview()
    print("Icon pack generated ->", ICONS)
    for p in sorted(ICONS.rglob("*")):
        if p.is_file():
            print(" ", p.relative_to(ROOT), p.stat().st_size, "bytes")
