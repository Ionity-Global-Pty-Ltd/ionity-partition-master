#!/usr/bin/env python3
"""
Ionity Partition Master - Icon Pack Generator
=============================================
Generates the Ionity Global / Format-branded icon pack for Partition Master.

Brand tokens: https://index.ionity.co.za  (ionity-tokens.json v1.1.0)
  - purple #5746E3  |  teal #00D4B8  |  cyan #00D2FF
  - surface bg #0B0D12  |  surface-1 #151922  |  border #242B38
  - brand gradient: #5746E3 -> #00D4B8 -> #00D2FF
  - dark site language (ionity.co.za v19.2): bg #07080D, cyan #00D2FF, violet #7A5CFF

Uniform mark: Ionity node orb (orbit ring + focal node) above a four-plate
partition stack, the active slot in brand teal. One geometry, one clear space
(0.25 x mark height), one gradient - rendered at every canonical size.

Author: Johan Wilhelm van Antwerp | Ionity Global (Pty) Ltd - Policy 986 AED
Outputs: SVG sources (hand-authored) + PNG/ICO/WebP/SVG renders.
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "icons"
SVG = ICONS / "svg"
PNG = ICONS / "png"
ICO = ICONS / "ico"
WEB = ICONS / "web"
UNIFORM = ICONS / "uniform"          # canonical square set (app / store / PWA)
IOS = ICONS / "ios"                  # iOS home-screen set (no alpha, 1024 master)
ANDROID = ICONS / "android"          # Android adaptive icon layers + mipmap set

for d in (SVG, PNG, ICO, WEB, UNIFORM, IOS, ANDROID):
    d.mkdir(parents=True, exist_ok=True)

# --- Brand tokens (ionity-tokens.json v1.1.0 + ionity.co.za v19.2 dark) -----
PURPLE = (87, 70, 227)
TEAL = (0, 212, 184)
CYAN = (0, 210, 255)
BG = (11, 13, 18)
BG2 = (7, 8, 13)
SURFACE1 = (21, 25, 34)
BORDER = (36, 43, 56)
INK = (6, 6, 30)
TEXT = (231, 235, 242)
MUTED = (139, 147, 164)
TEAL_HI = (0, 244, 214)

SIZES = [16, 24, 32, 48, 64, 128, 256, 512, 1024]

# Uniform grid: every size is a power-of-two step of the same 512-unit grid.
GRID = 512
# Clear space = 25% of mark height on every side -> mark box = 0.5 * canvas
CLEAR = 0.25
MARK = 1 - 2 * CLEAR


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))


def gradient_color(t):
    if t <= 0.5:
        return lerp(PURPLE, TEAL, t / 0.5)
    return lerp(TEAL, CYAN, (t - 0.5) / 0.5)


def rounded_rect_mask(size, radius, inset=0):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([inset, inset, size - 1 - inset, size - 1 - inset], radius=radius, fill=255)
    return m


def make_gradient(size):
    g = Image.new("RGB", (size, size))
    px = g.load()
    n = max(1, size - 1)
    for y in range(size):
        for x in range(size):
            t = min(1.0, max(0.0, (x + y) / (2 * n)))
            px[x, y] = gradient_color(t)
    return g


def draw_stack_layer(d, S, i, alpha=255):
    """One machined slab of the partition stack (top face + darker side wall)."""
    w = S * 0.62
    h = S * 0.105
    x0 = (S - w) / 2
    y0 = S * 0.215 + i * (S * 0.148)
    x1 = x0 + w
    y1 = y0 + h
    r = h / 2
    depth = S * 0.034
    d.rounded_rectangle([x0, y0 + depth, x1, y1 + depth], radius=r, fill=(*BG, min(255, alpha + 60)))
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=(255, 255, 255, alpha))
    d.line([x0 + w * 0.20, y0 + h * 0.66, x1 - w * 0.20, y0 + h * 0.66],
           fill=(*BG, 90), width=max(1, int(S * 0.006)))


def _font(size):
    for cand in (r"C:\Windows\Fonts\SegUIVar.ttf", r"C:\Windows\Fonts\segoeuib.ttf",
                 r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        if os.path.exists(cand):
            try:
                return ImageFont.truetype(cand, size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_icon(size, maskable=False, square=False, mono=False):
    """Canonical mark render.

    maskable=True  -> full-bleed gradient (Android adaptive foreground is separate).
    square=True    -> iOS: square corners, opaque, no rounded mask.
    mono=True      -> white single-colour glyph on transparent.
    """
    S = size
    if mono:
        icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(icon, "RGBA")
        _draw_mark(d, S, accent=(255, 255, 255, 255), mono=True)
        return icon

    if square:
        icon = make_gradient(S).convert("RGBA")
    elif maskable:
        icon = make_gradient(S).convert("RGBA")
    else:
        grad = make_gradient(S).convert("RGBA")
        mask = rounded_rect_mask(S, radius=max(2, int(S * 0.23)))
        icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        icon.paste(grad, (0, 0), mask)

    # dark inner field
    inner_r = max(2, int(S * 0.19))
    vig = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.rounded_rectangle([S * 0.055, S * 0.055, S * 0.945, S * 0.945], radius=inner_r, fill=(*BG, 205))
    if square or maskable:
        icon = Image.alpha_composite(icon, vig)
    else:
        vig.putalpha(Image.composite(vig.getchannel("A"), Image.new("L", (S, S), 0),
                                     rounded_rect_mask(S, radius=max(2, int(S * 0.23)))))
        icon = Image.alpha_composite(icon, vig)

    d = ImageDraw.Draw(icon, "RGBA")
    _draw_mark(d, S, accent=(*TEAL_HI, 255), mono=False)

    # outer hairline (not on full-bleed maskable)
    if not square and not maskable:
        d.rounded_rectangle([S * 0.02, S * 0.02, S * 0.98, S * 0.98], radius=int(S * 0.22),
                            outline=(255, 255, 255, 40), width=max(1, int(S * 0.008)))
    return icon


def _draw_mark(d, S, accent=(0, 244, 214, 255), mono=False):
    """The uniform mark: orbit crown + four-plate stack + accent slot."""
    n_layers = 4 if S >= 64 else 3
    for i in range(n_layers - 1, -1, -1):
        draw_stack_layer(d, S, i, alpha=255 - i * 12)

    w = S * 0.62
    h = S * 0.105
    x0 = (S - w) / 2
    slots = ((0, 0.22, (255, 255, 255, 150)),
             (1, 0.34, accent),
             (2, 0.46, (255, 255, 255, 115)),
             (3, 0.26, (255, 255, 255, 95)))
    for idx, frac, col in slots:
        if idx >= n_layers:
            continue
        if mono and idx != 1:
            col = (255, 255, 255, 190)
        y0 = S * 0.215 + idx * (S * 0.148)
        d.rounded_rectangle([x0 + w * 0.075, y0 + h * 0.28,
                             x0 + w * 0.075 + w * frac, y0 + h * 0.72],
                            radius=h * 0.22, fill=col)

    # orbit crown
    cx, cy = S * 0.5, S * 0.085
    r = S * 0.030
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=accent)
    d.ellipse([cx - r * 2.4, cy - r * 2.4, cx + r * 2.4, cy + r * 2.4],
              outline=(255, 255, 255, 170), width=max(1, int(S * 0.012)))

    if S >= 512:
        try:
            f = _font(int(S * 0.075))
            text = "IONITY"
            tb = d.textbbox((0, 0), text, font=f)
            d.text(((S - (tb[2] - tb[0])) / 2, S * 0.845), text, font=f, fill=(255, 255, 255, 210))
            f2 = _font(int(S * 0.043))
            t2 = "PARTITION MASTER"
            tb2 = d.textbbox((0, 0), t2, font=f2)
            d.text(((S - (tb2[2] - tb2[0])) / 2, S * 0.925), t2, font=f2, fill=(180, 240, 250, 200))
        except Exception:
            pass


def render_maskable_foreground(size):
    """Android adaptive foreground: mark at 72% of canvas, transparent bg."""
    S = size
    icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    inner = int(S * 0.72)
    m = render_icon(inner, maskable=True)
    # punch a transparent hole for the field: use the mark geometry directly
    icon.paste(m, ((S - inner) // 2, (S - inner) // 2), m)
    return icon


# --- hand-authored SVG sources -----------------------------------------------
SVG_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{w}" viewBox="0 0 512 512" role="img" aria-label="Ionity Partition Master">
  <title>Ionity Partition Master</title>
  <desc>Ionity Global (Pty) Ltd - Partition Master (Format). Policy 986 AED. (c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2</desc>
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
  </defs>
  <rect x="8" y="8" width="496" height="496" rx="112" fill="url(#ionGrad)"/>
  <rect x="40" y="40" width="432" height="432" rx="92" fill="url(#ionField)" opacity="0.94"/>
  <circle cx="256" cy="86" r="14" fill="#00F4D6"/>
  <circle cx="256" cy="86" r="34" fill="none" stroke="#E7EBF2" stroke-opacity="0.55" stroke-width="6"/>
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

MONO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <title>Ionity Partition Master - monochrome</title>
  <g fill="#FFFFFF">
    <circle cx="256" cy="86" r="14"/><circle cx="256" cy="86" r="34" fill="none" stroke="#FFFFFF" stroke-width="6"/>
    <rect x="100" y="138" width="312" height="58" rx="29"/><rect x="100" y="226" width="312" height="58" rx="29"/>
    <rect x="100" y="314" width="312" height="58" rx="29"/><rect x="100" y="402" width="312" height="58" rx="29"/>
  </g>
</svg>
"""

WORDMARK_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="960" height="240" viewBox="0 0 960 240" role="img" aria-label="Ionity Partition Master">
  <title>Ionity Partition Master - wordmark</title>
  <defs>
    <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#5746E3"/><stop offset="50%" stop-color="#00D4B8"/><stop offset="100%" stop-color="#00D2FF"/>
    </linearGradient>
  </defs>
  <rect x="24" y="24" width="192" height="192" rx="46" fill="url(#g)"/>
  <rect x="44" y="44" width="152" height="152" rx="38" fill="#0B0D12" opacity="0.96"/>
  <circle cx="120" cy="66" r="7" fill="#00F4D6"/>
  <g fill="#0B0D12">
    <rect x="66" y="86" width="108" height="20" rx="10"/><rect x="66" y="114" width="108" height="20" rx="10"/>
    <rect x="66" y="142" width="108" height="20" rx="10"/><rect x="66" y="170" width="108" height="20" rx="10"/>
  </g>
  <g fill="#FFFFFF">
    <rect x="66" y="68" width="108" height="20" rx="10"/><rect x="66" y="96" width="108" height="20" rx="10"/>
    <rect x="66" y="124" width="108" height="20" rx="10"/><rect x="66" y="152" width="108" height="20" rx="10"/>
  </g>
  <rect x="74" y="101" width="40" height="10" rx="5" fill="#00F4D6"/>
  <text x="260" y="126" font-family="'Segoe UI', 'Inter', system-ui, sans-serif" font-size="64" font-weight="700" fill="#FFFFFF">IONITY</text>
  <text x="260" y="176" font-family="'Segoe UI', 'Inter', system-ui, sans-serif" font-size="28" font-weight="600" letter-spacing="6" fill="#8B93A4">PARTITION MASTER</text>
  <rect x="260" y="190" width="420" height="3" rx="1.5" fill="url(#g)" opacity="0.9"/>
</svg>
"""


def write_svgs():
    for name, w in (("partition-master.svg", 512), ("partition-master-1024.svg", 1024),
                    ("partition-master-256.svg", 256), ("partition-master-64.svg", 64)):
        (SVG / name).write_text(SVG_TEMPLATE.replace("{w}", str(w)), encoding="utf-8")
    (SVG / "partition-master-mono.svg").write_text(MONO_SVG, encoding="utf-8")
    (ROOT / "assets" / "partition-master-wordmark.svg").write_text(
        WORDMARK_SVG.replace("<svg xmlns", '<svg xmlns').replace('aria-label="Ionity Partition Master">\n  <title>Ionity Partition Master - wordmark',
                                                                 'aria-label="Ionity Partition Master wordmark">\n  <title>Ionity Partition Master - wordmark'),
        encoding="utf-8")


def write_pngs():
    for size in SIZES:
        render_icon(size).save(PNG / f"partition-master-{size}.png")
        if size in (16, 24, 32, 48):
            render_icon(size).save(ICO / f"partition-master-{size}.ico", format="ICO", sizes=[(size, size)])
    render_icon(256).save(ICO / "partition-master.ico", format="ICO",
                          sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    for size in (64, 128, 256, 512):
        render_icon(size).save(WEB / f"partition-master-{size}.webp", format="WEBP", quality=92)
    render_icon(64).save(WEB / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])
    render_icon(192).save(PNG / "partition-master-192.png") if False else None


def write_uniform():
    """Canonical uniform square set used everywhere (site, PWA, store, repo)."""
    for size in (16, 24, 32, 48, 64, 96, 128, 180, 192, 256, 384, 512, 1024):
        render_icon(size).save(UNIFORM / f"icon-{size}.png")


def write_ios():
    """iOS home-screen: opaque square, no alpha, canonical sizes."""
    for size in (40, 60, 76, 120, 152, 167, 180, 1024):
        render_icon(size, square=True).convert("RGB").save(IOS / f"AppIcon-{size}.png")
    # Contents.json for asset catalog
    (IOS / "Contents.json").write_text("""{
  "images" : [
    { "idiom" : "iphone", "scale" : "2x", "size" : "20x20", "filename" : "AppIcon-40.png" },
    { "idiom" : "iphone", "scale" : "3x", "size" : "20x20", "filename" : "AppIcon-60.png" },
    { "idiom" : "iphone", "scale" : "2x", "size" : "29x29", "filename" : "AppIcon-58.png" },
    { "idiom" : "iphone", "scale" : "3x", "size" : "29x29", "filename" : "AppIcon-87.png" },
    { "idiom" : "iphone", "scale" : "2x", "size" : "40x40", "filename" : "AppIcon-80.png" },
    { "idiom" : "iphone", "scale" : "3x", "size" : "40x40", "filename" : "AppIcon-120.png" },
    { "idiom" : "iphone", "scale" : "2x", "size" : "60x60", "filename" : "AppIcon-120.png" },
    { "idiom" : "iphone", "scale" : "3x", "size" : "60x60", "filename" : "AppIcon-180.png" },
    { "idiom" : "ipad", "scale" : "1x", "size" : "76x76", "filename" : "AppIcon-76.png" },
    { "idiom" : "ipad", "scale" : "2x", "size" : "76x76", "filename" : "AppIcon-152.png" },
    { "idiom" : "ios-marketing", "scale" : "1x", "size" : "1024x1024", "filename" : "AppIcon-1024.png" }
  ],
  "info" : { "author" : "ionity", "version" : 1 }
}
""", encoding="utf-8")
    for s in (58, 80, 87):
        render_icon(s, square=True).convert("RGB").save(IOS / f"AppIcon-{s}.png")


def write_android():
    """Android adaptive icon layers + mipmap set (mdpi..xxxhdpi)."""
    sizes = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
    fg = render_maskable_foreground(432)
    fg.save(ANDROID / "ic_launcher_foreground.png")
    bg = make_gradient(432).convert("RGBA")
    bg.save(ANDROID / "ic_launcher_background.png")
    (ANDROID / "ic_launcher.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
  <background android:drawable="@drawable/ic_launcher_background"/>
  <foreground android:drawable="@drawable/ic_launcher_foreground"/>
</adaptive-icon>
""", encoding="utf-8")
    for dpi, px in sizes.items():
        d = ANDROID / f"mipmap-{dpi}"
        d.mkdir(parents=True, exist_ok=True)
        render_icon(px).save(d / "ic_launcher.png")
        render_icon(px).save(d / "ic_launcher_round.png")


def write_preview():
    sheet = Image.new("RGBA", (1280, 760), (*BG, 255))
    d = ImageDraw.Draw(sheet)
    x = 44
    for size in (16, 32, 64, 128, 256):
        ic = render_icon(size)
        sheet.alpha_composite(ic, (x, 90))
        x += size + 32
    # mark on clear-space proof (0.25 height each side)
    proof = render_icon(256)
    box = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
    pd = ImageDraw.Draw(box)
    pd.rectangle([0, 0, 383, 383], outline=(0, 210, 255, 90), width=2)
    box.alpha_composite(proof, (64, 64))
    sheet.alpha_composite(box, (860, 40))
    d.text((880, 430), "clear space = 0.25 x mark height", fill=(139, 147, 164, 255), font=_font(16))
    try:
        f = _font(44)
        d.text((44, 470), "IONITY  PARTITION MASTER", font=f, fill=(255, 255, 255, 255))
        f2 = _font(20)
        d.text((44, 540), "Formula: one mark, one gradient, one clear space  |  Ionity Global (Pty) Ltd  |  Policy 986 AED  |  2018-2026 TM2",
               font=f2, fill=(139, 147, 164, 255))
        d.text((44, 580), "sizes 16 24 32 48 64 128 192 256 512 1024  |  ICO  |  WebP  |  iOS  |  Android adaptive",
               font=f2, fill=(139, 147, 164, 255))
    except Exception:
        pass
    sheet.save(ROOT / "assets" / "icon-pack-preview.png")


def write_spec():
    """Uniform mapping spec: size -> files + usage + fitment."""
    import json
    spec = {
        "brand": "Ionity Global (Pty) Ltd",
        "product": "Format - Ionity Partition Master",
        "mark": "node orb crown + four-plate partition stack + teal active slot",
        "grid": GRID,
        "clearSpace": CLEAR,
        "gradient": ["#5746E3", "#00D4B8", "#00D2FF"],
        "sizes": {
            str(s): {
                "png": f"icons/uniform/icon-{s}.png",
                "legacy": f"icons/png/partition-master-{s}.png",
                "usage": {
                    16: "tray / small list", 24: "taskbar 100%", 32: "desktop",
                    48: "explorer large", 64: "explorer xl", 128: "high-DPI tile",
                    256: "app tile / .ico master", 512: "store / hero", 1024: "print / store master",
                }.get(s, "canonical"),
            } for s in (16, 24, 32, 48, 64, 96, 128, 180, 192, 256, 512, 1024)
        },
        "ios": {"files": "icons/ios/AppIcon-*.png + Contents.json", "alpha": False, "square": True},
        "android": {"adaptive": "ic_launcher.xml", "foreground": "ic_launcher_foreground.png",
                    "background": "ic_launcher_background.png", "mipmaps": ["mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"]},
        "web": {
            "favicon": "icons/web/favicon.ico",
            "manifest": "/manifest.webmanifest",
            "themeColor": "#00C6FF",
            "background": "#0B0D12",
        },
    }
    (ROOT / "icons" / "spec.json").write_text(json.dumps(spec, indent=2), encoding="utf-8")


if __name__ == "__main__":
    write_svgs()
    write_pngs()
    write_uniform()
    write_ios()
    write_android()
    write_preview()
    write_spec()
    print("Icon pack generated ->", ICONS)
