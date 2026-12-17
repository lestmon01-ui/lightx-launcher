#!/usr/bin/env python3
"""Generates the LightX brand marks and app icons (original "prism beam X" on obsidian).

Pure standard library (no Pillow/numpy) so it can run anywhere in this repo's CI or on-device.
Usage: python3 scripts/lightx-brand-assets.py
"""
import math
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CYAN = (0x2E, 0xE6, 0xFF)
CYAN_DEEP = (0x06, 0xB6, 0xE0)
VIOLET = (0x9B, 0x6B, 0xFF)
VIOLET_DEEP = (0x7C, 0x3A, 0xED)
WHITE = (0xFF, 0xFF, 0xFF)


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def mix(a, b, t):
    t = clamp(t)
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def smoothstep(e0, e1, v):
    if e0 == e1:
        return 0.0 if v < e0 else 1.0
    t = clamp((v - e0) / (e1 - e0))
    return t * t * (3 - 2 * t)


def sd_round_box(x, y, hx, hy, r):
    qx = abs(x) - hx + r
    qy = abs(y) - hy + r
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


def sd_segment(x, y, ax, ay, bx, by, r):
    pax, pay = x - ax, y - ay
    bax, bay = bx - ax, by - ay
    h = clamp((pax * bax + pay * bay) / (bax * bax + bay * bay))
    return math.hypot(pax - bax * h, pay - bay * h) - r


def over(dst, color, a):
    if a <= 0:
        return dst
    da = dst[3]
    oa = a + da * (1 - a)
    if oa <= 0:
        return (0.0, 0.0, 0.0, 0.0)
    r = (color[0] * a + dst[0] * da * (1 - a)) / oa
    g = (color[1] * a + dst[1] * da * (1 - a)) / oa
    b = (color[2] * a + dst[2] * da * (1 - a)) / oa
    return (r, g, b, oa)


def add_glow(dst, color, a):
    """Additive screen-ish glow on rgb, keeping alpha."""
    if a <= 0:
        return dst
    r, g, b, al = dst
    r = 1 - (1 - r / 255.0) * (1 - color[0] / 255.0 * a)
    g = 1 - (1 - g / 255.0) * (1 - color[1] / 255.0 * a)
    b = 1 - (1 - b / 255.0) * (1 - color[2] / 255.0 * a)
    return (clamp(r) * 255, clamp(g) * 255, clamp(b) * 255, al)


def gradient_at(x):
    """Global light gradient across the mark: cyan (left) to violet (right)."""
    t = smoothstep(-0.56, 0.56, x)
    return mix(CYAN, VIOLET, t)


def render_pixel(x, y, px, tile, shape, scale, event=None):
    """Returns (r,g,b,a) floats 0..255 / 0..1 for one pixel. y is down."""
    aa = px * 1.25
    col = (0.0, 0.0, 0.0, 0.0)

    # ---------- Obsidian tile background ----------
    if tile:
        if shape == "circle":
            sdf = math.hypot(x, y) - 0.955
        else:
            sdf = sd_round_box(x, y, 0.955, 0.955, 0.245)
        a_tile = clamp(0.5 - sdf / aa)
        if a_tile > 0:
            # Deep obsidian gradient, slightly lifted near the top-left.
            g = smoothstep(-0.95, 0.95, x * 0.35 + y * 0.65)
            base = mix((0x07, 0x08, 0x0F), (0x0E, 0x10, 0x1F), g)
            if event == "eclipse":
                base = mix((0x0A, 0x05, 0x16), (0x16, 0x0B, 0x2C), g)
            # Ambient cyan / violet glows behind the prism.
            if event == "eclipse":
                gc, gv = (0xE8, 0x4D, 0xD8), (0x7A, 0x3A, 0xF0)
            else:
                gc, gv = (0x1F, 0xD8, 0xF5), (0x7B, 0x4D, 0xF0)
            dc = math.hypot(x + 0.55, y + 0.48)
            dv = math.hypot(x - 0.58, y - 0.55)
            base = (base[0] + gc[0] * 0.20 * math.exp(-(dc / 0.72) ** 2),
                    base[1] + gc[1] * 0.20 * math.exp(-(dc / 0.72) ** 2),
                    base[2] + gc[2] * 0.20 * math.exp(-(dc / 0.72) ** 2))
            base = (base[0] + gv[0] * 0.24 * math.exp(-(dv / 0.78) ** 2),
                    base[1] + gv[1] * 0.24 * math.exp(-(dv / 0.78) ** 2),
                    base[2] + gv[2] * 0.24 * math.exp(-(dv / 0.78) ** 2))
            # Glass sheen: soft diagonal band across the upper-left third.
            band = (x * 0.62 + y * 0.78) + 0.58
            sheen = math.exp(-(band / 0.15) ** 2) * 0.075
            base = (base[0] + 255 * sheen, base[1] + 255 * sheen, base[2] + 255 * sheen)
            # Fine inner rim light (glass edge): brighter top-left, tinted bottom-right.
            rim_w = 0.020
            rim = clamp(1 - abs(sdf + 0.045) / rim_w) * 0.55
            if rim > 0:
                top = smoothstep(0.6, -0.6, x + y)
                rc = mix(mix(gv, WHITE, 0.35), mix(gc, WHITE, 0.45), top)
                base = (base[0] + rc[0] * rim, base[1] + rc[1] * rim, base[2] + rc[2] * rim)
            # Subtle outer edge definition.
            outer = clamp(1 - abs(sdf + 0.008) / aa) * 0.22
            base = (base[0] + 190 * outer, base[1] + 200 * outer, base[2] + 255 * outer)
            col = (base[0], base[1], base[2], a_tile)

    # ---------- Prism beam X ----------
    mx, my = x / scale, y / scale
    # Slight 45deg cross: two crossing beams with rounded ends.
    e = 0.42
    r = 0.108
    d1 = sd_segment(mx, my, -e, -e - 0.02, e, e + 0.02, r)
    d2 = sd_segment(mx, my, -e, e + 0.02, e, -e - 0.02, r)
    d = min(d1, d2)

    # Coloured halo around the beams (visible on transparent foreground too).
    hd = max(d, 0.0)
    if hd < 0.6:
        gc = gradient_at(mx)
        halo_c = (CYAN_DEEP, VIOLET_DEEP) if event != "eclipse" else ((0xF0, 0x5A, 0xE0), (0x8A, 0x3C, 0xF5))
        hc = mix(halo_c[0], halo_c[1], smoothstep(-0.56, 0.56, mx))
        halo_a = math.exp(-(hd / 0.17) ** 2) * 0.30
        col = add_glow(col, hc, halo_a)

    a_beam = clamp(0.5 - d / aa)
    if a_beam > 0:
        base_c = gradient_at(mx)
        if event == "eclipse":
            base_c = mix((0xF4, 0x5A, 0xE8), (0x8E, 0x55, 0xFF), smoothstep(-0.56, 0.56, mx))
        # Faceted light-beam shading: lighter upper edge, deeper lower edge.
        shade = clamp(0.5 - (mx * 0.10 + my * 0.14) * 1.1)
        beam_c = mix((base_c[0] * 0.82, base_c[1] * 0.82, base_c[2] * 0.86),
                     mix(base_c, WHITE, 0.30), shade)
        # Bright core near the crossing.
        core = math.exp(-(math.hypot(mx, my) / 0.24) ** 2) * 0.55
        beam_c = mix(beam_c, WHITE, core)
        # Thin specular edge along the beam (upper-left side) for a glass/light feel.
        spec = clamp(1 - abs(d + 0.062) / 0.018) * 0.42
        # Only where the beam interior exists and towards upper-left edge.
        if spec > 0 and d < 0:
            beam_c = mix(beam_c, WHITE, spec)
        if tile:
            col = over(col, beam_c, a_beam)
        else:
            col = over(col, beam_c, a_beam * 0.98)

    # ---------- Prism crystal at the crossing ----------
    cx, cy = mx, my
    # Vertical faceted crystal (elongated rhombus).
    dw = 0.105
    dh = 0.30
    dia = abs(cx) / dw + abs(cy) / dh - 1.0
    dia_sdf = dia * min(dw, dh)  # approximate distance
    if dia_sdf < 0.35:
        # soft bloom behind the crystal
        bloom = math.exp(-(max(dia_sdf, 0.0) / 0.16) ** 2) * 0.32
        bloom_c = mix(CYAN, (0xC9, 0xB8, 0xFF), 0.5)
        if event == "eclipse":
            bloom_c = (0xFF, 0x7A, 0xF0)
        col = add_glow(col, bloom_c, bloom)
    a_cry = clamp(0.5 - dia_sdf / aa)
    if a_cry > 0:
        # Two facets split down the vertical axis: left cool, right warm-violet.
        left = cx < 0
        if event == "eclipse":
            c_left = mix((0xFF, 0xFF, 0xFF), (0xFF, 0xB8, 0xF4), clamp((cy + dh) / (2 * dh)))
            c_right = mix((0xF4, 0xC8, 0xFF), (0xA9, 0x7C, 0xFF), clamp((cy + dh) / (2 * dh)))
        else:
            c_left = mix((0xE9, 0xFC, 0xFF), (0xA8, 0xE9, 0xFF), clamp((cy + dh) / (2 * dh)))
            c_right = mix((0xF1, 0xE9, 0xFF), (0xB9, 0x9C, 0xFF), clamp((cy + dh) / (2 * dh)))
        facet = c_left if left else c_right
        # Fine bright rim.
        if dia_sdf > -0.022:
            facet = mix(facet, WHITE, 0.7)
        # Specular glint top-left facet.
        glint = math.exp(-(((cx + 0.035) / 0.035) ** 2 + ((cy + 0.13) / 0.085) ** 2))
        facet = mix(facet, WHITE, clamp(glint * 0.9))
        col = over(col, facet, a_cry * 0.94)
        # Crisp vertical facet ridge.
        ridge = clamp(1 - abs(cx) / aa) * a_cry * 0.55
        col = over(col, WHITE, ridge)

    return col


def render(size, tile=True, shape="squircle", scale=1.0, event=None):
    px = 2.0 / size
    buf = []
    for j in range(size):
        y = (j + 0.5) * px - 1.0
        row = []
        for i in range(size):
            x = (i + 0.5) * px - 1.0
            r, g, b, a = render_pixel(x, y, px, tile, shape, scale, event)
            # Tiny deterministic dither to avoid banding in dark gradients.
            n = ((i * 7919 + j * 104729) % 17) / 17.0 - 0.5
            if a > 0:
                r = clamp(r + n * 0.9, 0, 255)
                g = clamp(g + n * 0.9, 0, 255)
                b = clamp(b + n * 1.1, 0, 255)
            row.append((int(round(r)), int(round(g)), int(round(b)), int(round(clamp(a) * 255))))
        buf.append(row)
    return buf


def write_png(path, pixels):
    h = len(pixels)
    w = len(pixels[0])
    raw = bytearray()
    for row in pixels:
        raw.append(0)
        for r, g, b, a in row:
            raw.extend((r, g, b, a))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def write_ico(path, png_paths_by_size, png_bytes_by_size):
    sizes = sorted(png_bytes_by_size)
    header = struct.pack("<HHH", 0, 1, len(sizes))
    entries = b""
    offset = 6 + 16 * len(sizes)
    data = b""
    for s in sizes:
        b = png_bytes_by_size[s]
        entries += struct.pack("<BBBBHHII", s if s < 256 else 0, s if s < 256 else 0, 0, 0, 1, 32, len(b), offset)
        offset += len(b)
        data += b
    with open(path, "wb") as f:
        f.write(header + entries + data)


def png_bytes(pixels):
    import io
    h = len(pixels)
    w = len(pixels[0])
    raw = bytearray()
    for row in pixels:
        raw.append(0)
        for r, g, b, a in row:
            raw.extend((r, g, b, a))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <defs>
    <linearGradient id="tile" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#07080f"/>
      <stop offset="1" stop-color="#0e101f"/>
    </linearGradient>
    <radialGradient id="glowC" cx="0.22" cy="0.24" r="0.7">
      <stop offset="0" stop-color="#1fd8f5" stop-opacity=".5"/>
      <stop offset="1" stop-color="#1fd8f5" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowV" cx="0.80" cy="0.80" r="0.7">
      <stop offset="0" stop-color="#7b4df0" stop-opacity=".6"/>
      <stop offset="1" stop-color="#7b4df0" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="beam" x1="0.08" y1="0" x2="0.92" y2="0">
      <stop offset="0" stop-color="#2ee6ff"/>
      <stop offset="0.5" stop-color="#7cc8ff"/>
      <stop offset="1" stop-color="#9b6bff"/>
    </linearGradient>
    <linearGradient id="cryL" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#e9fcff"/>
      <stop offset="1" stop-color="#a8e9ff"/>
    </linearGradient>
    <linearGradient id="cryR" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#f1e9ff"/>
      <stop offset="1" stop-color="#b99cff"/>
    </linearGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
    <clipPath id="tileClip"><rect x="12" y="12" width="488" height="488" rx="64"/></clipPath>
  </defs>
  <g clip-path="url(#tileClip)">
    <rect width="512" height="512" fill="url(#tile)"/>
    <rect width="512" height="512" fill="url(#glowC)"/>
    <rect width="512" height="512" fill="url(#glowV)"/>
    <g filter="url(#blur)" opacity=".55">
      <path d="M148 140 364 372 M364 140 148 372" stroke="url(#beam)" stroke-width="70" stroke-linecap="round" fill="none"/>
    </g>
    <path d="M148 140 364 372 M364 140 148 372" stroke="url(#beam)" stroke-width="58" stroke-linecap="round" fill="none"/>
    <path d="M164 116 332 292" stroke="#fff" stroke-opacity=".38" stroke-width="8" stroke-linecap="round" fill="none"/>
    <path d="M348 116 180 292" stroke="#fff" stroke-opacity=".28" stroke-width="8" stroke-linecap="round" fill="none"/>
    <path d="M256 176 279 256 256 336 233 256Z" fill="url(#cryL)"/>
    <path d="M256 176 279 256 256 336 256 176Z" fill="url(#cryR)"/>
    <path d="M256 176 279 256 256 336 233 256Z" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="3"/>
    <ellipse cx="245" cy="226" rx="6" ry="16" fill="#fff" opacity=".85" transform="rotate(-12 245 226)"/>
  </g>
  <rect x="13.5" y="13.5" width="485" height="485" rx="63" fill="none" stroke="#fff" stroke-opacity=".16" stroke-width="3"/>
</svg>
"""


def main():
    # UI logo + docs/favicon.
    logo = render(512, tile=True, scale=1.0)
    write_png(os.path.join(ROOT, "public/logo.png"), logo)
    write_png(os.path.join(ROOT, "public/icon.png"), render(256, tile=True, scale=1.0))
    write_png(os.path.join(ROOT, "docs/logo.png"), render(256, tile=True, scale=1.0))
    for rel in ("public/logo.svg", "docs/logo.svg"):
        with open(os.path.join(ROOT, rel), "w") as f:
            f.write(LOGO_SVG)

    # Tauri desktop bundle icons.
    icons = {
        "32x32.png": 32, "64x64.png": 64, "128x128.png": 128,
        "128x128@2x.png": 256, "icon.png": 512,
    }
    for name, size in icons.items():
        write_png(os.path.join(ROOT, "src-tauri/icons", name), render(size, tile=True, scale=1.0))
    ico_sizes = (16, 24, 32, 48, 64, 128, 256)
    ico_blobs = {s: png_bytes(render(s, tile=True, scale=1.0)) for s in ico_sizes}
    write_ico(os.path.join(ROOT, "src-tauri/icons/icon.ico"), None, ico_blobs)

    # Android launcher icons (both the bundle template set and the generated Gradle project).
    densities = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}
    for base in ("src-tauri/icons/android", "src-tauri/gen/android/app/src/main/res"):
        for d, k in densities.items():
            legacy = round(48 * k)
            fg = round(108 * k)
            sq = render(legacy, tile=True, shape="squircle", scale=1.0)
            rnd = render(legacy, tile=True, shape="circle", scale=1.0)
            fore = render(fg, tile=False, scale=0.80)
            hsq = render(legacy, tile=True, shape="squircle", scale=1.0, event="eclipse")
            hfore = render(fg, tile=False, scale=0.80, event="eclipse")
            dpath = os.path.join(ROOT, base, f"mipmap-{d}")
            write_png(os.path.join(dpath, "ic_launcher.png"), sq)
            write_png(os.path.join(dpath, "ic_launcher_round.png"), rnd)
            write_png(os.path.join(dpath, "ic_launcher_foreground.png"), fore)
            write_png(os.path.join(dpath, "ic_launcher_halloween.png"), hsq)
            write_png(os.path.join(dpath, "ic_launcher_halloween_foreground.png"), hfore)
        vdir = os.path.join(ROOT, base, "values")
        os.makedirs(vdir, exist_ok=True)
        with open(os.path.join(vdir, "ic_launcher_background.xml"), "w") as f:
            f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n  <color name="ic_launcher_background">#07080F</color>\n</resources>\n')

    # Android 12+ splash icon uses the launcher foreground in some setups; keep a vector-free PNG default.
    print("LightX brand assets written.")


if __name__ == "__main__":
    main()
