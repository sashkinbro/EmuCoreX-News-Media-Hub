#!/usr/bin/env python3
"""Kits wave 4: ten console-UI and game-menu homage kits (themes, wallpapers, controller skins).

Each kit is a concrete homage to the system UI of a device or the menu/HUD look of a well-known game series, drawn
from scratch: no names, logos, trademarked fonts, characters or game art. Everything is procedural and CC0.

This script only ADDS items. It loads the existing wallpaper and controls builders as libraries (their own files and
outputs stay untouched) and writes:
  themes/src/<id>/{theme.json, listing.json, background.webp}     then run  python scripts/build-themes.py <ids>
  store/wallpaper/src/<id>/listing.json + dist/<id>/{item.ecxwall, cover.webp, phone.webp, build.json}
  store/controls/src/<id>/listing.json  + dist/<id>/{item.ecxcontrols, neutral.ecxcontrols, cover.webp, ingame.webp, build.json}

Usage:
  python scripts/build-kits-wave4.py themes|walls|controls|all [--force] [--only id,id] [--preview DIR]
  python scripts/build-kits-wave4.py contrast
Deterministic and idempotent: unchanged items are skipped (stamps hash the listing + this script + the library).
"""
import hashlib
import importlib.util
import io
import json
import math
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
HUB = HERE.parent
sys.path.insert(0, str(HERE))
from kits_wave4_text import TEXT  # noqa: E402  (18-locale names and descriptions)

LOCALES = ["en", "ar", "cs", "de", "es", "fa", "fr", "hi", "id", "it", "ja", "ko", "pl", "pt", "ru", "tr", "uk", "zh"]
PUBLISHED = "2026-12-17T12:00:00Z"
FONTS = HUB / "themes" / "fonts"


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


WL = _load("ecx_walls_lib", "build-store-wallpapers.py")
W, H = WL.W, WL.H
XX, YY = WL.XX, WL.YY
C, col, over, glow, blur, circ, ring = WL.C, WL.col, WL.over, WL.glow, WL.blur, WL.circ, WL.ring
poly_mask, line_mask, draw_mask, vgrad, fbm, noise, neon = WL.poly_mask, WL.line_mask, WL.draw_mask, WL.vgrad, WL.fbm, WL.noise, WL.neon
smooth, ramp, stars, bokeh = WL.smooth, WL.ramp, WL.stars, WL.bokeh


def _self_bytes():
    return (Path(__file__).read_bytes() + (HERE / "kits_wave4_text.py").read_bytes()).replace(b"\r\n", b"\n")


def font(name, size, var=None):
    f = ImageFont.truetype(str(FONTS / name), int(size))
    if var:
        try:
            f.set_variation_by_name(var)
        except Exception:
            pass
    return f


# ====================================================================================================== drawing kit
def rgba_layer(fn, ss=2):
    """Draw with PIL on a supersampled RGBA canvas; returns float RGBA (H, W, 4) in 0..1."""
    im = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im), ss)
    if ss != 1:
        im = im.resize((W, H), Image.BOX)
    return np.asarray(im, np.float32) / 255.0


def put(img, layer, k=1.0):
    a = layer[..., 3:4] * k
    img *= 1 - a
    img += layer[..., :3] * a


def add(img, layer, k=1.0):
    img += layer[..., :3] * layer[..., 3:4] * k


def rgb(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def S(ss, pts):
    return [(x * ss, y * ss) for x, y in pts]


def rr(d, ss, box, r, fill=None, outline=None, width=1):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 * ss, y0 * ss, x1 * ss, y1 * ss], radius=r * ss, fill=fill, outline=outline, width=max(1, int(width * ss)) if outline else 0)


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", " ": ""}


def seg_digit(d, ss, x, y, w, h, t, ch, fill, ghost=None, slant=0.12):
    """Seven-segment digit with bevelled segments; ghost = colour for unlit segments (LCD/VFD look)."""
    hh = h / 2.0

    def P(px, py):
        return ((x + px + (h - py) * slant) * ss, (y + py) * ss)

    segs = {
        "a": [(t * 0.6, 0), (w - t * 0.6, 0), (w - t * 1.4, t), (t * 1.4, t)],
        "d": [(t * 1.4, h - t), (w - t * 1.4, h - t), (w - t * 0.6, h), (t * 0.6, h)],
        "g": [(t * 0.9, hh), (t * 1.5, hh - t / 2), (w - t * 1.5, hh - t / 2), (w - t * 0.9, hh), (w - t * 1.5, hh + t / 2), (t * 1.5, hh + t / 2)],
        "f": [(0, t * 0.6), (t, t * 1.4), (t, hh - t * 0.7), (t / 2, hh - t * 0.2), (0, hh - t * 0.7)],
        "e": [(0, hh + t * 0.7), (t / 2, hh + t * 0.2), (t, hh + t * 0.7), (t, h - t * 1.4), (0, h - t * 0.6)],
        "b": [(w - t, t * 1.4), (w, t * 0.6), (w, hh - t * 0.7), (w - t / 2, hh - t * 0.2), (w - t, hh - t * 0.7)],
        "c": [(w - t, hh + t * 0.7), (w - t / 2, hh + t * 0.2), (w, hh + t * 0.7), (w, h - t * 0.6), (w - t, h - t * 1.4)],
    }
    on = SEG.get(ch, "")
    for k, pts in segs.items():
        if k in on:
            d.polygon([P(px, py) for px, py in pts], fill=fill)
        elif ghost is not None:
            d.polygon([P(px, py) for px, py in pts], fill=ghost)


def seg_text(d, ss, x, y, w, h, t, text, fill, ghost=None, gap=None, slant=0.12):
    gap = gap if gap is not None else w * 0.32
    cx = x
    for ch in text:
        if ch in ".:":
            r = t * 0.6
            if ch == ".":
                d.ellipse([(cx - gap * 0.2) * ss, (y + h - r * 2) * ss, (cx - gap * 0.2 + r * 2) * ss, (y + h) * ss], fill=fill)
            else:
                for yy in (h * 0.3, h * 0.7):
                    d.ellipse([(cx + (h - yy) * slant) * ss, (y + yy - r) * ss, (cx + (h - yy) * slant + r * 2) * ss, (y + yy + r) * ss], fill=fill)
            cx += t * 1.6
            continue
        seg_digit(d, ss, cx, y, w, h, t, ch, fill, ghost, slant)
        cx += w + gap


def scanlines(img, period=6, k=0.22, y0=0):
    m = (((YY - y0) % period) < period * 0.45).astype(np.float32)
    img *= (1 - k * m)[..., None]


def pixelate(arr, f):
    """Nearest-neighbour upscale of a low-res float RGB array (h, w, 3) by f to (H, W, 3)."""
    up = np.repeat(np.repeat(arr, f, 0), f, 1)
    return np.ascontiguousarray(up[:H, :W])


def lowres_canvas(f, bg=(0, 0, 0)):
    return Image.new("RGB", (W // f, H // f + 1), bg)


# ---- simple vehicles ------------------------------------------------------------------------------------------------
COUPE = [(0, 70), (6, 112), (40, 132), (210, 150), (330, 160), (420, 232), (470, 252), (610, 256), (700, 236), (790, 186),
         (900, 176), (972, 160), (1000, 128), (996, 82), (980, 62), (900, 56), (100, 56), (20, 60)]
COUPE_GLASS = [(408, 224), (460, 244), (600, 247), (688, 230), (760, 186), (440, 180)]


def coupe(d, ss, x, y, L, body, glass=None, wheel=(18, 18, 22, 255), rim=(150, 152, 160, 255), flip=False, line=None):
    """Side view of a low sports coupe; (x, y) = front-bottom of the body box, y grows downwards."""
    k = L / 1000.0

    def tp(pts):
        return [((x + (1000 - px if flip else px) * k) * ss, (y - py * k) * ss) for px, py in pts]

    d.polygon(tp(COUPE), fill=body)
    if glass:
        d.polygon(tp(COUPE_GLASS), fill=glass)
    if line:
        d.line(tp([(30, 118), (330, 140), (760, 158), (985, 120)]), fill=line, width=max(1, int(3 * k * ss)))
    for wx in (190, 800):
        cx = (x + (1000 - wx if flip else wx) * k) * ss
        cy = (y - 50 * k) * ss
        r = 84 * k * ss
        d.ellipse([cx - r * 1.08, cy - r * 1.08, cx + r * 1.08, cy + r * 1.08], fill=(8, 8, 10, 255))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=wheel)
        r2 = r * 0.62
        d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=rim)
        for a in range(5):
            ang = a * 2 * math.pi / 5
            d.line([(cx, cy), (cx + math.cos(ang) * r2 * 0.95, cy + math.sin(ang) * r2 * 0.95)], fill=(40, 42, 48, 255), width=max(1, int(9 * k * ss)))
        r3 = r * 0.16
        d.ellipse([cx - r3, cy - r3, cx + r3, cy + r3], fill=(60, 62, 70, 255))


# ====================================================================================================== wallpapers
GENS = {}


def gen(name):
    def deco(f):
        GENS[name] = f
        return f
    return deco


# ---- red-visor: a red-LED stereoscopic headset ---------------------------------------------------------------------
def _stereo(img, m, color, ghost=0.32, dx=16, glows=((2.0, 0.9), (9.0, 0.6), (30.0, 0.35))):
    neon(img, np.roll(m, dx, 1) * ghost, color, core=0.1, glows=((6.0, 0.4),), k=0.7)
    neon(img, m, color, core=0.25, glows=glows)


@gen("redvisor")
def g_redvisor(seed, mode):
    r = np.random.default_rng(seed)
    img = np.zeros((H, W, 3), np.float32)
    red = "#FF2418"
    if mode == "horizon":
        hy = 1180

        def height(xn, z):
            return (np.sin(xn * 3.1 + 1.3) * 0.5 + np.sin(xn * 7.3 + z * 0.9) * 0.22 + 0.55) * np.clip(np.abs(xn) * 1.4 - 0.12, 0, 1.4)

        def f(d, ss):
            rows = []
            for i in range(26):
                z = 1.0 + i ** 1.55 * 0.32
                pts = []
                for j in range(-40, 41):
                    xn = j / 20.0
                    sx = 720 + xn * 1500 / z
                    sy = hy + 1500 / z - height(xn, z) * 900 / z
                    pts.append((sx, sy))
                rows.append(pts)
                d.line(S(ss, pts), fill=255, width=max(1, int(ss * max(1.0, 4.2 / z ** 0.6))))
            for j in range(0, 81, 2):
                d.line(S(ss, [rows[i][j] for i in range(len(rows))]), fill=200, width=max(1, int(ss * 1.6)))
            # wireframe planet
            cx, cy, R = 1010, 520, 270
            for k in range(-5, 6):
                yy = cy + R * k / 6.0
                rx = R * math.sqrt(max(0, 1 - (k / 6.0) ** 2))
                d.ellipse([(cx - rx) * ss, (yy - rx * 0.16) * ss, (cx + rx) * ss, (yy + rx * 0.16) * ss], outline=230, width=max(1, int(ss * 2)))
            for k in range(6):
                rx = R * math.cos(k * math.pi / 6)
                d.ellipse([(cx - abs(rx)) * ss, (cy - R) * ss, (cx + abs(rx)) * ss, (cy + R) * ss], outline=230, width=max(1, int(ss * 2)))
            d.ellipse([(cx - R) * ss, (cy - R) * ss, (cx + R) * ss, (cy + R) * ss], outline=255, width=int(ss * 4))
            d.arc([(cx - R * 1.7) * ss, (cy - R * 0.38) * ss, (cx + R * 1.7) * ss, (cy + R * 0.38) * ss], 160, 380, fill=255, width=int(ss * 3))
        m = draw_mask(f, 2)
        _stereo(img, m, red)
        img += vgrad([(0, "#000000"), (0.44, "#140000"), (0.47, "#300402"), (0.5, "#0A0000"), (1, "#000000")]) * 0.9
        dots = np.zeros((H, W), np.float32)
        for _ in range(140):
            x, y = int(r.uniform(0, W)), int(r.uniform(40, hy - 60))
            dots[y:y + 3, x:x + 3] = r.uniform(0.3, 1.0)
        neon(img, dots, red, core=0.2, glows=((3.0, 0.5),), k=0.8)
        return img, 1.2, 0.45
    # depth test: receding calibration frames and a focus target
    def f(d, ss):
        for i in range(14):
            k = 0.86 ** i
            w2, h2 = 660 * k, 1180 * k
            cy = 1280 - 60 * (1 - k)
            d.rectangle([(720 - w2) * ss, (cy - h2) * ss, (720 + w2) * ss, (cy + h2) * ss], outline=255 if i % 3 == 0 else 150, width=max(1, int(ss * (5 * k + 1))))
        for i, (rx, dash) in enumerate(((230, 10), (170, 14), (110, 18), (52, 0))):
            if dash:
                for a in range(0, 360, dash * 2):
                    d.arc([(720 - rx) * ss, (1220 - rx) * ss, (720 + rx) * ss, (1220 + rx) * ss], a, a + dash, fill=255, width=int(ss * 4))
            else:
                d.ellipse([(720 - rx) * ss, (1220 - rx) * ss, (720 + rx) * ss, (1220 + rx) * ss], outline=255, width=int(ss * 5))
        d.line(S(ss, [(720, 930), (720, 1510)]), fill=255, width=int(ss * 3))
        d.line(S(ss, [(430, 1220), (1010, 1220)]), fill=255, width=int(ss * 3))
        for side in (-1, 1):
            x = 720 + side * 560
            for k in range(21):
                y = 700 + k * 52
                L = 46 if k % 5 == 0 else 22
                d.line(S(ss, [(x - side * L / 2, y), (x + side * L / 2, y)]), fill=230, width=int(ss * 3))
            d.polygon(S(ss, [(x - side * 40, 1220), (x - side * 4, 1196), (x - side * 4, 1244)]), fill=255)
        for k in range(9):
            x0 = 300 + k * 96
            d.rectangle([x0 * ss, 2150 * ss, (x0 + 60) * ss, (2150 + 24 + (k % 3) * 16) * ss], fill=255 if k == 4 else 0, outline=255, width=int(ss * 3))
    m = draw_mask(f, 2)
    img += vgrad([(0, "#080000"), (0.5, "#1A0200"), (1, "#050000")])
    _stereo(img, m, red, ghost=0.4, dx=22)
    return img, 1.2, 0.5


# ---- lcd-pocket: a gold-faced LCD pocket game from the early 80s ----------------------------------------------------
def _brushed(seed, top, bot, streak=0.07):
    base = vgrad([(0, top), (1, bot)])
    rng = np.random.default_rng(seed)
    streaks = np.asarray(Image.fromarray((rng.random((H, 8)) * 255).astype(np.uint8), "L").resize((W, H), Image.BICUBIC), np.float32) / 255.0
    fine = np.asarray(Image.fromarray((rng.random((H, 90)) * 255).astype(np.uint8), "L").resize((W, H), Image.BILINEAR), np.float32) / 255.0
    return base * (1 + (streaks[..., None] - 0.5) * streak * 2 + (fine[..., None] - 0.5) * streak)


def _lcd_scene(img, box, seed, juggle=True):
    """An LCD panel with printed colour backdrop, ghost segments and a few dark active segments."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    lcd = vgrad([(0, "#C4CBB0"), (1, "#AEB79A")])
    m = poly_mask([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])
    WL.comp(img, m, lcd)

    def printed(d, ss):
        # printed colour areas behind the liquid crystal: a sky band, a floor and two side buildings
        d.rectangle([x0 * ss, y0 * ss, x1 * ss, (y0 + h * 0.17) * ss], fill=rgb("#E9A13B", 120))
        d.rectangle([x0 * ss, (y1 - h * 0.13) * ss, x1 * ss, y1 * ss], fill=rgb("#3D8C7A", 135))
        for bx, bw, bh in ((x0, w * 0.17, h * 0.55), (x1 - w * 0.15, w * 0.15, h * 0.42)):
            d.rectangle([bx * ss, (y1 - h * 0.13 - bh) * ss, (bx + bw) * ss, (y1 - h * 0.13) * ss], fill=rgb("#C2503A", 95))
            for k in range(5):
                wy = y1 - h * 0.13 - bh + 30 + k * bh / 5.5
                d.rectangle([(bx + bw * 0.25) * ss, wy * ss, (bx + bw * 0.62) * ss, (wy + bh / 12) * ss], fill=rgb("#F2D27A", 110))
    put(img, rgba_layer(printed))
    ink_ghost, ink = rgb("#1C2416", 10), rgb("#1A2014", 238)
    ox = x0 + w * 0.5

    def segs(d, ss, active):
        def figure(cx, cy, s, a):
            fill = ink if a else ink_ghost
            d.ellipse([(cx - 22 * s) * ss, (cy - 120 * s) * ss, (cx + 22 * s) * ss, (cy - 76 * s) * ss], fill=fill)
            d.polygon(S(ss, [(cx - 30 * s, cy - 70 * s), (cx + 30 * s, cy - 70 * s), (cx + 22 * s, cy + 10 * s), (cx - 22 * s, cy + 10 * s)]), fill=fill)
            d.polygon(S(ss, [(cx - 22 * s, cy + 10 * s), (cx - 6 * s, cy + 10 * s), (cx - 14 * s, cy + 80 * s), (cx - 34 * s, cy + 80 * s)]), fill=fill)
            d.polygon(S(ss, [(cx + 6 * s, cy + 10 * s), (cx + 22 * s, cy + 10 * s), (cx + 34 * s, cy + 80 * s), (cx + 14 * s, cy + 80 * s)]), fill=fill)
            d.polygon(S(ss, [(cx - 30 * s, cy - 66 * s), (cx - 86 * s, cy - 110 * s), (cx - 92 * s, cy - 96 * s), (cx - 34 * s, cy - 46 * s)]), fill=fill)
            d.polygon(S(ss, [(cx + 30 * s, cy - 66 * s), (cx + 86 * s, cy - 110 * s), (cx + 92 * s, cy - 96 * s), (cx + 34 * s, cy - 46 * s)]), fill=fill)
        u = w / 1180.0  # fixed-size parts scale with the panel width (the clamshell's lower screen is smaller)
        base_y = y1 - h * 0.2
        for i, fx in enumerate((-0.27, 0.0, 0.27)):
            figure(ox + fx * w, base_y, 1.35 * u, active and i == 1)
        # three arcs of ball positions
        for arc, (rx, ry) in enumerate(((0.16, 0.26), (0.27, 0.42), (0.38, 0.56))):
            for k in range(7):
                t = math.pi * (0.1 + 0.8 * k / 6)
                bx = ox - math.cos(t) * rx * w
                by = base_y - h * 0.1 - math.sin(t) * ry * h * 0.92
                lit = active and ((arc, k) in ((0, 2), (1, 5), (2, 3)))
                rad = 26 * u
                d.ellipse([(bx - rad) * ss, (by - rad) * ss, (bx + rad) * ss, (by + rad) * ss], fill=ink if lit else ink_ghost)
        # score digits and mode marks
        seg_text(d, ss, x1 - w * 0.36, y0 + h * 0.035, 62 * u, 110 * u, 13 * u, "0128", ink if active else ink_ghost, ghost=None if active else None)
        for k, wy in enumerate((0.05, 0.09)):
            d.rectangle([(x0 + w * 0.05) * ss, (y0 + h * wy) * ss, (x0 + w * 0.05 + 64 * u) * ss, (y0 + h * wy + 14 * u) * ss], fill=ink if (active and k == 0) else ink_ghost)
        if active:
            for k in range(3):
                d.polygon(S(ss, [(x0 + w * 0.06 + k * 70 * u, y0 + h * 0.14), (x0 + w * 0.06 + (k * 70 + 50) * u, y0 + h * 0.14), (x0 + w * 0.06 + (k * 70 + 25) * u, y0 + h * 0.14 + 40 * u)]), fill=ink if k < 1 else ink_ghost)

    shadow = rgba_layer(lambda d, ss: segs(d, ss, True))
    sh = np.roll(np.roll(shadow, 9, 0), 7, 1)
    sh[..., :3] = 0
    put(img, sh, 0.16)
    put(img, rgba_layer(lambda d, ss: segs(d, ss, False)))
    put(img, shadow)
    # glass reflection
    gm = poly_mask([[(x0, y0), (x0 + w * 0.55, y0), (x0, y0 + h * 0.4)]])
    img += gm[..., None] * 0.05


@gen("lcdpocket")
def g_lcdpocket(seed, mode):
    if mode == "juggle":
        img = _brushed(seed, "#E3CB86", "#B48E45", 0.05)
        bz = poly_mask([[(70, 300), (1370, 300), (1370, 2240), (70, 2240)]])
        over(img, bz, "#15140F")
        over(img, poly_mask([[(70, 300), (1370, 300), (1370, 420), (70, 420)]]), "#7A2A1E", 0.9)
        _lcd_scene(img, (130, 470, 1310, 2180), seed)
        for x in (110, 1330):
            for y in (2320, 2420):
                circ(img, x, y, 10, "#8C6C30")
        return img, 1.1, 0.25
    # dual-screen clamshell, gold face, cross pad and round action button
    img = vgrad([(0, "#2A1E10"), (1, "#120C06")])
    for (a, b) in ((120, 1190), (1290, 2440)):
        m = draw_mask(lambda d, ss, a=a, b=b: d.rounded_rectangle([60 * ss, a * ss, 1380 * ss, b * ss], radius=60 * ss, fill=255))
        WL.shadow_under(img, m, 0, 26, 30, 0.6)
        WL.comp(img, m, _brushed(seed + a, "#ECD596", "#B0893E", 0.06))
    over(img, poly_mask([[(300, 1190), (1140, 1190), (1140, 1290), (300, 1290)]]), "#3A2C18")
    for y in (1206, 1244):
        over(img, poly_mask([[(300, y), (1140, y), (1140, y + 6), (300, y + 6)]]), "#6A5428")
    over(img, poly_mask([[(150, 210), (1290, 210), (1290, 1100), (150, 1100)]]), "#16140E")
    _lcd_scene(img, (200, 260, 1240, 1050), seed + 3)
    over(img, poly_mask([[(330, 1400), (1110, 1400), (1110, 2080), (330, 2080)]]), "#16140E")
    _lcd_scene(img, (370, 1440, 1070, 2040), seed + 7)
    # cross pad (left) and action button (right)
    pad = poly_mask([[(140, 2190), (200, 2190), (200, 2130), (260, 2130), (260, 2190), (320, 2190), (320, 2250), (260, 2250), (260, 2310), (200, 2310), (200, 2250), (140, 2250)]])
    WL.shadow_under(img, pad, 4, 10, 10, 0.55)
    over(img, pad, "#1C1C1E")
    img += WL.blur(pad, 1.5)[..., None] * 0.0
    for x, y in ((1230, 2220),):
        WL.shadow_under(img, draw_mask(lambda d, ss: d.ellipse([(x - 82) * ss, (y - 82) * ss, (x + 82) * ss, (y + 82) * ss], fill=255)), 4, 12, 10, 0.6)
        circ(img, x, y, 84, "#4E140E")
        circ(img, x, y, 74, "#D23A22")
        glow(img, x - 22, y - 26, 26, C("#FFFFFF"), 0.25, "gauss")
    for k, x in enumerate((560, 720, 880)):
        over(img, draw_mask(lambda d, ss, x=x: d.rounded_rectangle([(x - 58) * ss, 2190 * ss, (x + 58) * ss, 2222 * ss], radius=16 * ss, fill=255)), "#8A1E18")
    return img, 1.1, 0.25


# ---- pinball: a dot-matrix display and a lit playfield --------------------------------------------------------------
@gen("pinball")
def g_pinball(seed, mode):
    r = np.random.default_rng(seed)
    if mode == "dmd":
        p = 16
        cols, rows = W // p, H // p
        bm = Image.new("L", (cols, rows), 0)
        d = ImageDraw.Draw(bm)
        d.fontmode = "1"
        # radial burst behind the text (dim shade), then text at full brightness
        cx, cy = cols / 2, rows * 0.43
        for k in range(28):
            a = k * 2 * math.pi / 28
            d.polygon([(cx, cy), (cx + math.cos(a) * 140, cy + math.sin(a) * 140), (cx + math.cos(a + 0.09) * 140, cy + math.sin(a + 0.09) * 140)], fill=50 if k % 2 else 0)
        d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=0)
        f8 = font("pressstart2p_regular.ttf", 8)
        for text, y, fill in (("SUPER", rows * 0.30, 160), ("JACKPOT", rows * 0.39, 255)):
            tw = d.textlength(text, font=f8)
            d.text((cols / 2 - tw / 2, y), text, font=f8, fill=fill)
        f16 = font("pressstart2p_regular.ttf", 8)
        tw = d.textlength("5250000", font=f16)
        d.text((cols / 2 - tw / 2, rows * 0.55), "5250000", font=f16, fill=200)
        d.rectangle([4, rows * 0.66, cols - 5, rows * 0.66 + 1], fill=110)
        for k in range(5):
            x0 = 8 + k * 12
            d.rectangle([x0, rows * 0.70, x0 + 8, rows * 0.70 + 6], fill=255 if k < 3 else 70)
        d.text((6, rows * 0.80), "BALL 3", font=f8, fill=130)
        d.text((cols - 6 - d.textlength("1UP", font=f8), rows * 0.80), "1UP", font=f8, fill=130)
        v = np.asarray(bm, np.float32) / 255.0
        v = np.select([v < 0.1, v < 0.3, v < 0.7], [0.0, 0.12, 0.45], 1.0).astype(np.float32)
        big = np.repeat(np.repeat(v, p, 0), p, 1)[:H, :W]
        big = np.pad(big, ((0, max(0, H - big.shape[0])), (0, max(0, W - big.shape[1]))))
        fx, fy = (XX % p) - p / 2 + 0.5, (YY % p) - p / 2 + 0.5
        dot = 1 - smooth(6.0, 7.2, np.sqrt(fx * fx + fy * fy))
        orange = C("#FF7A12")
        img = np.zeros((H, W, 3), np.float32) + C("#070200")
        img += dot[..., None] * C("#2A0E02") * 0.9
        lit = dot * big
        img += lit[..., None] * (orange * 1.15 + 0.3 * C("#FFE0A0") * big[..., None])
        img += blur(lit, 10)[..., None] * orange * 0.6
        img += blur(lit, 40)[..., None] * orange * 0.35
        return img, 1.0, 0.35
    # playfield
    img = vgrad([(0, "#140A3A"), (0.5, "#24104E"), (1, "#0C0620")])
    art = fbm(seed, 2.0, 4)
    img += ramp(art, [(0, "#000000"), (0.6, "#1A0A40"), (1, "#5A1A6E")]) * 0.45
    # printed sunburst art behind the bumpers
    ang = np.arctan2(YY - 900, XX - 720)
    burst = ((ang * 9 / math.pi) % 2 < 1).astype(np.float32) * np.exp(-np.sqrt((XX - 720) ** 2 + (YY - 900) ** 2) / 700)
    img += burst[..., None] * C("#3A1A8A") * 0.5

    def wood(d, ss):
        # rails, lanes, slingshots and flippers
        wc, rub = rgb("#E9ECF2"), rgb("#16161A")
        d.line(S(ss, [(110, 2560), (110, 700), (200, 330), (520, 140), (920, 140), (1240, 330), (1330, 700), (1330, 1500)]), fill=wc, width=int(ss * 14), joint="curve")
        for x in (470, 620, 770, 920):
            d.line(S(ss, [(x + 40, 210), (x + 40, 380)]), fill=wc, width=int(ss * 10))
        for side in (-1, 1):
            cx = 720 + side * 430
            d.line(S(ss, [(cx, 1720), (cx, 2080), (720 + side * 300, 2250)]), fill=wc, width=int(ss * 12), joint="curve")
            d.line(S(ss, [(720 + side * 600, 1600), (720 + side * 600, 2120), (720 + side * 330, 2310)]), fill=wc, width=int(ss * 12), joint="curve")
            tri = [(720 + side * 380, 1780), (720 + side * 380, 2010), (720 + side * 250, 2090)]
            d.polygon(S(ss, tri), fill=rgb("#F2F2F6"))
            d.line(S(ss, tri + [tri[0]]), fill=rub, width=int(ss * 12), joint="curve")
            # flipper
            px, py = 720 + side * 290, 2270
            tip = (720 + side * 70, 2360)
            ln = math.hypot(tip[0] - px, tip[1] - py)
            nx, ny = -(tip[1] - py) / ln, (tip[0] - px) / ln
            fl = [(px + nx * 40, py + ny * 40), (tip[0] + nx * 16, tip[1] + ny * 16), (tip[0] - nx * 16, tip[1] - ny * 16), (px - nx * 40, py - ny * 40)]
            d.polygon(S(ss, fl), fill=rgb("#F4F4F8"))
            d.ellipse([(px - 40) * ss, (py - 40) * ss, (px + 40) * ss, (py + 40) * ss], fill=rgb("#F4F4F8"))
            d.ellipse([(tip[0] - 16) * ss, (tip[1] - 16) * ss, (tip[0] + 16) * ss, (tip[1] + 16) * ss], fill=rgb("#F4F4F8"))
            d.line(S(ss, [fl[0], fl[1]]), fill=rgb("#D8261E"), width=int(ss * 9))
            d.ellipse([(px - 10) * ss, (py - 10) * ss, (px + 10) * ss, (py + 10) * ss], fill=rgb("#B8BCC8"))
    put(img, rgba_layer(wood))
    # inserts: arrow lamps in arcs, round inserts, rollovers
    lamps = []
    for k, (cx, cy, a, c_) in enumerate(((430, 1330, -0.55, "#FFD21A"), (560, 1230, -0.25, "#FF2E4A"), (720, 1190, 0.0, "#2EC8FF"), (880, 1230, 0.25, "#35E07A"), (1010, 1330, 0.55, "#FF8A1A"))):
        for j in range(3):
            y = cy + 60 + j * 120
            x = cx - math.sin(a) * j * 120
            lamps.append(("arrow", x, y, a, c_, j == 0 or (k + j) % 2 == 0))
    for k in range(7):
        x = 720 + (k - 3) * 96
        lamps.append(("round", x, 1760 + abs(k - 3) * -14, 0, ["#FFD21A", "#FF2E4A", "#2EC8FF"][k % 3], k % 2 == 0))
    for k, x in enumerate((510, 660, 810, 960)):
        lamps.append(("round", x, 290, 0, "#FFFFFF", k != 2))

    def lampdraw(d, ss, lit_only):
        for kind, x, y, a, c_, lit in lamps:
            if lit_only and not lit:
                continue
            fill = rgb(c_, 255 if lit else 90)
            if kind == "arrow":
                ca, sa = math.cos(a), math.sin(a)
                pts = [(0, -70), (52, 0), (27, 0), (27, 50), (-27, 50), (-27, 0), (-52, 0)]
                d.polygon([((x + px * ca - py * sa) * ss, (y + px * sa + py * ca) * ss) for px, py in pts], fill=fill)
            else:
                rad = 26 if y > 400 else 20
                d.ellipse([(x - rad) * ss, (y - rad) * ss, (x + rad) * ss, (y + rad) * ss], fill=fill)
    put(img, rgba_layer(lambda d, ss: lampdraw(d, ss, False)))
    lit = rgba_layer(lambda d, ss: lampdraw(d, ss, True))
    img += blur(lit[..., :3] * lit[..., 3:4], 16) * 1.3 + blur(lit[..., :3] * lit[..., 3:4], 60) * 0.7
    # pop bumpers
    for (x, y, c_) in ((560, 700, "#FF2E4A"), (880, 700, "#2EC8FF"), (720, 940, "#FFD21A")):
        WL.shadow_under(img, draw_mask(lambda d, ss, x=x, y=y: d.ellipse([(x - 120) * ss, (y - 120) * ss, (x + 120) * ss, (y + 120) * ss], fill=255)), 10, 20, 16, 0.5)
        circ(img, x, y, 122, "#F2F2F6")
        circ(img, x, y, 104, "#202028")
        circ(img, x, y, 92, c_)
        glow(img, x, y, 140, C(c_), 0.6, "exp")
        circ(img, x, y, 58, "#FFFFFF")
        ring(img, x, y, 58, 8, c_)
        circ(img, x - 20, y - 22, 14, "#FFFFFF", 0.8)
    # the ball
    bx, by = 860, 1560
    WL.shadow_under(img, draw_mask(lambda d, ss: d.ellipse([(bx - 44) * ss, (by - 44) * ss, (bx + 44) * ss, (by + 44) * ss], fill=255)), 14, 18, 10, 0.6)
    yy, xx = YY - by, XX - bx
    dist = np.sqrt(xx * xx + yy * yy)
    m = 1 - smooth(43, 45, dist)
    shade = np.clip(0.35 + 0.65 * np.clip(1 - dist / 44, 0, 1) ** 0.6, 0, 1)
    chrome = ramp(np.clip((yy / 44 + 1) / 2, 0, 1), [(0, "#FFFFFF"), (0.45, "#9AA0B0"), (0.55, "#3A3E4A"), (1, "#C8CCD8")]) * shade[..., None]
    WL.comp(img, m, chrome)
    glow(img, bx - 14, by - 16, 10, C("#FFFFFF"), 1.0, "gauss")
    WL.vignette(img, 0.35)
    return img, 1.3, 0.3


# ---- pursuit: a hazy daylight police chase and the car-select turntable ---------------------------------------------
@gen("pursuit")
def g_pursuit(seed, mode):
    r = np.random.default_rng(seed)
    amber, blue, red = "#F2A516", "#2F7DF6", "#F23A2E"
    if mode == "chase":
        hy = 1050
        img = vgrad([(0, "#9FA77A"), (0.30, "#C9C79A"), (0.41, "#E2D8A8"), (0.411, "#6E7452"), (0.6, "#4E5240"), (1, "#2A2C22")])
        glow(img, 1140, 380, 260, C("#FFF2C0"), 0.6, "exp")
        # distant hills and trees
        prof = WL.profile(seed, hy - 60, 70, 1.4, 5)
        WL.ridge(img, prof, "#7E8A62", "#5E6848")
        prof2 = WL.profile(seed + 1, hy + 10, 40, 3.0, 5)
        WL.ridge(img, prof2, "#3E4632", "#2E3426")
        # road
        WL._quad(img, [(700, hy), (740, hy), (W + 900, H), (-900, H)], "#4A4C44")
        tex = fbm(seed + 3, 8, 4)
        road = poly_mask([[(700, hy), (740, hy), (W + 900, H), (-900, H)]])
        img *= (1 + road * (tex - 0.5) * 0.18)[..., None]
        for k in range(14):
            z0, z1 = 1 + k * 0.62, 1 + k * 0.62 + 0.3
            y0, y1 = hy + 1500 / (z1 + 0.6), hy + 1500 / (z0 + 0.6)
            for s in (-1, 1):
                xa, xb = 720 + s * 420 / (z1 + 0.6), 720 + s * 420 / (z0 + 0.6)
                w0, w1 = 7 / (z1 + 0.6), 7 / (z0 + 0.6)
                WL._quad(img, [(xa - w0, y0), (xa + w0, y0), (xb + w1, y1), (xb - w1, y1)], "#E8E2C4", 0.75)
        for s in (-1, 1):
            WL._quad(img, [(720 + s * 30, hy), (720 + s * 36, hy), (720 + s * 1600, H), (720 + s * 1500, H)], "#D8CFA0", 0.6)
        # heat haze
        img = img * 0.82 + vgrad([(0, "#B8B47E"), (1, "#5A5A3A")]) * 0.18
        # player car rear
        def car(d, ss):
            body = rgb("#20221E")
            d.polygon(S(ss, [(430, 2010), (470, 1830), (560, 1730), (880, 1730), (970, 1830), (1010, 2010), (1010, 2120), (430, 2120)]), fill=body)
            d.polygon(S(ss, [(540, 1760), (900, 1760), (950, 1850), (490, 1850)]), fill=rgb("#565C58"))
            d.rectangle([400 * ss, 1840 * ss, 1040 * ss, 1866 * ss], fill=rgb("#121410"))
            d.rectangle([440 * ss, 2120 * ss, 540 * ss, 2200 * ss], fill=rgb("#0A0A0A"))
            d.rectangle([900 * ss, 2120 * ss, 1000 * ss, 2200 * ss], fill=rgb("#0A0A0A"))
            for x in (470, 970):
                d.polygon(S(ss, [(x - 40, 1920), (x + 40, 1920), (x + 30, 1955), (x - 30, 1955)]), fill=rgb("#E82A22"))
            d.rectangle([600 * ss, 1960 * ss, 840 * ss, 2010 * ss], fill=rgb("#D8D4BE"))
            for x in (640, 800):
                d.ellipse([(x - 20) * ss, 2080 * ss, (x + 20) * ss, 2110 * ss], fill=rgb("#3A3A36"))
        cl = rgba_layer(car)
        WL.shadow_under(img, cl[..., 3], 0, 30, 30, 0.6)
        put(img, cl)
        for x in (470, 970):
            glow(img, x, 1937, 70, C("#FF2A1A"), 0.7, "exp")
        # police lights closing in from both rear corners
        for (x, y, c_) in ((90, 2360, red), (300, 2420, blue), (1150, 2380, blue), (1360, 2330, red)):
            glow(img, x, y, 260, C(c_), 1.4, "exp")
            glow(img, x, y, 90, C(c_), 1.2, "gauss")
            glow(img, x, y, 30, C("#FFFFFF"), 1.0, "gauss")
        WL._streaks(img, seed + 5, 720, hy, 40, ["#FFF2C0", "#E8E0B0"], (300, 600), (900, 1500), (0.3, math.pi - 0.3), (1, 3), 0.18, (YY > hy).astype(np.float32))
        # HUD: heat meter, pursuit bar, speedometer with nitro
        def hud(d, ss):
            for k in range(5):
                x = 70 + k * 74
                d.polygon(S(ss, [(x + 14, 90), (x + 64, 90), (x + 50, 136), (x, 136)]), fill=rgb(red if k < 4 else "#2A2A24", 240))
                d.polygon(S(ss, [(x + 14, 90), (x + 64, 90), (x + 50, 136), (x, 136)]), outline=rgb("#000000", 160), width=int(ss * 3))
            rr(d, ss, (270, 2440, 1170, 2478), 6, fill=rgb("#101210", 200))
            rr(d, ss, (276, 2446, 640, 2472), 4, fill=rgb("#4FD15A"))
            rr(d, ss, (860, 2446, 1164, 2472), 4, fill=rgb(red))
            d.polygon(S(ss, [(720, 2430), (742, 2406), (698, 2406)]), fill=rgb("#FFFFFF"))
            cx, cy, R = 1200, 2180, 190
            d.ellipse([(cx - R - 18) * ss, (cy - R - 18) * ss, (cx + R + 18) * ss, (cy + R + 18) * ss], fill=rgb("#0C0E0A", 190))
            for k in range(41):
                a = math.radians(140 + k * 6.5)
                L = 34 if k % 5 == 0 else 16
                c_ = rgb(red) if k > 33 else rgb("#F2EEDC")
                d.line([((cx + math.cos(a) * (R - L)) * ss, (cy + math.sin(a) * (R - L)) * ss), ((cx + math.cos(a) * R) * ss, (cy + math.sin(a) * R) * ss)], fill=c_, width=int(ss * (5 if k % 5 == 0 else 3)))
            a = math.radians(140 + 28 * 6.5)
            d.line([(cx * ss, cy * ss), ((cx + math.cos(a) * (R - 26)) * ss, (cy + math.sin(a) * (R - 26)) * ss)], fill=rgb(amber), width=int(ss * 9))
            d.ellipse([(cx - 22) * ss, (cy - 22) * ss, (cx + 22) * ss, (cy + 22) * ss], fill=rgb(amber))
            seg_text(d, ss, cx - 70, cy + 50, 34, 62, 8, "187", rgb("#F2EEDC"), slant=0.1)
            rr(d, ss, (cx - R - 70, cy - 150, cx - R - 40, cy + 150), 6, fill=rgb("#0C0E0A", 200))
            rr(d, ss, (cx - R - 66, cy - 40, cx - R - 44, cy + 146), 4, fill=rgb("#22B8F0"))
        hl = rgba_layer(hud)
        put(img, hl)
        img += blur(hl[..., :3] * hl[..., 3:4], 8) * 0.25
        return img, 1.6, 0.3
    # car select: studio turntable under a spotlight
    img = vgrad([(0, "#1A1C16"), (0.55, "#26281E"), (0.56, "#14150F"), (1, "#0A0B08")])
    glow(img, 720, 1500, 900, C("#C9B878"), 0.18, "gauss")
    cone = poly_mask([[(600, 0), (840, 0), (1320, 1660), (120, 1660)]])
    img += blur(cone, 40)[..., None] * C("#F2E6B8") * 0.10
    WL._quad(img, [(0, 1430), (W, 1430), (W, H), (0, H)], "#121310", 0.6)

    def table(d, ss):
        d.ellipse([60 * ss, 1440 * ss, 1380 * ss, 1840 * ss], fill=rgb("#20221C"))
        d.ellipse([60 * ss, 1440 * ss, 1380 * ss, 1840 * ss], outline=rgb(amber), width=int(ss * 6))
        d.ellipse([150 * ss, 1480 * ss, 1290 * ss, 1800 * ss], outline=rgb("#3A3C30"), width=int(ss * 3))
        for k in range(36):
            a = k * 2 * math.pi / 36
            x, y = 720 + math.cos(a) * 660, 1640 + math.sin(a) * 200
            d.ellipse([(x - 7) * ss, (y - 5) * ss, (x + 7) * ss, (y + 5) * ss], fill=rgb("#FFE3A0", 230 if math.sin(a) > -0.2 else 90))
    tl = rgba_layer(table)
    put(img, tl)
    img += blur(tl[..., :3] * tl[..., 3:4], 14) * 0.5

    def car(d, ss):
        coupe(d, ss, 170, 1640, 1100, rgb("#2C2F2A"), glass=rgb("#0E100E"), line=rgb("#F2A516"))
    cl = rgba_layer(car)
    WL.shadow_under(img, draw_mask(lambda d, ss: d.ellipse([200 * ss, 1580 * ss, 1240 * ss, 1690 * ss], fill=255)), 0, 0, 30, 0.85)
    put(img, cl)
    rim_light = blur(cl[..., 3], 3) - blur(cl[..., 3], 1) * 0
    hi = np.clip(cl[..., 3] - np.roll(cl[..., 3], 10, 0), 0, 1)
    img += hi[..., None] * C("#FFE9B0") * 0.55
    _reflect_img = img.copy()
    WL._reflect(img, 1640, 0.25, 220.0, 6.0, 2.0, seed)

    def ui(d, ss):
        for s in (-1, 1):
            x = 720 + s * 620
            d.polygon(S(ss, [(x, 1220), (x - s * 60, 1160), (x - s * 60, 1280)]), fill=rgb(amber))
        for k in range(3):
            y = 1960 + k * 120
            d.polygon(S(ss, [(120, y), (300, y), (284, y + 56), (104, y + 56)]), fill=rgb("#F2EEDC", 40))
            d.rectangle([140 * ss, (y + 20) * ss, 260 * ss, (y + 36) * ss], fill=rgb("#F2EEDC", 200))
            n = (8, 6, 9)[k]
            for j in range(10):
                x = 340 + j * 98
                d.polygon(S(ss, [(x + 14, y + 6), (x + 88, y + 6), (x + 76, y + 50), (x, y + 50)]), fill=rgb(amber if j < n else "#3A3C30"))
        for k in range(4):
            x = 120 + k * 310
            d.polygon(S(ss, [(x + 20, 150), (x + 290, 150), (x + 270, 214), (x, 214)]), fill=rgb(amber) if k == 1 else rgb("#F2EEDC", 36))
            d.rectangle([(x + 70) * ss, 176 * ss, (x + 200) * ss, 190 * ss], fill=rgb("#14150F") if k == 1 else rgb("#F2EEDC", 180))
    ul = rgba_layer(ui)
    put(img, ul)
    img += blur(ul[..., :3] * ul[..., 3:4], 10) * 0.25
    return img, 1.5, 0.35


# ---- open-city: the pause-menu map and the radio wheel ---------------------------------------------------------------
@gen("opencity")
def g_opencity(seed, mode):
    r = np.random.default_rng(seed)
    if mode == "map":
        sea = vgrad([(0, "#2C4558"), (1, "#1F3546")])
        img = sea.copy()
        n = fbm(seed, 2.4, 6)
        cxn, cyn = (XX - 760) / 900, (YY - 1320) / 1300
        land = n * 0.55 + (1 - np.sqrt(cxn ** 2 + cyn ** 2)) * 0.9
        lm = smooth(0.52, 0.535, land)
        beach = smooth(0.50, 0.52, land) - lm
        WL.comp(img, beach, C("#B9AE86"))
        hills = fbm(seed + 7, 3, 5)
        landc = ramp(hills, [(0, "#3C434A"), (0.6, "#454D54"), (1, "#5A6066")])
        WL.comp(img, lm, landc)
        park = smooth(0.6, 0.64, fbm(seed + 9, 5, 4)) * lm * (YY < 1500)
        WL.comp(img, park, C("#33573C"), 0.85)
        # street grid (warped) in the south-west city
        city = lm * smooth(0.6, 0.66, land) * (1 - park)
        g = np.minimum(np.abs(((XX + YY * 0.18 + noise(seed + 2, 3) * 40) % 74) - 37), np.abs(((YY - XX * 0.12) % 62) - 31))
        streets = (1 - smooth(1.5, 3.5, g)) * city
        WL.comp(img, streets, C("#8E979F"), 0.8)

        def roads(d, ss):
            hw = [(150, 2350), (380, 1900), (560, 1520), (640, 1100), (820, 700), (1100, 420), (1250, 160)]
            d.line(S(ss, hw), fill=rgb("#D8C27A"), width=int(ss * 14), joint="curve")
            hw2 = [(260, 900), (600, 1000), (900, 1240), (1150, 1640), (1280, 2050)]
            d.line(S(ss, hw2), fill=rgb("#D8C27A"), width=int(ss * 11), joint="curve")
            d.rectangle([880 * ss, 1900 * ss, 1180 * ss, 2060 * ss], outline=rgb("#9AA3AD"), width=int(ss * 8))
            d.line(S(ss, [(900, 1980), (1160, 1980)]), fill=rgb("#9AA3AD"), width=int(ss * 12))
            route = [(560, 1520), (640, 1100), (900, 1240), (1000, 1390), (1060, 1470)]
            d.line(S(ss, route), fill=rgb("#A35BFF"), width=int(ss * 16), joint="curve")
        rl = rgba_layer(roads)
        put(img, rl * np.stack([lm] * 3 + [np.ones_like(lm)], -1) if False else rl)
        purple = rl[..., 3] * ((rl[..., 0] < 0.75) & (rl[..., 2] > 0.8))
        img += blur(purple.astype(np.float32), 8)[..., None] * C("#A35BFF") * 0.6

        def blips(d, ss):
            icons = [(430, 1700, "#F2C230", "sq"), (980, 820, "#4FA8FF", "ci"), (760, 560, "#6CC04A", "tr"), (300, 1150, "#FF6AA8", "di"),
                     (1180, 1150, "#FFFFFF", "ci"), (620, 2030, "#4FA8FF", "sq"), (520, 780, "#F28A30", "tr"), (1030, 2000, "#FFFFFF", "di")]
            for x, y, c_, k in icons:
                d.ellipse([(x - 30) * ss, (y - 30) * ss, (x + 30) * ss, (y + 30) * ss], fill=rgb("#111418"), outline=rgb("#FFFFFF"), width=int(ss * 4))
                if k == "sq":
                    d.rectangle([(x - 12) * ss, (y - 12) * ss, (x + 12) * ss, (y + 12) * ss], fill=rgb(c_))
                elif k == "ci":
                    d.ellipse([(x - 13) * ss, (y - 13) * ss, (x + 13) * ss, (y + 13) * ss], fill=rgb(c_))
                elif k == "tr":
                    d.polygon(S(ss, [(x, y - 15), (x + 15, y + 11), (x - 15, y + 11)]), fill=rgb(c_))
                else:
                    d.polygon(S(ss, [(x, y - 16), (x + 16, y), (x, y + 16), (x - 16, y)]), fill=rgb(c_))
            wx, wy = 1060, 1470
            d.ellipse([(wx - 34) * ss, (wy - 90) * ss, (wx + 34) * ss, (wy - 22) * ss], fill=rgb("#F2C230"))
            d.polygon(S(ss, [(wx - 28, wy - 46), (wx + 28, wy - 46), (wx, wy)]), fill=rgb("#F2C230"))
            d.ellipse([(wx - 12) * ss, (wy - 68) * ss, (wx + 12) * ss, (wy - 44) * ss], fill=rgb("#111418"))
            px, py = 560, 1520
            d.polygon(S(ss, [(px, py - 40), (px + 30, py + 32), (px, py + 18), (px - 30, py + 32)]), fill=rgb("#FFFFFF"), outline=rgb("#111418"), width=int(ss * 4))
            # pause menu chrome: tab row, legend panel
            d.rectangle([0, 0, W * ss, 300 * ss], fill=rgb("#0A0C10", 170))
            for k in range(5):
                x = 70 + k * 262
                d.rectangle([x * ss, 170 * ss, (x + 250) * ss, 236 * ss], fill=rgb("#FFFFFF") if k == 0 else rgb("#0A0C10", 200))
                d.rectangle([(x + 60) * ss, 196 * ss, (x + 190) * ss, 210 * ss], fill=rgb("#0A0C10") if k == 0 else rgb("#FFFFFF", 190))
            d.rectangle([70 * ss, 80 * ss, 560 * ss, 120 * ss], fill=rgb("#FFFFFF", 230))
            d.rectangle([1100 * ss, 86 * ss, 1370 * ss, 114 * ss], fill=rgb("#6CC04A"))
            d.rectangle([40 * ss, 2120 * ss, 560 * ss, 2480 * ss], fill=rgb("#0A0C10", 190))
            for k, c_ in enumerate(("#F2C230", "#4FA8FF", "#6CC04A", "#FF6AA8", "#A35BFF")):
                y = 2160 + k * 62
                d.ellipse([70 * ss, y * ss, 106 * ss, (y + 36) * ss], fill=rgb(c_))
                d.rectangle([130 * ss, (y + 12) * ss, (130 + 200 + (k * 53) % 180) * ss, (y + 24) * ss], fill=rgb("#FFFFFF", 200))
        put(img, rgba_layer(blips))
        WL.vignette(img, 0.4)
        return img, 1.2, 0.35
    # radio wheel over a blurred sunset boulevard
    img = vgrad([(0, "#2A1440"), (0.32, "#B23A6A"), (0.5, "#FF8A3C"), (0.6, "#FFC46A"), (0.61, "#3A1E2A"), (1, "#140A12")])
    WL.disc(img, 720, 1440, 300, "#FFE6A0", "#FF7A3A")
    WL._city(img, seed + 1, 1560, (120, 600), (70, 170), "#24101E", win=["#FFB060", "#FFD48A"], win_p=0.22)
    over(img, poly_mask([[(0, 1560), (W, 1560), (W, H), (0, H)]]), "#1A0C16")

    def palms(d, ss):
        for (x, base, h, lean) in ((140, 1700, 900, 0.12), (300, 1720, 700, -0.08), (1220, 1710, 980, -0.15), (1360, 1690, 640, 0.1)):
            WL._palm(d, r, x, base, h, lean, ss)
    over(img, draw_mask(palms), "#140812")
    WL._reflect(img, 1560, 0.5, 600.0, 10.0, 12.0, seed)
    img = blur(img, 10)
    img *= 0.58

    def wheel(d, ss):
        cx, cy, R = 720, 1280, 500
        d.ellipse([(cx - R - 120) * ss, (cy - R - 120) * ss, (cx + R + 120) * ss, (cy + R + 120) * ss], fill=rgb("#000000", 90))
        shapes = ["star", "bolt", "note", "wave", "diamond", "sun", "heart", "tri", "bars", "ring", "cross", "moon"]
        for k, sh in enumerate(shapes):
            a = -math.pi / 2 + k * 2 * math.pi / 12
            x, y = cx + math.cos(a) * R, cy + math.sin(a) * R
            sel = k == 2
            rad = 118 if sel else 96
            d.ellipse([(x - rad) * ss, (y - rad) * ss, (x + rad) * ss, (y + rad) * ss], fill=rgb("#101014", 235), outline=rgb("#FFFFFF") if sel else rgb("#FFFFFF", 70), width=int(ss * (10 if sel else 3)))
            c_ = ["#FFB347", "#4FC3F7", "#FF6AA8", "#6CC04A", "#B388FF", "#FFD54F", "#FF5252", "#26C6DA", "#FFFFFF", "#F48FB1", "#AED581", "#90CAF9"][k]
            s = 0.62 if sel else 0.5
            ic = [(px * s + x, py * s + y) for px, py in {
                "star": [(0, -70), (20, -22), (70, -20), (30, 12), (44, 64), (0, 34), (-44, 64), (-30, 12), (-70, -20), (-20, -22)],
                "bolt": [(-10, -72), (40, -72), (10, -10), (44, -10), (-20, 74), (-4, 10), (-40, 10)],
                "note": [(-30, -60), (50, -76), (50, 40), (30, 50), (30, -40), (-10, -32), (-10, 56), (-34, 66), (-50, 50), (-30, 40)],
                "wave": [(-70, 0), (-46, -40), (-22, 0), (2, 40), (26, 0), (50, -40), (70, -10), (50, 10), (26, -24), (2, 16), (-22, -24), (-46, 16)],
                "diamond": [(0, -70), (60, 0), (0, 70), (-60, 0)],
                "sun": [(int(math.cos(t / 8 * math.pi) * (70 if t % 2 == 0 else 40)), int(math.sin(t / 8 * math.pi) * (70 if t % 2 == 0 else 40))) for t in range(16)],
                "heart": [(0, 60), (-62, -2), (-60, -44), (-30, -62), (0, -36), (30, -62), (60, -44), (62, -2)],
                "tri": [(0, -66), (64, 52), (-64, 52)],
                "bars": [(-60, 60), (-60, -10), (-30, -10), (-30, 60), (-15, 60), (-15, -60), (15, -60), (15, 60), (30, 60), (30, -30), (60, -30), (60, 60)],
                "ring": [(int(math.cos(t / 10 * math.pi) * 64), int(math.sin(t / 10 * math.pi) * 64)) for t in range(20)],
                "cross": [(-20, -66), (20, -66), (20, -20), (66, -20), (66, 20), (20, 20), (20, 66), (-20, 66), (-20, 20), (-66, 20), (-66, -20), (-20, -20)],
                "moon": [(int(math.cos(t / 12 * math.pi) * 64), int(math.sin(t / 12 * math.pi) * 64)) for t in range(4, 21)] + [(int(math.cos(t / 12 * math.pi) * 44 + 22), int(math.sin(t / 12 * math.pi) * 44 - 8)) for t in range(20, 3, -1)],
            }[sh]]
            d.polygon(S(ss, ic), fill=rgb(c_))
        d.ellipse([(cx - 230) * ss, (cy - 230) * ss, (cx + 230) * ss, (cy + 230) * ss], fill=rgb("#0C0C10", 220), outline=rgb("#FFFFFF", 120), width=int(ss * 3))
        d.rectangle([(cx - 150) * ss, (cy - 40) * ss, (cx + 150) * ss, (cy - 6) * ss], fill=rgb("#FFFFFF", 235))
        d.rectangle([(cx - 100) * ss, (cy + 20) * ss, (cx + 100) * ss, (cy + 40) * ss], fill=rgb("#FFFFFF", 140))
        for k in range(9):
            hgt = [18, 34, 52, 40, 64, 30, 48, 22, 12][k]
            d.rectangle([(cx - 90 + k * 22) * ss, (cy + 120 - hgt) * ss, (cx - 76 + k * 22) * ss, (cy + 120) * ss], fill=rgb("#FF6AA8"))
    wl = rgba_layer(wheel)
    put(img, wl)
    img += blur(wl[..., :3] * wl[..., 3:4], 14) * 0.18
    return img, 1.2, 0.3


# ---- command-window: a 16-bit JRPG battle screen and a crystal shrine ------------------------------------------------
def _window(d, x0, y0, x1, y1, top=(64, 80, 214), bot=(14, 22, 104)):
    """A pixel JRPG window: vertical blue gradient, white outer border, grey inner rule, cut corners."""
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        c_ = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        inset = 2 if y in (y0, y1) else (1 if y in (y0 + 1, y1 - 1) else 0)
        d.line([(x0 + inset, y), (x1 - inset, y)], fill=c_)
    white = (236, 236, 244)
    d.line([(x0 + 2, y0), (x1 - 2, y0)], fill=white)
    d.line([(x0 + 2, y1), (x1 - 2, y1)], fill=white)
    d.line([(x0, y0 + 2), (x0, y1 - 2)], fill=white)
    d.line([(x1, y0 + 2), (x1, y1 - 2)], fill=white)
    for (px, py) in ((x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x0 + 1, y1 - 1), (x1 - 1, y1 - 1)):
        d.point((px, py), fill=white)
    d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], outline=(150, 158, 196))


def _hand(d, x, y, s=1):
    """A white pointing-glove cursor (generic menu pointer), pointing right."""
    pts = [(0, 3), (6, 3), (8, 1), (14, 1), (15, 2), (14, 3), (10, 3), (10, 4), (13, 4), (13, 5), (10, 5), (10, 6), (12, 6), (12, 7), (10, 7), (9, 8), (2, 8), (0, 7)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=(250, 250, 250), outline=(40, 40, 60))


@gen("command")
def g_command(seed, mode):
    r = np.random.default_rng(seed)
    if mode == "battle":
        f = 6
        im = lowres_canvas(f)
        d = ImageDraw.Draw(im)
        w, h = im.size
        for y in range(0, 250):
            band = int(y / 250 * 9) / 9
            d.line([(0, y), (w, y)], fill=(int(60 + 120 * band), int(110 + 110 * band), int(200 + 40 * band)))
        for cx, cy, cw in ((40, 46, 46), (150, 30, 60), (210, 70, 36)):
            for k in range(4):
                d.ellipse([cx + k * cw / 5 - cw / 3, cy - 6 - (k % 2) * 5, cx + k * cw / 5 + cw / 3, cy + 8], fill=(244, 246, 255))
            d.rectangle([cx - cw / 3, cy + 2, cx + cw * 0.9, cy + 8], fill=(214, 224, 250))
        ys = [150 + 14 * math.sin(x / 19.0 + 1.2) + 9 * math.sin(x / 7.0) for x in range(w)]
        for x in range(w):
            d.line([(x, ys[x]), (x, 250)], fill=(92, 112, 170))
            d.line([(x, ys[x]), (x, ys[x] + 4)], fill=(228, 236, 252))
        ys2 = [188 + 8 * math.sin(x / 23.0) + 5 * math.sin(x / 9.0 + 2) for x in range(w)]
        for x in range(w):
            d.line([(x, ys2[x]), (x, 250)], fill=(58, 120, 78))
        for y in range(212, 252):
            t = (y - 212) / 40
            d.line([(0, y), (w, y)], fill=(int(70 + 40 * t), int(150 + 30 * t), int(70 + 10 * t)))
        for _ in range(90):
            x, y = int(r.integers(0, w)), int(r.integers(214, 250))
            d.line([(x, y), (x + 1, y - 2)], fill=(40, 110, 54))
        cx = 176
        d.rectangle([cx, 160, cx + 26, 184], fill=(70, 80, 130))
        for tx in (cx - 4, cx + 22):
            d.rectangle([tx, 150, tx + 8, 184], fill=(70, 80, 130))
            d.polygon([(tx - 1, 150), (tx + 4, 140), (tx + 9, 150)], fill=(150, 60, 70))
        d.rectangle([cx + 10, 174, cx + 15, 184], fill=(30, 30, 50))
        # windows: commands (left), targets (right) and the party
        _window(d, 6, 246, 104, 340)
        for k, ic in enumerate(["sword", "star", "flask", "shield"]):
            y = 260 + k * 19
            x = 30
            if ic == "sword":
                d.line([(x, y + 9), (x + 9, y)], fill=(220, 226, 236), width=2)
                d.line([(x + 1, y + 5), (x + 4, y + 8)], fill=(210, 170, 70), width=2)
            elif ic == "star":
                d.polygon([(x + 5, y), (x + 7, y + 4), (x + 11, y + 4), (x + 8, y + 7), (x + 9, y + 11), (x + 5, y + 8), (x + 1, y + 11), (x + 2, y + 7), (x - 1, y + 4), (x + 3, y + 4)], fill=(255, 220, 90))
            elif ic == "flask":
                d.rectangle([x + 4, y, x + 6, y + 3], fill=(230, 230, 240))
                d.ellipse([x + 1, y + 3, x + 9, y + 11], fill=(90, 200, 255))
            else:
                d.polygon([(x + 1, y), (x + 9, y), (x + 9, y + 6), (x + 5, y + 11), (x + 1, y + 6)], fill=(200, 206, 220))
            d.rectangle([x + 16, y + 3, x + 16 + (52, 40, 34, 46)[k], y + 7], fill=(236, 236, 244))
        _hand(d, 8, 262, 1)
        _window(d, 110, 246, 234, 300)
        for k in range(2):
            d.rectangle([122, 260 + k * 18, 122 + (70, 54)[k], 264 + k * 18], fill=(236, 236, 244))
        _window(d, 6, 344, 234, 422)
        f8 = font("pressstart2p_regular.ttf", 8)
        for k in range(3):
            y = 356 + k * 22
            d.rectangle([16, y + 1, 16 + (44, 38, 50)[k], y + 6], fill=(236, 236, 244))
            d.text((70, y), ("1420", "0386", "0975")[k], font=f8, fill=(255, 236, 120) if k == 1 else (236, 236, 244))
            d.text((104, y), "/", font=f8, fill=(180, 186, 220))
            d.text((114, y), ("1420", "1390", "1104")[k], font=f8, fill=(236, 236, 244))
            d.rectangle([166, y, 226, y + 7], fill=(10, 14, 50), outline=(150, 158, 196))
            full = (1.0, 0.62, 0.35)[k]
            d.rectangle([167, y + 1, 167 + int(58 * full), y + 6], fill=(250, 214, 64) if full >= 1 else (120, 196, 255))
        img = pixelate(np.asarray(im, np.float32) / 255.0, f)
        scanlines(img, 6, 0.08)
        return img, 0.8, 0.15
    # crystal shrine
    img = vgrad([(0, "#03040E"), (0.45, "#0A1236"), (1, "#05060F")])
    for k in range(5):
        x = 360 + k * 180 + r.uniform(-40, 40)
        shaft = poly_mask([[(x - 30, 0), (x + 30, 0), (x + 160, 1900), (x - 160, 1900)]])
        img += blur(shaft, 30)[..., None] * C("#4A7CFF") * 0.05
    for side in (-1, 1):
        prof = WL.profile(seed + side + 5, 0, 1, 1.4, 6, n=H)
        pts = [(720 + side * (480 + 240 * float(prof[int(i)]) + 60 * math.sin(i / 300.0)), float(i)) for i in np.linspace(0, H - 1, 60)]
        wall = poly_mask([[(720 + side * 1000, 0)] + pts + [(720 + side * 1000, H)]])
        tex = fbm(seed + 20 + side, 4, 5)
        WL.comp(img, wall, ramp(tex, [(0, "#04050C"), (1, "#141A36")]))

    def ped(d, ss):
        d.rectangle([360 * ss, 2040 * ss, 1080 * ss, 2240 * ss], fill=rgb("#141838"))
        d.ellipse([360 * ss, 2160 * ss, 1080 * ss, 2320 * ss], fill=rgb("#141838"))
        d.ellipse([360 * ss, 1960 * ss, 1080 * ss, 2120 * ss], fill=rgb("#1A2048"))
        d.ellipse([360 * ss, 1960 * ss, 1080 * ss, 2120 * ss], outline=rgb("#8FB8FF"), width=int(ss * 4))
        for k in range(24):
            a = k * 2 * math.pi / 24
            x, y = 720 + math.cos(a) * 300, 2040 + math.sin(a) * 62
            d.ellipse([(x - 7) * ss, (y - 5) * ss, (x + 7) * ss, (y + 5) * ss], fill=rgb("#FFE28A"))
    pl = rgba_layer(ped)
    put(img, pl)
    gold = pl[..., 3] * (pl[..., 0] > 0.9)
    img += blur(gold.astype(np.float32), 12)[..., None] * C("#FFD86A") * 0.9
    cx, cy, hh, ww = 720, 1120, 640, 230
    top, bot, L, R_, F = (cx, cy - hh), (cx, cy + hh * 0.9), (cx - ww, cy - 60), (cx + ww, cy - 60), (cx + 40, cy + 10)
    faces = [([top, L, F], "#9FE4FF", "#3A7CF0"), ([top, F, R_], "#5FB0FF", "#1C3FB0"), ([L, bot, F], "#4A8CF0", "#142C90"), ([F, bot, R_], "#2A5ED0", "#0A1A60")]
    glow(img, cx, cy, 520, C("#3A6CFF"), 0.5, "exp")
    for pts, c0, c1 in faces:
        m = poly_mask([pts])
        y0_, y1_ = min(p[1] for p in pts), max(p[1] for p in pts)
        WL.comp(img, m, ramp(np.clip((YY - y0_) / max(1, y1_ - y0_), 0, 1), [(0, c0), (1, c1)]))
    em = line_mask([[top, L, bot, R_, top], [top, F, bot], [L, F, R_]], 3)
    neon(img, em, "#CFF2FF", core=0.8, glows=((3, 0.8), (14, 0.5)))
    glow(img, cx - 60, cy - 260, 60, C("#FFFFFF"), 0.6, "gauss")
    for k in range(9):
        a = k * 2 * math.pi / 9 + 0.3
        sx, sy = cx + math.cos(a) * 470, cy + math.sin(a) * 300 + 120
        sz = 40 + 20 * (k % 3)
        sm = poly_mask([[(sx, sy - sz), (sx + sz * 0.4, sy), (sx, sy + sz), (sx - sz * 0.4, sy)]])
        over(img, sm, "#7FC8FF", 0.85)
        img += blur(sm, 10)[..., None] * C("#5AA0FF") * 0.6
    stars(img, seed + 4, 500, 0, H, (0.15, 0.9), 0.9, ("#BFE0FF", "#FFFFFF", "#FFE6A0"), big=10)
    WL.vignette(img, 0.4)
    return img, 1.3, 0.3


# ---- codec-ops: a radio-call screen and an overhead radar ----------------------------------------------------------
@gen("codec")
def g_codec(seed, mode):
    r = np.random.default_rng(seed)
    green, dim = "#3DFF7A", "#0F5A28"
    img = np.zeros((H, W, 3), np.float32) + C("#010603")
    if mode == "call":
        for (x0, x1) in ((60, 500), (940, 1380)):
            y0, y1 = 760, 1400
            st = r.random(((y1 - y0) // 4, (x1 - x0) // 4)).astype(np.float32)
            st = np.repeat(np.repeat(st, 4, 0), 4, 1)
            band = (np.sin(np.arange(y1 - y0) / 18.0) * 0.5 + 0.5)[:, None] * 0.4 + 0.3
            sub = img[y0:y1, x0:x1]
            sub += (st * band)[..., None] * C(green) * 0.5
            sub += ((np.arange(y1 - y0)[:, None] % 90) < 6)[..., None] * C(green) * 0.25

        def ui(d, ss):
            g, gd = rgb(green), rgb(green, 120)
            for (x0, x1) in ((60, 500), (940, 1380)):
                d.rectangle([x0 * ss, 760 * ss, x1 * ss, 1400 * ss], outline=g, width=int(ss * 6))
                d.rectangle([(x0 - 18) * ss, 742 * ss, (x1 + 18) * ss, 1418 * ss], outline=gd, width=int(ss * 2))
                d.rectangle([x0 * ss, 1430 * ss, x1 * ss, 1490 * ss], outline=gd, width=int(ss * 3))
            seg_text(d, ss, 545, 1060, 56, 110, 13, "142.37", g, ghost=rgb(green, 26), gap=12, slant=0.0)
            for k in range(12):
                hgt = 20 + k * 14
                d.rectangle([(556 + k * 28) * ss, (1010 - hgt) * ss, (574 + k * 28) * ss, 1010 * ss], fill=g if k < 9 else gd)
            rr(d, ss, (610, 760, 830, 830), 34, outline=g, width=5)
            d.rectangle([668 * ss, 788 * ss, 772 * ss, 802 * ss], fill=g)
            for s_ in (-1, 1):
                x = 720 + s_ * 150
                d.polygon(S(ss, [(x, 1290), (x - s_ * 50, 1250), (x - s_ * 50, 1330)]), fill=g)
            rr(d, ss, (600, 1260, 840, 1320), 8, outline=g, width=4)
            d.rectangle([640 * ss, 1284 * ss, 800 * ss, 1296 * ss], fill=g)
            for k in range(3):
                d.rectangle([(120 + k * 420) * ss, 1900 * ss, (420 + k * 420) * ss, 1906 * ss], fill=gd)
            for k in range(6):
                d.rectangle([140 * ss, (1980 + k * 70) * ss, (140 + (900, 1100, 760, 1040, 620, 980)[k]) * ss, (2010 + k * 70) * ss], fill=rgb(green, 70 if k else 160))
        ul = rgba_layer(ui)
        add(img, ul)
        lit = ul[..., :3] * ul[..., 3:4]
        img += blur(lit, 6) * 0.7 + blur(lit, 30) * 0.4
    else:
        cx, cy = 720, 1280
        gr = ((((XX - cx) % 80) < 2) | (((YY - cy) % 80) < 2)).astype(np.float32)
        img += gr[..., None] * C(dim) * 0.5
        walls = [(120, 300, 560, 520), (820, 260, 1320, 420), (200, 900, 420, 1650), (980, 760, 1240, 1180), (520, 1900, 1100, 2100), (120, 2200, 380, 2460), (1100, 1600, 1360, 2350)]
        wm = poly_mask([[(a, b), (c_, b), (c_, e), (a, e)] for a, b, c_, e in walls])
        over(img, wm, "#0E3A1C", 0.95)
        em = line_mask([[(a, b), (c_, b), (c_, e), (a, e), (a, b)] for a, b, c_, e in walls], 4)
        neon(img, em, green, core=0.4, glows=((3, 0.7), (12, 0.4)))
        for gx, gy, a, c_ in ((700, 640, 1.9, "#FF3B30"), (420, 1980, -0.4, "#FFC93A"), (1220, 1420, 3.4, "#FF3B30"), (640, 1450, 0.2, "#FFC93A")):
            L, sp = 420, 0.42
            cone = poly_mask([[(gx, gy), (gx + math.cos(a - sp) * L, gy + math.sin(a - sp) * L), (gx + math.cos(a) * L * 1.06, gy + math.sin(a) * L * 1.06), (gx + math.cos(a + sp) * L, gy + math.sin(a + sp) * L)]])
            img += cone[..., None] * C(c_) * 0.22
            em2 = line_mask([[(gx + math.cos(a - sp) * L, gy + math.sin(a - sp) * L), (gx, gy), (gx + math.cos(a + sp) * L, gy + math.sin(a + sp) * L)]], 3)
            neon(img, em2, c_, core=0.3, glows=((4, 0.5),), k=0.7)
            circ(img, gx, gy, 20, c_)
            glow(img, gx, gy, 40, C(c_), 0.8, "exp")
        circ(img, cx, cy + 300, 22, "#FFFFFF")
        glow(img, cx, cy + 300, 50, C("#FFFFFF"), 0.6, "exp")
        for rad in (300, 600, 900):
            ring(img, cx, cy + 300, rad, 2.5, dim, 0.8)

        def frame(d, ss):
            g = rgb(green)
            for (x, y, sx, sy) in ((50, 120, 1, 1), (1390, 120, -1, 1), (50, 2480, 1, -1), (1390, 2480, -1, -1)):
                d.line(S(ss, [(x, y + sy * 120), (x, y), (x + sx * 120, y)]), fill=g, width=int(ss * 8))
            for k in range(14):
                d.rectangle([(80 + k * 46) * ss, 60 * ss, (110 + k * 46) * ss, 84 * ss], fill=g if k < 10 else rgb(green, 60))
        fl = rgba_layer(frame)
        add(img, fl)
        img += blur(fl[..., :3] * fl[..., 3:4], 8) * 0.6
    scanlines(img, 5, 0.35)
    WL.vignette(img, 0.55)
    return img, 2.2, 0.35


# ---- survival-case: inventory with a heart monitor, and a typewriter save room ---------------------------------------
def _herb(d, ss, x, y, s, leaf):
    for a in (-0.9, 0.0, 0.9):
        tip = (x + math.sin(a) * 70 * s, y - math.cos(a) * 70 * s)
        mid = (x + math.sin(a) * 36 * s, y - math.cos(a) * 36 * s)
        nx, ny = math.cos(a) * 20 * s, math.sin(a) * 20 * s
        d.polygon(S(ss, [(x, y), (mid[0] + nx, mid[1] + ny), tip, (mid[0] - nx, mid[1] - ny)]), fill=leaf)
    d.line(S(ss, [(x, y), (x, y + 36 * s)]), fill=rgb("#4A6A2A"), width=int(ss * 6 * s))
    d.polygon(S(ss, [(x - 34 * s, y + 30 * s), (x + 34 * s, y + 30 * s), (x + 26 * s, y + 72 * s), (x - 26 * s, y + 72 * s)]), fill=rgb("#8A5A34"))


def _ecg(x0, x1, base, period=420, amp=1.0):
    pts = []
    for x in range(int(x0), int(x1), 4):
        ph = ((x - x0) % period) / period
        y = base
        if 0.30 < ph < 0.36:
            y -= 40 * amp * math.sin((ph - 0.30) / 0.06 * math.pi)
        elif 0.42 < ph < 0.45:
            y += 30 * amp * (ph - 0.42) / 0.03
        elif 0.45 <= ph < 0.49:
            y = base + 30 * amp - 300 * amp * math.sin((ph - 0.45) / 0.04 * math.pi)
        elif 0.49 <= ph < 0.52:
            y = base + 50 * amp * math.sin((ph - 0.49) / 0.03 * math.pi)
        elif 0.62 < ph < 0.74:
            y -= 55 * amp * math.sin((ph - 0.62) / 0.12 * math.pi)
        pts.append((x, y))
    return pts


@gen("survival")
def g_survival(seed, mode):
    if mode == "inventory":
        img = vgrad([(0, "#121315"), (1, "#08090A")])
        img *= (0.85 + 0.3 * fbm(seed, 6, 5))[..., None]
        mx0, my0, mx1, my1 = 90, 220, 1350, 900
        over(img, poly_mask([[(mx0, my0), (mx1, my0), (mx1, my1), (mx0, my1)]]), "#020503")
        gr = ((((XX - mx0) % 60) < 2) | (((YY - my0) % 60) < 2)) & (XX > mx0) & (XX < mx1) & (YY > my0) & (YY < my1)
        img += gr.astype(np.float32)[..., None] * C("#0E3A18") * 0.7
        pts = _ecg(mx0 + 20, mx1 - 20, (my0 + my1) / 2 + 40)
        trace = line_mask([pts], 5)
        fade = np.clip((XX - mx0) / (mx1 - mx0), 0, 1) ** 1.4
        neon(img, trace * (0.25 + 0.75 * fade), "#4CFF6A", core=0.5, glows=((3, 1.0), (14, 0.7), (40, 0.4)))
        glow(img, pts[-1][0], pts[-1][1], 26, C("#B8FFC4"), 1.0, "gauss")

        def frame(d, ss):
            d.rectangle([mx0 * ss, my0 * ss, mx1 * ss, my1 * ss], outline=rgb("#7A7F86"), width=int(ss * 6))
            d.rectangle([(mx0 - 16) * ss, (my0 - 16) * ss, (mx1 + 16) * ss, (my1 + 16) * ss], outline=rgb("#2E3136"), width=int(ss * 10))
            d.rectangle([mx0 * ss, (my1 + 30) * ss, (mx0 + 420) * ss, (my1 + 80) * ss], fill=rgb("#4CFF6A", 230))
            for k in range(4):
                for j in range(2):
                    x0 = 150 + j * 590
                    y0 = 1080 + k * 330
                    d.rectangle([x0 * ss, y0 * ss, (x0 + 550) * ss, (y0 + 290) * ss], fill=rgb("#1C1E22"), outline=rgb("#6A6F76"), width=int(ss * 5))
                    d.rectangle([(x0 + 10) * ss, (y0 + 10) * ss, (x0 + 540) * ss, (y0 + 280) * ss], outline=rgb("#2A2D32"), width=int(ss * 3))
            _herb(d, ss, 425, 1180, 1.5, rgb("#3FA84A"))
            _herb(d, ss, 1015, 1180, 1.5, rgb("#C8322E"))
            x, y = 425, 1555
            d.ellipse([(x - 110) * ss, (y - 50) * ss, (x - 10) * ss, (y + 50) * ss], outline=rgb("#C9CDD2"), width=int(ss * 16))
            d.rectangle([(x - 14) * ss, (y - 10) * ss, (x + 150) * ss, (y + 10) * ss], fill=rgb("#C9CDD2"))
            for k in range(3):
                d.rectangle([(x + 70 + k * 30) * ss, (y + 10) * ss, (x + 84 + k * 30) * ss, (y + 38 + (k % 2) * 12) * ss], fill=rgb("#C9CDD2"))
            x, y = 1015, 1555
            d.ellipse([(x - 90) * ss, (y - 90) * ss, (x + 90) * ss, (y + 90) * ss], fill=rgb("#2A2A2E"), outline=rgb("#A8ACB4"), width=int(ss * 10))
            d.ellipse([(x - 30) * ss, (y - 30) * ss, (x + 30) * ss, (y + 30) * ss], fill=rgb("#A8ACB4"))
            d.arc([(x - 60) * ss, (y - 60) * ss, (x + 60) * ss, (y + 60) * ss], 200, 330, fill=rgb("#1A1A1C"), width=int(ss * 10))
            x, y = 425, 1880
            d.rectangle([(x - 150) * ss, (y - 60) * ss, (x + 150) * ss, (y + 70) * ss], fill=rgb("#4A5A30"))
            d.rectangle([(x - 150) * ss, (y - 60) * ss, (x + 150) * ss, (y - 20) * ss], fill=rgb("#5E703C"))
            d.rectangle([(x - 60) * ss, y * ss, (x + 60) * ss, (y + 40) * ss], fill=rgb("#D8C890"))
            x, y = 1015, 1880
            d.rectangle([(x - 50) * ss, (y - 90) * ss, (x + 50) * ss, (y + 100) * ss], fill=rgb("#D8D8DC"))
            d.rectangle([(x - 50) * ss, (y - 30) * ss, (x + 50) * ss, (y + 40) * ss], fill=rgb("#2E7A3A"))
            d.rectangle([(x - 16) * ss, (y - 120) * ss, (x + 16) * ss, (y - 90) * ss], fill=rgb("#8A8E96"))
            d.rectangle([150 * ss, 2070 * ss, 700 * ss, 2360 * ss], outline=rgb("#E8D27A"), width=int(ss * 8))
        put(img, rgba_layer(frame))
        WL.vignette(img, 0.4)
        return img, 1.6, 0.35
    # save room
    img = vgrad([(0, "#0E1410"), (0.62, "#1A2218"), (0.621, "#2A1C12"), (1, "#120C08")])
    pat = ((np.sin(XX / 46.0) * np.sin(YY / 46.0) > 0.35) & (YY < 1590)).astype(np.float32)
    img += pat[..., None] * C("#24301E") * 0.35
    over(img, poly_mask([[(0, 1480), (W, 1480), (W, 1590), (0, 1590)]]), "#2A1A10")
    for x in range(0, W, 180):
        over(img, poly_mask([[(x, 1480), (x + 6, 1480), (x + 6, 1590), (x, 1590)]]), "#140C06", 0.8)
    glow(img, 560, 1200, 700, C("#FFC870"), 0.32, "exp")

    def room(d, ss):
        d.rectangle([80 * ss, 1690 * ss, 1080 * ss, 1760 * ss], fill=rgb("#4A2E18"))
        d.rectangle([110 * ss, 1760 * ss, 160 * ss, 2400 * ss], fill=rgb("#3A2412"))
        d.rectangle([1000 * ss, 1760 * ss, 1050 * ss, 2400 * ss], fill=rgb("#3A2412"))
        d.rectangle([820 * ss, 1240 * ss, 836 * ss, 1690 * ss], fill=rgb("#2A2218"))
        d.polygon(S(ss, [(700, 1260), (960, 1260), (900, 1120), (760, 1120)]), fill=rgb("#3A5A2A"))
        d.ellipse([760 * ss, 1660 * ss, 900 * ss, 1700 * ss], fill=rgb("#2A2218"))
        d.polygon(S(ss, [(260, 1690), (700, 1690), (660, 1530), (300, 1530)]), fill=rgb("#1C1E1C"))
        d.rectangle([250 * ss, 1480 * ss, 710 * ss, 1532 * ss], fill=rgb("#2A2C2A"))
        d.ellipse([220 * ss, 1478 * ss, 270 * ss, 1534 * ss], fill=rgb("#3A3C3A"))
        d.ellipse([690 * ss, 1478 * ss, 740 * ss, 1534 * ss], fill=rgb("#3A3C3A"))
        d.polygon(S(ss, [(330, 1480), (630, 1480), (640, 1300), (320, 1300)]), fill=rgb("#E8E0C8"))
        for k in range(6):
            d.rectangle([350 * ss, (1330 + k * 24) * ss, (350 + (240, 260, 180, 250, 120, 210)[k]) * ss, (1338 + k * 24) * ss], fill=rgb("#3A3428"))
        for row in range(3):
            for k in range(9 - row):
                x = 320 + row * 22 + k * 40
                y = 1560 + row * 38
                d.ellipse([x * ss, y * ss, (x + 26) * ss, (y + 26) * ss], fill=rgb("#D8D2C0"), outline=rgb("#0A0A0A"), width=int(ss * 3))
        for x in (760, 880):
            d.ellipse([x * ss, 1640 * ss, (x + 70) * ss, 1690 * ss], fill=rgb("#1A1A1C"), outline=rgb("#8A8E96"), width=int(ss * 4))
        d.rectangle([1120 * ss, 1830 * ss, 1420 * ss, 2120 * ss], fill=rgb("#5A3A1E"))
        d.rectangle([1110 * ss, 1780 * ss, 1430 * ss, 1860 * ss], fill=rgb("#6A4626"))
        for x in (1150, 1390):
            d.rectangle([(x - 10) * ss, 1780 * ss, (x + 10) * ss, 2120 * ss], fill=rgb("#8A7A50"))
        d.rectangle([1250 * ss, 1840 * ss, 1290 * ss, 1890 * ss], fill=rgb("#C8B070"))
    rl = rgba_layer(room)
    WL.shadow_under(img, rl[..., 3], 30, 40, 40, 0.5)
    put(img, rl)
    light = np.exp(-(((XX - 560) / 520) ** 2 + ((YY - 1560) / 420) ** 2))
    img *= (0.42 + 0.9 * light)[..., None]
    img += light[..., None] * C("#FFB050") * 0.08
    WL.vignette(img, 0.5)
    return img, 2.0, 0.4


# ---- voxel-world: a blocky sandbox sunrise and an ore cave -----------------------------------------------------------
def _block_tex(r, base, var=18):
    return np.clip(np.array(base, np.float32)[None, None, :] + r.integers(-var, var + 1, (8, 8, 1)).astype(np.float32), 0, 255)


def _grass_tex(r):
    t = _block_tex(r, (134, 96, 67), 16)
    g = _block_tex(r, (95, 159, 53), 20)
    t[:2] = g[:2]
    for x in range(8):
        if r.random() < 0.5:
            t[2, x] = g[2, x]
    return t


@gen("voxel")
def g_voxel(seed, mode):
    r = np.random.default_rng(seed)
    f, B = 8, 8
    w, h = W // f, H // f + 1
    cw, ch = w // B + 1, h // B + 1
    canvas = np.zeros((ch * B, cw * B, 3), np.float32)

    def block(bx, by, tex):
        if 0 <= bx < cw and 0 <= by < ch:
            canvas[by * B:(by + 1) * B, bx * B:(bx + 1) * B] = tex

    if mode == "sunrise":
        for y in range(ch * B):
            band = min(1.0, int(y / (ch * B * 0.62) * 12) / 12)
            c0, c1 = np.array((88, 140, 236), np.float32), np.array((250, 186, 140), np.float32)
            canvas[y] = c0 + (c1 - c0) * band
        canvas[28:44, 120:136] = (255, 232, 150)
        canvas[30:42, 122:134] = (255, 246, 196)
        for (cx, cy, n) in ((10, 20, 5), (64, 34, 7), (140, 14, 4)):
            for k in range(n):
                canvas[cy:cy + 5, cx + k * 4:cx + k * 4 + 4] = (250, 250, 255)
            canvas[cy - 3:cy, cx + 4:cx + n * 4 - 4] = (250, 250, 255)
            canvas[cy + 5:cy + 6, cx:cx + n * 4] = (214, 222, 240)
        hgt = [int(round(22 + 3 * math.sin(bx * 0.55 + 1) + 2 * math.sin(bx * 1.3) + (3 if 8 < bx < 13 else 0))) for bx in range(cw)]
        water = 26
        for bx in range(cw):
            top = hgt[bx]
            for by in range(top, ch):
                if by == top:
                    block(bx, by, _grass_tex(r))
                elif by < top + 3:
                    block(bx, by, _block_tex(r, (134, 96, 67), 16))
                else:
                    tex = _block_tex(r, (125, 125, 125), 14)
                    if r.random() < 0.06:
                        tex[2:6, 2:6] = (40, 40, 42)
                    if r.random() < 0.025:
                        tex[2:5, 3:6] = (92, 219, 213)
                    block(bx, by, tex)
            for by in range(water, top):
                block(bx, by, _block_tex(r, (56, 96, 210), 8))
        for tx in (3, 15, 19):
            top = hgt[tx]
            for k in range(1, 5):
                block(tx, top - k, _block_tex(r, (104, 82, 50), 10))
            for dx in range(-2, 3):
                for dy in range(5, 8):
                    if abs(dx) == 2 and dy == 7:
                        continue
                    block(tx + dx, top - dy, _block_tex(r, (58, 122, 38), 22))
            block(tx, top - 8, _block_tex(r, (58, 122, 38), 22))
        img = pixelate(canvas[:h, :w] / 255.0, f)
        glow(img, 1024, 288, 300, C("#FFC870"), 0.35, "exp")
        return img, 0.6, 0.15
    # ore cave
    n = np.asarray(Image.fromarray((np.random.default_rng(seed).random((8, 5)) * 255).astype(np.uint8), "L").resize((cw, ch), Image.BICUBIC), np.float32) / 255
    yy, xx = np.mgrid[0:ch, 0:cw]
    cave = (n + 0.55 * (1 - np.abs(xx - cw / 2) / (cw / 2)) - 0.25 * (np.abs(yy - ch * 0.55) / (ch / 2))) > 0.72
    lava_y = int(ch * 0.8)
    ores = [((40, 40, 42), 0.06), ((92, 219, 213), 0.025), ((252, 238, 75), 0.025), ((200, 30, 30), 0.035), ((70, 90, 200), 0.02)]
    for by in range(ch):
        for bx in range(cw):
            if cave[by, bx]:
                if by >= lava_y:
                    t = _block_tex(r, (232, 110, 20), 30)
                    t[r.random((8, 8)) < 0.2] = (255, 210, 80)
                    block(bx, by, t)
                else:
                    block(bx, by, _block_tex(r, (22, 20, 26), 6))
                continue
            tex = _block_tex(r, (118, 118, 122), 14)
            v, acc = r.random(), 0
            for oc, p in ores:
                acc += p
                if v < acc:
                    for _ in range(5):
                        ox, oy = int(r.integers(1, 6)), int(r.integers(1, 6))
                        tex[oy:oy + 2, ox:ox + 2] = oc
                    break
            block(bx, by, tex)
    img = pixelate(canvas[:h, :w] / 255.0, f)
    big = np.repeat(np.repeat(cave.astype(np.float32), B * f, 0), B * f, 1)[:H, :W]
    big = np.pad(big, ((0, max(0, H - big.shape[0])), (0, max(0, W - big.shape[1]))))
    near = blur(big, 90)
    img *= (0.25 + 0.95 * np.clip(near * 1.6, 0, 1))[..., None]
    img += blur((YY > lava_y * B * f).astype(np.float32) * big, 160)[..., None] * C("#FF7A1A") * 0.7
    torches = []
    for by in range(4, lava_y - 2, 6):
        row = np.nonzero(cave[by])[0]
        if row.size:
            torches.append((row[0], by))
            torches.append((row[-1], by + 3))
    for bx, by in torches[:6]:
        x, y = (bx * B + 4) * f, (by * B + 2) * f
        over(img, poly_mask([[(x - 8, y), (x + 8, y), (x + 8, y + 70), (x - 8, y + 70)]]), "#6A4A2A")
        over(img, poly_mask([[(x - 10, y - 24), (x + 10, y - 24), (x + 10, y), (x - 10, y)]]), "#FFD24A")
        glow(img, x, y - 10, 160, C("#FFB040"), 0.6, "exp")
    WL._embers(img, seed + 4, 80, (0, int(H * 0.55), W, H), size=(3, 6))
    return img, 0.8, 0.25


# ---- kart-cup: the item box over a sunny circuit, and a rainbow road through space ----------------------------------
def _hue_ramp(t):
    return ramp(np.mod(t, 1.0), [(0, "#FF4A5A"), (0.17, "#FFA23A"), (0.33, "#FFE74A"), (0.5, "#4ADB6A"), (0.67, "#3AB8FF"), (0.83, "#9A6AFF"), (1, "#FF4A5A")])


def _sparkle(img, x, y, sz, color="#FFFFFF", k=0.95):
    over(img, poly_mask([[(x, y - sz), (x + sz * 0.25, y - sz * 0.25), (x + sz, y), (x + sz * 0.25, y + sz * 0.25), (x, y + sz), (x - sz * 0.25, y + sz * 0.25), (x - sz, y), (x - sz * 0.25, y - sz * 0.25)]]), color, k)


@gen("kart")
def g_kart(seed, mode):
    r = np.random.default_rng(seed)
    if mode == "itembox":
        img = vgrad([(0, "#3A9CFF"), (0.5, "#8ED4FF"), (0.62, "#DDF4FF")])
        for (cx, cy, s_) in ((260, 420, 1.0), (1100, 300, 0.8), (900, 760, 0.6)):
            for k in range(5):
                circ(img, cx + (k - 2) * 90 * s_, cy - (60 if k in (1, 3) else (100 if k == 2 else 0)) * s_, 110 * s_, "#FFFFFF")
            over(img, poly_mask([[(cx - 300 * s_, cy), (cx + 300 * s_, cy), (cx + 300 * s_, cy + 90 * s_), (cx - 300 * s_, cy + 90 * s_)]]), "#FFFFFF")
        for k, (y, amp, c0, c1) in enumerate(((1450, 160, "#6ACB4A", "#4AAA3A"), (1600, 120, "#4AB83A", "#3A9A2E"))):
            WL.ridge(img, WL.profile(seed + k, y, amp, 1.3, 3), c0, c1)

        def track(d, ss):
            pts_l = [(560, 1600), (380, 1800), (220, 2100), (60, 2560)]
            pts_r = [(880, 1600), (1100, 1800), (1300, 2100), (1440, 2560)]
            d.polygon(S(ss, pts_l + pts_r[::-1]), fill=rgb("#6A6E78"))
            for pts, s_ in ((pts_l, -1), (pts_r, 1)):
                for i in range(len(pts) - 1):
                    (x0, y0), (x1, y1) = pts[i], pts[i + 1]
                    for k in range(8):
                        a, b = k / 8, (k + 1) / 8
                        p0 = (x0 + (x1 - x0) * a, y0 + (y1 - y0) * a)
                        p1 = (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)
                        wd = 14 + (p0[1] - 1600) * 0.06
                        d.polygon(S(ss, [p0, p1, (p1[0] + s_ * wd, p1[1]), (p0[0] + s_ * wd, p0[1])]), fill=rgb("#F23A3A") if (k + i) % 2 else rgb("#FFFFFF"))
            for k in range(10):
                t = k / 10
                y = 1620 + (t ** 1.6) * 940
                d.rectangle([(716 - 3 - t * 10) * ss, y * ss, (724 + 3 + t * 10) * ss, (y + 30 + t * 60) * ss], fill=rgb("#FFFFFF", 200))
            sq = 44
            for j in range(2):
                for k in range(40):
                    x = 150 + k * sq
                    if x + sq > 1290:
                        break
                    d.rectangle([x * ss, (2300 + j * sq) * ss, (x + sq) * ss, (2300 + (j + 1) * sq) * ss], fill=rgb("#111111") if (k + j) % 2 else rgb("#FFFFFF"))
        put(img, rgba_layer(track))
        for k, (x, y) in enumerate(((180, 1250), (1280, 1180), (1180, 1500))):
            c_ = ["#FF4A5A", "#3AB8FF", "#FFE74A"][k]
            over(img, line_mask([[(x, y + 74), (x - 10, y + 180), (x + 6, y + 280)]], 3), "#FFFFFF", 0.8)
            over(img, draw_mask(lambda d, ss, x=x, y=y: d.ellipse([(x - 60) * ss, (y - 74) * ss, (x + 60) * ss, (y + 74) * ss], fill=255)), c_)
            glow(img, x - 20, y - 30, 22, C("#FFFFFF"), 0.6, "gauss")
        cx, cy, s_ = 720, 980, 300
        top = [(cx, cy - s_), (cx + s_ * 0.87, cy - s_ * 0.5), (cx, cy), (cx - s_ * 0.87, cy - s_ * 0.5)]
        left = [(cx - s_ * 0.87, cy - s_ * 0.5), (cx, cy), (cx, cy + s_), (cx - s_ * 0.87, cy + s_ * 0.5)]
        right = [(cx, cy), (cx + s_ * 0.87, cy - s_ * 0.5), (cx + s_ * 0.87, cy + s_ * 0.5), (cx, cy + s_)]
        hue = _hue_ramp((XX + YY * 0.6) / 1400.0 + 0.1)
        glow(img, cx, cy, 380, C("#FFFFFF"), 0.35, "exp")
        for pts, k in ((left, 0.78), (right, 0.62), (top, 0.95)):
            WL.comp(img, poly_mask([pts]), hue * k + (1 - k) * 0.25, 0.8)
        em = line_mask([[top[0], top[1], right[2], right[3], left[3], top[3], top[0]], [top[3], top[2], top[1]], [top[2], right[3]]], 10)
        over(img, em, "#FFFFFF", 0.95)
        img += blur(em, 14)[..., None] * 0.4
        put(img, rgba_layer(lambda d, ss: d.text((cx * ss, (cy + 30) * ss), "?", font=font("rubik_variable.ttf", 330 * ss, "Black"), fill=(255, 255, 255, 255), anchor="mm", stroke_width=int(12 * ss), stroke_fill=(30, 30, 60, 255))))
        for k in range(14):
            a = k * 2 * math.pi / 14
            _sparkle(img, cx + math.cos(a) * 470, cy + math.sin(a) * 430, 26 + 14 * (k % 3))

        def badge(d, ss):
            d.text((1060 * ss, 2110 * ss), "1", font=font("rubik_variable.ttf", 380 * ss, "Black"), fill=(255, 214, 40, 255), anchor="mm", stroke_width=int(20 * ss), stroke_fill=(30, 30, 60, 255))
            d.text((1225 * ss, 2005 * ss), "st", font=font("rubik_variable.ttf", 120 * ss, "Black"), fill=(255, 214, 40, 255), anchor="mm", stroke_width=int(12 * ss), stroke_fill=(30, 30, 60, 255))
        put(img, rgba_layer(badge))
        return img, 1.0, 0.15
    # rainbow road through space
    img = vgrad([(0, "#05031A"), (0.6, "#120A3A"), (1, "#03020E")])
    neb = fbm(seed, 2.0, 5)
    img += ramp(neb, [(0, "#000000"), (0.6, "#1A0A40"), (1, "#5A1A80")]) * 0.5
    stars(img, seed + 1, 2600, 0, H, (0.2, 1.0), 0.8, big=14)
    circ(img, 1160, 420, 220, "#2A5AD0")
    glow(img, 1160, 420, 260, C("#5A9CFF"), 0.25, "exp")
    for k in range(5):
        ring(img, 1160, 420 - 120 + k * 60, 0, 0, "#000000", 0)
    band = poly_mask([[(940, 360), (1380, 330), (1380, 380), (940, 410)]]) * (np.sqrt((XX - 1160) ** 2 + (YY - 420) ** 2) < 220)
    over(img, band, "#7AC8FF", 0.6)
    t = np.linspace(0, 1, 400)
    cxs = 720 + 520 * np.sin(t * 5.2 + 0.6) * (1 - t * 0.55)
    cys = 2700 - t ** 0.8 * 2100
    wds = 760 * (1 - t) ** 1.25 + 40
    road = np.zeros((H, W), np.float32)
    u = np.zeros((H, W), np.float32)
    lights = []
    for i in range(len(t) - 1, -1, -1):
        x, y, wd = cxs[i], cys[i], wds[i]
        x0, x1 = int(max(0, x - wd / 2)), int(min(W, x + wd / 2))
        y0, y1 = int(max(0, y - 4 - wd * 0.02)), int(min(H, y + 4 + wd * 0.02))
        if x1 > x0 and y1 > y0:
            road[y0:y1, x0:x1] = 1
            u[y0:y1, x0:x1] = (np.arange(x0, x1) - (x - wd / 2)) / wd
        if i % 14 == 0:
            lights += [(x - wd / 2, y, wd), (x + wd / 2, y, wd)]
    stripes = _hue_ramp(np.clip(u, 0, 0.999)) * (0.8 + 0.2 * (np.abs(((u * 7) % 1) - 0.5) < 0.42))[..., None]
    WL.comp(img, road, stripes)
    img += blur(road, 30)[..., None] * C("#FFFFFF") * 0.06
    for x, y, wd in lights:
        rad = max(3, wd * 0.022)
        circ(img, x, y, rad, "#FFFFFF")
        glow(img, x, y, rad * 3, C("#FFE6A0"), 0.6, "exp")
    for k in range(4):
        x0, y0 = r.uniform(100, 1300), r.uniform(100, 900)
        neon(img, line_mask([[(x0, y0), (x0 - 220, y0 + 120)]], 3), "#FFFFFF", core=0.6, glows=((4, 0.6),), k=0.6)
    return img, 1.2, 0.25


@gen("dirt")
def g_dirt(seed, mode):
    """The dirt-block tile wall behind a blocky sandbox game's option menus (theme background only)."""
    r = np.random.default_rng(seed)
    f, B = 8, 8
    w, h = W // f, H // f + 1
    cw, ch = w // B + 1, h // B + 1
    canvas = np.zeros((ch * B, cw * B, 3), np.float32)
    for by in range(ch):
        for bx in range(cw):
            canvas[by * B:(by + 1) * B, bx * B:(bx + 1) * B] = _block_tex(r, (120, 86, 60), 18)
    img = pixelate(canvas[:h, :w] / 255.0, f) * 0.42
    return img, 0.4, 0.2


# ====================================================================================================== catalog data
KITS = ["red-visor", "lcd-pocket", "pinball-dmd", "pursuit-heat", "open-city", "command-window", "codec-ops", "survival-case", "voxel-world", "kart-cup"]

# id, kit, generator, mode, category, pro, featured, dim
WALLS = [
    ("red-visor-wire-horizon", "red-visor", "redvisor", "horizon", "retro", False, False, 0.12),
    ("red-visor-depth-test", "red-visor", "redvisor", "depth", "gaming", True, False, 0.12),
    ("lcd-pocket-juggler", "lcd-pocket", "lcdpocket", "juggle", "retro", False, False, 0.2),
    ("lcd-pocket-clamshell", "lcd-pocket", "lcdpocket", "dual", "retro", True, False, 0.15),
    ("pinball-dmd-jackpot", "pinball-dmd", "pinball", "dmd", "retro", False, False, 0.15),
    ("pinball-dmd-playfield", "pinball-dmd", "pinball", "field", "gaming", True, False, 0.15),
    ("pursuit-heat-chase", "pursuit-heat", "pursuit", "chase", "urban", True, False, 0.15),
    ("pursuit-heat-car-select", "pursuit-heat", "pursuit", "select", "gaming", False, False, 0.15),
    ("open-city-pause-map", "open-city", "opencity", "map", "gaming", False, False, 0.15),
    ("open-city-radio-wheel", "open-city", "opencity", "radio", "urban", True, False, 0.12),
    ("command-window-battle", "command-window", "command", "battle", "retro", False, False, 0.15),
    ("command-window-crystal", "command-window", "command", "crystal", "gaming", True, False, 0.12),
    ("codec-ops-call", "codec-ops", "codec", "call", "gaming", False, False, 0.15),
    ("codec-ops-radar", "codec-ops", "codec", "radar", "gaming", True, False, 0.15),
    ("survival-case-inventory", "survival-case", "survival", "inventory", "gaming", False, False, 0.15),
    ("survival-case-save-room", "survival-case", "survival", "saveroom", "gaming", True, False, 0.12),
    ("voxel-world-sunrise", "voxel-world", "voxel", "sunrise", "landscapes", False, False, 0.15),
    ("voxel-world-ore-cave", "voxel-world", "voxel", "cave", "gaming", True, False, 0.15),
    ("kart-cup-item-box", "kart-cup", "kart", "itembox", "gaming", False, False, 0.2),
    ("kart-cup-star-ribbon", "kart-cup", "kart", "rainbow", "space", True, False, 0.12),
]
WALL_BY_ID = {w_[0]: w_ for w_ in WALLS}


def T(c):
    """Theme spec helper: compact colour table -> theme colors dict."""
    keys = ["primary", "onPrimary", "secondary", "tertiary", "background", "surface", "surfaceVariant", "onBackground", "onSurface", "onSurfaceVariant", "outline", "error"]
    return dict(zip(keys, c))


THEMES = [
    dict(id="red-visor", kit="red-visor", pro=False, dark=True, bg=("redvisor", "horizon"),
         colors=T(["#FF2B2B", "#000000", "#B3140F", "#FF6E60", "#000000", "#0F0303", "#240707", "#FF6A5E", "#FF7466", "#E85A4E", "#7A1A14", "#FFB4A8"]),
         accents=["#FF2B2B", "#FF6E60", "#B3140F"], shape={"style": "square"},
         typography={"font": "spacemono", "titleCase": "upper", "letterSpacing": 2},
         effects={"style": "standard"},
         components={"card": "blueprint", "button": "outline", "chip": "square", "switch": "checkbox", "header": "underline"},
         borders={"width": 1}, icons={"container": "square"},
         background={"dim": 0.55, "motion": {"type": "synthgrid", "speed": 0.6, "density": 0.55, "intensity": 0.75}}),
    dict(id="lcd-pocket", kit="lcd-pocket", pro=False, dark=False, bg=("lcdpocket", "juggle"),
         colors=T(["#B8322A", "#FFFFFF", "#2E5A9C", "#8C6A22", "#E6DCC0", "#CDD3B8", "#BAC2A2", "#2A2316", "#171A10", "#2F3524", "#857A58", "#9C1C1C"]),
         accents=["#B8322A", "#2E5A9C", "#8C6A22"], shape={"style": "rounded", "scale": 0.5},
         typography={"font": "spacemono", "titleCase": "upper", "letterSpacing": 1},
         effects={"style": "s60"},
         components={"card": "inset", "button": "raised3d", "chip": "square", "switch": "led", "header": "solid"},
         borders={"width": 1.5}, icons={"container": "circle"},
         background={"dim": 0.55, "pattern": "diagonal"}),
    dict(id="pinball-dmd", kit="pinball-dmd", pro=False, dark=True, bg=("pinball", "dmd"),
         colors=T(["#FF8A1A", "#120600", "#FFD27A", "#FF5A1F", "#060200", "#140A02", "#2A1606", "#FFA54A", "#FFAE5A", "#F09038", "#6A3A0C", "#FF6A5A"]),
         accents=["#FF8A1A", "#FFD27A", "#FF5A1F"], shape={"style": "rounded", "scale": 0.6},
         typography={"font": "pixel", "titleCase": "upper", "letterSpacing": 1},
         effects={"style": "osd", "decor": "neon"},
         components={"card": "outlined", "button": "glow", "chip": "pill", "switch": "track", "header": "outlined"},
         borders={"width": 1.5}, icons={"container": "circle"},
         background={"dim": 0.6, "pattern": "dots", "motion": {"type": "embers", "speed": 0.7, "density": 0.3, "intensity": 0.45}}),
    dict(id="pinball-dmd-pro", kit="pinball-dmd", pro=True, dark=True, bg=("pinball", "field"),
         colors=T(["#FFD21A", "#1A1200", "#FF2E63", "#29C5F6", "#0D0A24", "#17123A", "#241C52", "#F4F0FF", "#F4F0FF", "#C9C0F0", "#4A3E8A", "#FF6A80"]),
         accents=["#FFD21A", "#FF2E63", "#29C5F6"], shape={"style": "rounded", "scale": 1.3},
         typography={"font": "oswald", "titleCase": "upper", "letterSpacing": 1},
         effects={"style": "aero"},
         components={"card": "ticket", "button": "gel", "chip": "pill", "switch": "track", "header": "gradient"},
         borders={"accentEdge": "top"}, icons={"container": "circle"},
         background={"dim": 0.45, "motion": {"type": "bokeh", "speed": 1.2, "density": 0.6, "intensity": 0.8}}),
    dict(id="pursuit-heat", kit="pursuit-heat", pro=False, dark=True, bg=("pursuit", "chase"),
         colors=T(["#F2A516", "#15140C", "#2F7DF6", "#F23A2E", "#13150E", "#1E2117", "#2D3123", "#EEE8D2", "#F0EAD4", "#C9C3A9", "#5C604A", "#FF7062"]),
         accents=["#F2A516", "#2F7DF6", "#F23A2E"], shape={"style": "cutDiagonal", "scale": 1.0},
         typography={"font": "oswald", "titleCase": "upper", "letterSpacing": 1.5},
         effects={"style": "metro"},
         components={"card": "gradient", "button": "filled", "chip": "tag", "switch": "track", "header": "solid"},
         borders={"accentEdge": "left"}, icons={"container": "square"},
         background={"dim": 0.5, "motion": {"type": "bokeh", "speed": 1.6, "density": 0.5, "intensity": 0.6}}),
    dict(id="pursuit-heat-pro", kit="pursuit-heat", pro=True, dark=True, bg=("pursuit", "select"),
         colors=T(["#22D3EE", "#04161A", "#F2A516", "#E8ECF2", "#0B0C0E", "#15171B", "#23262C", "#ECEFF3", "#ECEFF3", "#B4BAC4", "#3C424C", "#FF6B6B"]),
         accents=["#22D3EE", "#F2A516", "#E8ECF2"], shape={"style": "cut", "scale": 0.8},
         typography={"font": "exo2", "titleCase": "upper", "letterSpacing": 1},
         effects={"style": "neon"},
         components={"card": "elevated", "button": "glow", "chip": "square", "switch": "led", "header": "glass"},
         borders={"accentEdge": "bottom"}, icons={"container": "squircle"},
         background={"dim": 0.45, "motion": {"type": "embers", "speed": 1.4, "density": 0.35, "intensity": 0.55}}),
    dict(id="open-city", kit="open-city", pro=False, dark=True, bg=("opencity", "map"),
         colors=T(["#FFFFFF", "#0B0D11", "#6CC04A", "#A35BFF", "#0B0D11", "#13161B", "#1F242B", "#F2F4F6", "#F2F4F6", "#B5BCC5", "#3B424C", "#E5484D"]),
         accents=["#6CC04A", "#A35BFF", "#F2C230"], shape={"style": "square"},
         typography={"font": "oswald", "titleCase": "upper", "letterSpacing": 0.8},
         effects={"style": "standard"},
         components={"card": "flat", "button": "filled", "chip": "square", "switch": "checkbox", "header": "large-title"},
         borders={"width": 0}, icons={"container": "square"},
         background={"dim": 0.55, "pattern": "grid"}),
    dict(id="open-city-pro", kit="open-city", pro=True, dark=True, bg=("opencity", "radio"),
         colors=T(["#FF9A3C", "#1C0D14", "#3DD6C6", "#FF4F8B", "#160A12", "#22111C", "#331A2A", "#FFEEDD", "#FFEEDD", "#E0C0B8", "#5A3448", "#FF6A6A"]),
         accents=["#FF9A3C", "#FF4F8B", "#3DD6C6"], shape={"style": "rounded", "scale": 1.6},
         typography={"font": "rubik"},
         effects={"style": "aero"},
         components={"card": "gradient", "button": "glow", "chip": "pill", "switch": "track", "header": "gradient"},
         icons={"container": "circle"},
         background={"dim": 0.45, "motion": {"type": "aurora", "speed": 0.5, "density": 0.6, "intensity": 0.6}}),
    dict(id="command-window", kit="command-window", pro=False, dark=True, bg=("command", "battle"),
         colors=T(["#E9ECFF", "#16206E", "#F4D35E", "#6FD3FF", "#070B2A", "#1E2C8E", "#2A3AA6", "#FFFFFF", "#FFFFFF", "#DDE2FF", "#C9CFEA", "#FF8A8A"]),
         accents=["#F4D35E", "#6FD3FF", "#E9ECFF"], shape={"style": "square"},
         typography={"font": "rubik"},
         effects={"style": "classic"},
         components={"card": "double", "button": "default", "chip": "square", "switch": "checkbox", "header": "outlined"},
         borders={"width": 2}, icons={"container": "none"},
         background={"dim": 0.66, "motion": {"type": "starfield", "speed": 0.4, "density": 0.4, "intensity": 0.5}}),
    dict(id="command-window-pro", kit="command-window", pro=True, dark=True, bg=("command", "crystal"),
         colors=T(["#F2C14E", "#1A1405", "#7FD8FF", "#C59BFF", "#060C22", "#0D1A3C", "#18295A", "#EEF4FF", "#EEF4FF", "#B9C8EA", "#3A5090", "#FF8A8A"]),
         accents=["#7FD8FF", "#F2C14E", "#C59BFF"], shape={"style": "cut", "scale": 1.0},
         typography={"font": "lora", "letterSpacing": 0.5},
         effects={"style": "aero"},
         components={"card": "glass", "button": "outline", "chip": "tag", "switch": "led", "header": "gradient"},
         borders={"width": 1.5, "accentEdge": "top"}, icons={"container": "squircle"},
         background={"dim": 0.4, "motion": {"type": "fireflies", "speed": 0.6, "density": 0.6, "intensity": 0.8}}),
    dict(id="codec-ops", kit="codec-ops", pro=True, dark=True, bg=("codec", "call"),
         colors=T(["#3DFF7A", "#021006", "#B6FF3D", "#FF4A3D", "#010603", "#04120A", "#0A2214", "#8CFFAA", "#8CFFAA", "#5ED985", "#1E5A32", "#FF6A5A"]),
         accents=["#3DFF7A", "#B6FF3D", "#FF4A3D"], shape={"style": "cut", "scale": 0.6},
         typography={"font": "monospace", "titleCase": "upper", "letterSpacing": 1.5},
         effects={"style": "terminal", "scanlines": True},
         components={"card": "notched", "button": "bracket", "chip": "tag", "switch": "led", "header": "outlined"},
         borders={"width": 1}, icons={"container": "square"},
         background={"dim": 0.55, "motion": {"type": "waves", "speed": 0.8, "density": 0.5, "intensity": 0.5}}),
    dict(id="survival-case", kit="survival-case", pro=False, dark=True, bg=("survival", "inventory"),
         colors=T(["#4CFF6A", "#04140A", "#C8322E", "#E8D27A", "#0C0D0F", "#17191C", "#24272C", "#E4E6EA", "#E4E6EA", "#A9AEB6", "#5A5F68", "#FF5A52"]),
         accents=["#4CFF6A", "#E8D27A", "#C8322E"], shape={"style": "square"},
         typography={"font": "serif"},
         effects={"style": "standard"},
         components={"card": "outlined", "button": "underline", "chip": "square", "switch": "checkbox", "header": "underline"},
         borders={"width": 1.5}, icons={"container": "square"},
         background={"dim": 0.66, "motion": {"type": "rain", "speed": 1.0, "density": 0.5, "intensity": 0.45}}),
    dict(id="survival-case-pro", kit="survival-case", pro=True, dark=False, bg=None,
         colors=T(["#7A1E18", "#FFF6EA", "#3D5A2E", "#B8892E", "#EDE3CA", "#F7F0DC", "#E2D6B8", "#221D14", "#221D14", "#4A4232", "#A89A78", "#A01818"]),
         accents=["#7A1E18", "#3D5A2E", "#B8892E"], shape={"style": "square"},
         typography={"font": "spacemono"},
         effects={"style": "paper"},
         components={"card": "brutal", "button": "brutal", "chip": "tag", "switch": "checkbox", "header": "underline"},
         icons={"container": "none"},
         background={"pattern": "noise"}),
    dict(id="voxel-world", kit="voxel-world", pro=False, dark=True, bg=("dirt", "tile"),
         colors=T(["#6BB03E", "#0E1A06", "#5CDBD5", "#FCEE4B", "#3A2A1C", "#C6C6C6", "#8B8B8B", "#FFFFFF", "#2E2E2E", "#1A1A1A", "#555555", "#B01818"]),
         accents=["#6BB03E", "#5CDBD5", "#FCEE4B"], shape={"style": "square"},
         typography={"font": "pixel"},
         effects={"style": "pixel"},
         components={"card": "neumorph", "button": "pixel", "chip": "square", "switch": "checkbox", "header": "default"},
         icons={"container": "square"},
         background={"dim": 0.2}),
    dict(id="voxel-world-pro", kit="voxel-world", pro=True, dark=True, bg=("voxel", "cave"),
         colors=T(["#5CDBD5", "#062A28", "#FF8A1A", "#D02828", "#121214", "#2A2A2E", "#3A3A40", "#F0F0F0", "#F0F0F0", "#B8B8C0", "#55555C", "#FF5A5A"]),
         accents=["#5CDBD5", "#FF8A1A", "#D02828"], shape={"style": "square"},
         typography={"font": "pixel", "titleCase": "upper"},
         effects={"style": "pixel"},
         components={"card": "inset", "button": "brutal", "chip": "square", "switch": "led", "header": "solid"},
         icons={"container": "square"},
         background={"dim": 0.5, "motion": {"type": "embers", "speed": 0.8, "density": 0.5, "intensity": 0.7}}),
    dict(id="kart-cup", kit="kart-cup", pro=False, dark=False, bg=("kart", "itembox"),
         colors=T(["#D81E1E", "#FFFFFF", "#FFC81A", "#2AA8F0", "#EAF6FF", "#FFFFFF", "#DCEBFA", "#14204A", "#14204A", "#3A4A78", "#9FB6D6", "#B3261E"]),
         accents=["#D81E1E", "#FFC81A", "#2AA8F0"], shape={"style": "rounded", "scale": 1.6},
         typography={"font": "rubik"},
         effects={"style": "bubble"},
         components={"card": "elevated", "button": "glow", "chip": "pill", "switch": "track", "header": "large-title"},
         icons={"container": "circle"},
         background={"dim": 0.6, "motion": {"type": "bokeh", "speed": 1.0, "density": 0.6, "intensity": 0.7}}),
    dict(id="kart-cup-pro", kit="kart-cup", pro=True, dark=True, bg=("kart", "rainbow"),
         colors=T(["#FFD21A", "#1A1200", "#FF4A8A", "#3AB8FF", "#07051C", "#120E36", "#1E1850", "#FFFFFF", "#FFFFFF", "#C8C2F0", "#4A3E9A", "#FF6A80"]),
         accents=["#FF4A5A", "#FFE74A", "#3AB8FF"], shape={"style": "rounded", "scale": 1.4},
         typography={"font": "rubik", "titleCase": "upper", "letterSpacing": 0.5},
         effects={"style": "neon"},
         components={"card": "holo", "button": "gel", "chip": "pill", "switch": "track", "header": "gradient"},
         icons={"container": "circle"},
         background={"dim": 0.45, "motion": {"type": "starfield", "speed": 1.2, "density": 0.7, "intensity": 0.9}}),
]


def text_of(item_id):
    t = TEXT[item_id]
    for key, lim in (("name", 40), ("desc", 160)):
        miss = [lc for lc in LOCALES if not t[key].get(lc)]
        assert not miss, f"{item_id} {key} missing {miss}"
        for lc in LOCALES:
            assert len(t[key][lc]) <= lim, f"{item_id} {key} {lc} too long ({len(t[key][lc])})"
    return {lc: t["name"][lc] for lc in LOCALES}, {lc: t["desc"][lc] for lc in LOCALES}


def render_gen(fn, mode, seed_id):
    seed = WL.seed_of(seed_id)
    img, grain, vig = GENS[fn](seed, mode)
    img = np.nan_to_num(img)
    return WL.finish(img, seed, grain, vig)


# ====================================================================================================== contrast
def _lum(h):
    v = [int(h.lstrip("#")[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    v = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def ratio(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


CONTRAST_PAIRS = [("onSurface", "surface"), ("onBackground", "background"), ("onPrimary", "primary"), ("onSurfaceVariant", "surfaceVariant"), ("onSurfaceVariant", "surface")]


def contrast_report():
    bad = 0
    for t in THEMES:
        c = t["colors"]
        vals = []
        for fg, bg in CONTRAST_PAIRS:
            v = ratio(c[fg], c[bg])
            vals.append(f"{fg}/{bg} {v:.2f}")
            if v < 4.5:
                bad += 1
        print(f"{t['id']:22} " + " | ".join(vals))
    print("pairs under 4.5:1:", bad)
    return bad


# ====================================================================================================== themes
def theme_json(t):
    name, _ = text_of(t["id"])
    out = {"formatVersion": 1, "id": t["id"], "version": 1, "minAppVersionCode": 257, "requiresPro": t["pro"], "author": "EmuCore",
           "name": name, "dark": t["dark"], "colors": t["colors"], "accents": t["accents"], "shape": t["shape"],
           "typography": t["typography"], "effects": t["effects"], "components": t["components"]}
    if t.get("borders"):
        out["borders"] = t["borders"]
    if t.get("icons"):
        out["icons"] = t["icons"]
    out["background"] = t["background"]
    return out


def build_themes(only, force):
    import subprocess
    ids = []
    for t in THEMES:
        if only and t["id"] not in only:
            continue
        d = HUB / "themes" / "src" / t["id"]
        d.mkdir(parents=True, exist_ok=True)
        _, desc = text_of(t["id"])
        (d / "theme.json").write_text(json.dumps(theme_json(t), indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        listing = {"categories": ["game-kits"], "tags": ["kit:" + t["kit"]], "featured": False, "publishedAt": PUBLISHED, "description": desc}
        (d / "listing.json").write_text(json.dumps(listing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        bgp = d / "background.webp"
        if t["bg"]:
            if force or not bgp.is_file():
                im = render_gen(t["bg"][0], t["bg"][1], t["id"] + "-bg").resize((1080, 1920), Image.LANCZOS)
                buf = io.BytesIO()
                im.save(buf, "WEBP", quality=72, method=6)
                bgp.write_bytes(buf.getvalue())
        elif bgp.exists():
            bgp.unlink()
        ids.append(t["id"])
        print("theme  ", t["id"], flush=True)
    subprocess.run([sys.executable, str(HERE / "build-themes.py")] + ids, check=True)


# ====================================================================================================== wallpapers
def wall_listing(wid):
    _, kit, fn, mode, cat, pro, feat, dim = WALL_BY_ID[wid]
    name, desc = text_of(wid)
    return {"version": 1, "categories": ["kits", cat], "tags": ["kit:" + kit], "featured": feat, "publishedAt": PUBLISHED,
            "requiresPro": pro, "minAppVersionCode": 0, "swatch": ["#000000"] * 4, "name": name, "description": desc}


def build_wall(wid, force=False):
    _, kit, fn, mode, cat, pro, feat, dim = WALL_BY_ID[wid]
    lst = wall_listing(wid)
    ldir, ddir = WL.ROOT / "src" / wid, WL.ROOT / "dist" / wid
    h = hashlib.sha256()
    h.update(json.dumps({k: v for k, v in lst.items() if k != "swatch"}, sort_keys=True, ensure_ascii=False).encode())
    h.update(_self_bytes())
    h.update((HERE / "build-store-wallpapers.py").read_bytes().replace(b"\r\n", b"\n"))
    h.update(json.dumps({"fn": fn, "mode": mode, "dim": dim}, sort_keys=True).encode())
    sha = h.hexdigest()
    bj = ddir / "build.json"
    if not force and bj.is_file() and all((ddir / n).is_file() for n in ("item.ecxwall", "cover.webp", "phone.webp")):
        if json.loads(bj.read_text())["sourceSha256"] == sha:
            return "skip"
    im = render_gen(fn, mode, wid)
    lst["swatch"] = WL.auto_swatch(im)
    ldir.mkdir(parents=True, exist_ok=True)
    ddir.mkdir(parents=True, exist_ok=True)
    (ldir / "listing.json").write_text(json.dumps(lst, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    e = {"id": wid, "dim": dim}
    q, wp = 88, WL.webp_bytes(im, 88)
    while len(wp) > 3_800_000 and q > 60:
        q -= 6
        wp = WL.webp_bytes(im, q)
    pkg = WL.det_zip([("wallpaper.json", (json.dumps(WL.wall_json(e), indent=2) + "\n").encode(), zipfile.ZIP_DEFLATED), ("wallpaper.webp", wp, zipfile.ZIP_STORED)])
    (ddir / "item.ecxwall").write_bytes(pkg)
    cover = im.resize((540, 960), Image.LANCZOS)
    for name, pic in (("cover.webp", cover), ("phone.webp", WL.phone_mock(cover))):
        cq, cb = 84, WL.webp_bytes(pic, 84)
        while len(cb) > 580_000 and cq > 50:
            cq -= 6
            cb = WL.webp_bytes(pic, cq)
        (ddir / name).write_bytes(cb)
    bj.write_text(json.dumps({"sourceSha256": sha}, indent=2) + "\n", encoding="utf-8", newline="\n")
    return "built"


def _wall_job(args):
    return args[0], build_wall(*args)


def build_walls(only, force):
    from concurrent.futures import ProcessPoolExecutor
    todo = [(w_[0], force) for w_ in WALLS if not only or w_[0] in only]
    with ProcessPoolExecutor(4) as ex:
        for wid, st in ex.map(_wall_job, todo):
            print(f"{st:6} {wid}", flush=True)


# ====================================================================================================== controller skins
CONTROL_IDS = ["pad-red-visor", "pad-lcd-pocket", "pad-pinball-dmd", "pad-pursuit-heat", "pad-command-window", "pad-codec-ops", "pad-voxel-world", "pad-kart-cup"]


def load_controls():
    CL = _load("ecx_controls_lib", "build-store-controls.py")
    from PIL import ImageChops
    A, LI, _img, _grid, _bb = CL.A, CL.LI, CL._img, CL._grid, CL._bb
    over_, paint, clip, ring_of, shrink, blur_, grad, rgrad, shift = CL.over, CL.paint, CL.clip, CL.ring_of, CL.shrink, CL.blur, CL.grad, CL.rgrad, CL.shift
    lighten, darkc, mixc, fin, gloss_top, shadow_of, bevel, blank = CL.lighten, CL.darkc, CL.mixc, CL.fin, CL.gloss_top, CL.shadow_of, CL.bevel, CL.blank
    SS = CL.S

    def _seed(c, k):
        return CL._pseed(c, k)

    def mat_stereo(sk, c, M, hi, lo):
        """Matte black with a red LED outline and a faint stereo ghost of it, like a red-only visor display."""
        out = shadow_of(c, M, 4, 7, 0.55)
        out = over_(out, clip(grad(c.w, c.h, [(0, (22, 4, 4)), (1, (4, 0, 0))]), M))
        yy, xx = _grid(c)
        scan = ((yy / SS) % 6 < 1.4).astype(np.float32) * 0.18
        out = over_(out, paint(ImageChops.multiply(LI(scan), shrink(M, 6)), (255, 40, 30), 0.5))
        red = (255, 64, 44) if c.p else (255, 36, 24)
        rg = ring_of(shrink(M, 5), 2.6)
        out = over_(out, paint(shift(rg, 6 * SS, 0), red, 0.35))
        out = over_(out, paint(blur_(rg, 6), red, 0.7 if c.p else 0.45))
        out = over_(out, paint(rg, red, 1.0))
        if c.p:
            out = over_(out, paint(shrink(M, 8), red, 0.18))
        return out

    def mat_faceplate(sk, c, M, hi, lo):
        """Flat matte action buttons set into a brushed gold faceplate; the cross pad is plain black plastic."""
        rnd = np.random.default_rng(_seed(c, 41))
        if c.kind == "dpad":
            out = shadow_of(c, M, 3, 6, 0.55)
            out = over_(out, clip(grad(c.w, c.h, [(0, (54, 54, 58)), (1, (18, 18, 20))]), M))
            out = over_(out, bevel(M, 2.4, 0.25 if c.p else 0.4, 0.5))
            return over_(out, paint(ring_of(M, 2.0), (8, 8, 10), 0.9))
        yy, xx = _grid(c)
        streak = np.asarray(Image.fromarray((rnd.random((c.h, 4)) * 255).astype(np.uint8), "L").resize((c.w, c.h), Image.BICUBIC), np.float32) / 255.0
        gold = np.stack([np.full(yy.shape, v, np.float32) for v in (214, 178, 102)], -1) * (0.9 + 0.2 * streak[..., None]) * (1.08 - 0.25 * (yy / c.h))[..., None]
        out = shadow_of(c, M, 3, 5, 0.4)
        out = over_(out, clip(_img(gold), M))
        out = over_(out, paint(ring_of(M, 1.8), (120, 90, 40), 0.9))
        btn = shrink(M, 16)
        out = over_(out, paint(blur_(ring_of(btn, 3), 3), (60, 40, 16), 0.7))
        cap = rgrad(c.w, c.h, c.w * 0.44, c.h * 0.4, c.w * 0.6, [(0, lighten(hi, 0.18)), (0.7, hi), (1, darkc(hi, 0.25))])
        out = over_(out, clip(CL.tone(cap, 0.8) if c.p else cap, btn))
        return over_(out, paint(ring_of(btn, 1.6), darkc(hi, 0.45), 0.9))

    def mat_bumper(sk, c, M, hi, lo):
        """A pop bumper: coloured skirt, chrome ring and a white cap lit from inside."""
        out = shadow_of(c, M, 5, 8, 0.55)
        skirt = rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.5, [(0, lighten(hi, 0.2)), (0.8, hi), (1, darkc(hi, 0.4))])
        out = over_(out, clip(skirt, M))
        out = over_(out, paint(ring_of(M, 2.2), darkc(hi, 0.6), 0.9))
        chrome = shrink(M, 13)
        out = over_(out, clip(grad(c.w, c.h, [(0, (250, 250, 255)), (0.5, (120, 124, 136)), (0.52, (60, 62, 72)), (1, (210, 214, 224))]), chrome))
        cap = shrink(M, 19)
        capc = (255, 255, 250) if c.p else (238, 240, 244)
        out = over_(out, clip(rgrad(c.w, c.h, c.cx * 0.9, c.cy * 0.85, c.w * 0.4, [(0, capc), (1, (196, 200, 210))]), cap))
        if c.p:
            out = over_(out, paint(blur_(M, 14), hi, 0.4))
        return over_(out, gloss_top(c, cap, 0.35, 1.8))

    def mat_lightbar(sk, c, M, hi, lo):
        """A police light-bar lens: red half, blue half, fresnel ridges, chrome rim."""
        yy, xx = _grid(c)
        x0, y0, x1, y1, cx, cy = _bb(M)
        left = (xx < cx).astype(np.float32)[..., None]
        red, blue = np.array((230, 34, 30), np.float32), np.array((30, 96, 240), np.float32)
        base = left * red + (1 - left) * blue
        ridge = 0.82 + 0.18 * np.cos((xx / SS) / 3.2)
        lum = 0.75 + 0.35 * np.exp(-(((xx - (cx - (x1 - x0) * 0.25)) / ((x1 - x0) * 0.16)) ** 2 + ((yy - cy) / ((y1 - y0) * 0.35)) ** 2)) * left[..., 0] \
            + 0.35 * np.exp(-(((xx - (cx + (x1 - x0) * 0.25)) / ((x1 - x0) * 0.16)) ** 2 + ((yy - cy) / ((y1 - y0) * 0.35)) ** 2)) * (1 - left[..., 0])
        arr = base * (ridge * lum)[..., None] * (1.25 if c.p else 1.0)
        out = fin(sk, c, M, _img(arr), lo, bev=(0.45, 0.45, 3.0), rim=0.0, sh=(5, 8, 0.5))
        out = over_(out, clip(grad(c.w, c.h, [(0, (240, 242, 248)), (0.5, (110, 114, 126)), (1, (200, 204, 214))]), ring_of(M, 5)))
        if c.p:
            out = over_(out, paint(blur_(shrink(M, 6), 10), (255, 255, 255), 0.25))
        return over_(out, gloss_top(c, M, 0.32, 1.7))

    def mat_jwindow(sk, c, M, hi, lo):
        """A JRPG menu window: blue vertical gradient, white outer border, grey inner rule."""
        top = (84, 102, 236) if c.p else (64, 80, 214)
        out = shadow_of(c, M, 4, 6, 0.45)
        out = over_(out, clip(grad(c.w, c.h, [(0, top), (1, (14, 22, 104))]), M))
        out = over_(out, paint(ring_of(M, 4.2), (236, 236, 244), 1.0))
        out = over_(out, paint(ring_of(shrink(M, 5), 1.6), (150, 158, 196), 0.95))
        return out

    def mat_codec(sk, c, M, hi, lo):
        """A green radio-call screen: static, scanlines, a glowing frame and corner brackets."""
        rnd = np.random.default_rng(_seed(c, 77))
        yy, xx = _grid(c)
        st = rnd.random((c.h // (3 * SS) + 1, c.w // (3 * SS) + 1)).astype(np.float32)
        st = np.repeat(np.repeat(st, 3 * SS, 0), 3 * SS, 1)[:c.h, :c.w]
        scan = 0.55 + 0.45 * ((yy / SS) % 5 > 1.6)
        g = np.array((40, 255, 110), np.float32)
        arr = np.array((2, 16, 8), np.float32) + g[None, None, :] * (st * 0.16 * scan)[..., None] * (1.8 if c.p else 1.0)
        out = fin(sk, c, M, _img(arr), lo, bev=None, rim=0, sh=(4, 6, 0.5))
        rg = ring_of(shrink(M, 3), 2.6)
        out = over_(out, paint(blur_(rg, 5), (60, 255, 120), 0.6))
        out = over_(out, paint(rg, (120, 255, 160), 1.0))
        return over_(out, CL.MATS["corners"](sk, c, shrink(M, 12), (120, 255, 160), lo))

    def mat_grassblock(sk, c, M, hi, lo):
        """A blocky sandbox block in 16x16 pixel texture: grass on top of dirt (stone for the d-pad)."""
        rnd = np.random.default_rng(_seed(c, 13))
        n = 16
        role = c.kind
        if role == "dpad":
            base = rnd.integers(-16, 17, (n, n, 1)) + np.array((125, 125, 128))
        elif role in ("sh1", "sh2", "small"):
            base = rnd.integers(-10, 11, (n, n, 1)) + np.array((166, 128, 78))
            base[::4] = base[::4] * 0.72
        else:
            base = rnd.integers(-16, 17, (n, n, 1)) + np.array((134, 96, 67))
            g = rnd.integers(-20, 21, (n, n, 1)) + np.array((96, 160, 54))
            base[:4] = g[:4]
            for x in range(n):
                if rnd.random() < 0.5:
                    base[4, x] = g[4, x]
        tex = np.clip(base, 0, 255).astype(np.uint8)
        im = Image.fromarray(tex, "RGB").resize((c.w, c.h), Image.NEAREST)
        if c.p:
            im = Image.eval(im, lambda v: int(v * 0.8))
        out = shadow_of(c, M, 4, 0, 0.0)
        out = over_(out, clip(im.convert("RGBA"), M))
        out = over_(out, paint(ring_of(M, 3.0), (20, 20, 20), 0.95))
        hl = ImageChops.subtract(shrink(M, 3), shift(shrink(M, 3), 3 * SS, 3 * SS))
        return over_(out, paint(hl, (255, 255, 255), 0.25))

    def mat_itembox(sk, c, M, hi, lo):
        """A floating item box: glassy rainbow body, thick white rim, a sparkle."""
        yy, xx = _grid(c)
        t = ((xx + yy * 0.7) / (c.w * 1.6) + 0.05) % 1.0
        stops = [(0, (255, 80, 96)), (0.2, (255, 170, 60)), (0.38, (255, 232, 80)), (0.55, (80, 220, 110)), (0.72, (60, 180, 255)), (0.88, (156, 110, 255)), (1, (255, 80, 96))]
        arr = CL._cmap(t, stops) * 0.75 + 255 * 0.25
        out = fin(sk, c, M, _img(arr * (1.08 if c.p else 1.0)), lo, bev=(0.5, 0.3, 3.0), rim=0.0, sh=(5, 8, 0.35))
        out = over_(out, paint(ring_of(M, 6.0), (255, 255, 255), 1.0))
        out = over_(out, paint(ring_of(shrink(M, 6), 1.6), (40, 40, 80), 0.4))
        sp = c.new()
        x0, y0, x1, y1, cx, cy = _bb(M)
        k_ = min(x1 - x0, y1 - y0)  # sparkle sits in the top-left corner, clear of the centred label on wide pills
        px, py, r_ = x0 + k_ * 0.24, y0 + k_ * 0.24, k_ * 0.1
        ImageDraw.Draw(sp).polygon([(px, py - r_), (px + r_ * 0.25, py - r_ * 0.25), (px + r_, py), (px + r_ * 0.25, py + r_ * 0.25), (px, py + r_), (px - r_ * 0.25, py + r_ * 0.25), (px - r_, py), (px - r_ * 0.25, py - r_ * 0.25)], fill=255)
        out = over_(out, paint(sp, (255, 255, 255), 0.95))
        return over_(out, gloss_top(c, M, 0.3, 1.8))

    for name, fn in (("stereo", mat_stereo), ("faceplate", mat_faceplate), ("bumper", mat_bumper), ("lightbar", mat_lightbar),
                     ("jwindow", mat_jwindow), ("codec", mat_codec), ("grassblock", mat_grassblock), ("itembox", mat_itembox)):
        CL.MATS[name] = fn

    def K(genre, sid, cats2, pro, **kw):
        name, desc = text_of(sid)
        return CL.kit(genre, sid, name["en"], desc["en"], cats2, pro, **kw)

    _all = CL._all
    K("red-visor", "pad-red-visor", ["neon", "retro"], False, press="glow", opacity=0.95, backdrop=((6, 0, 0), (70, 6, 4)), scene=3,
      mat="stereo", face="circle", dpad="bar", sh="rect", small="rect", stick_shape="circle", stick_style="ring", base_shape="circle", base_style="ticks",
      well_a=0.5, glyph="glow", sym_thick=1.0, acc=(255, 40, 30), P=_all((255, 40, 30), (40, 4, 4)), mark_col=(255, 70, 54))
    K("lcd-pocket", "pad-lcd-pocket", ["retro", "material"], False, press="shrink", opacity=0.96, backdrop=((60, 44, 18), (210, 176, 104)), scene=4,
      mat="faceplate", face="circle", dpad="key", sh="pill", small="pill", stick_shape="circle", stick_style="dimples", base_shape="circle", base_style="well",
      well_a=0.4, glyph="solid", sym_thick=1.1, P=_all((212, 58, 40), (120, 26, 18)), mark_col=(255, 238, 226))
    K("pinball-dmd", "pad-pinball-dmd", ["playful", "neon"], True, press="spring", opacity=0.95, backdrop=((16, 10, 44), (70, 26, 110)), scene=4,
      mat="bumper", face="circle", dpad="arm", sh="pill", small="pill", stick_shape="circle", stick_style="cap", base_shape="circle", base_style="dots",
      well_a=0.45, glyph="solid", sym_thick=1.15, sym_scale=0.82,
      P=CL._fc(((46, 200, 255), (255, 46, 90), (255, 140, 30), (60, 220, 110)), main=((255, 210, 26), (140, 100, 0))), mark_col=(26, 22, 60))
    K("pursuit-heat", "pad-pursuit-heat", ["neon", "material"], True, press="glow", opacity=0.95, backdrop=((30, 32, 22), (150, 150, 100)), scene=0,
      mat="lightbar", face="squircle", dpad="bar", sh="slant", small="slant", stick_shape="squircle", stick_style="ring", base_shape="circle", base_style="ticks",
      well_a=0.5, glyph="shadow", sym_thick=1.1, P=_all((200, 200, 210), (60, 62, 70)), mark_col=(255, 255, 255))
    K("command-window", "pad-command-window", ["retro", "clean"], False, press="shrink", opacity=0.96, backdrop=((8, 12, 50), (40, 60, 180)), scene=2,
      mat="jwindow", face="squircle", dpad="key", sh="rect", small="rect", stick_shape="squircle", stick_style="ring", base_shape="circle", base_style="well",
      well_a=0.45, glyph="solid", sym_thick=1.05, P=_all((64, 80, 214), (14, 22, 104)), mark_col=(250, 250, 255))
    K("codec-ops", "pad-codec-ops", ["neon", "retro"], True, press="glow", opacity=0.94, backdrop=((0, 8, 4), (10, 60, 30)), scene=1,
      mat="codec", face="chamfer", dpad="clip", sh="chamfer", small="chamfer", stick_shape="chamfer", stick_style="reticle", base_shape="chamfer", base_style="ticks",
      well_a=0.5, glyph="glow", sym_thick=1.0, acc=(60, 255, 120), P=_all((60, 255, 120), (4, 30, 14)), mark_col=(140, 255, 170))
    K("voxel-world", "pad-voxel-world", ["playful", "retro"], False, press="shrink", opacity=0.97, backdrop=((60, 120, 220), (150, 200, 250)), scene=1,
      mat="grassblock", face="tile", dpad="key", sh="rect", small="rect", stick_shape="tile", stick_style="grooves", base_shape="chamfer", base_style="well",
      well_a=0.45, glyph="shadow", sym_thick=1.15, P=_all((134, 96, 67), (70, 50, 34)), mark_col=(255, 255, 255))
    K("kart-cup", "pad-kart-cup", ["playful"], True, press="spring", opacity=0.94, backdrop=((40, 130, 240), (150, 220, 255)), scene=4,
      mat="itembox", face="squircle", dpad="capsule", sh="pill", small="pill", stick_shape="squircle", stick_style="dome", base_shape="circle", base_style="dots",
      well_a=0.35, glyph="shadow", sym_thick=1.15, P=_all((255, 200, 120), (120, 60, 160)), mark_col=(255, 255, 255))

    orig = CL.digest_of

    def digest_of(listing_text):
        return hashlib.sha256((orig(listing_text) + "|wave4|").encode() + _self_bytes()).hexdigest()
    CL.digest_of = digest_of
    return CL


def build_controls(only, force, sheet=None):
    CL = load_controls()
    mine = [s for s in CL.SKINS if s.id in CONTROL_IDS and (not only or s.id in only)]
    for s in mine:
        name, desc = text_of(s.id)
        lp = CL.SRC / s.id / "listing.json"
        lp.parent.mkdir(parents=True, exist_ok=True)
        try:
            old = json.loads(lp.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            old = {}
        old["name"], old["description"] = name, desc
        lp.write_text(json.dumps(old, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        built = CL.build_skin(s, force)
        print(("built   " if built else "skipped ") + s.id, flush=True)
    if sheet:
        CL.contact_sheet(mine, sheet)


def main(argv):
    cmd = argv[0] if argv else "all"
    force = "--force" in argv
    only = set()
    sheet = None
    for i, a in enumerate(argv):
        if a == "--only":
            only = set(x for x in argv[i + 1].split(",") if x)
        if a == "--sheet":
            sheet = argv[i + 1]
    if cmd == "contrast":
        return 1 if contrast_report() else 0
    for kit_id in KITS:
        assert any(t["kit"] == kit_id for t in THEMES)
    if cmd in ("walls", "all"):
        build_walls(only, force)
    if cmd in ("themes", "all"):
        build_themes(only, force)
    if cmd in ("controls", "all"):
        build_controls(only, force, sheet)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
