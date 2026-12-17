#!/usr/bin/env python3
"""Builds the concept on-screen controller skins: each one turns the controls into the objects of one place
(a rally cockpit, a flight deck, a spellbook, a hi-fi deck) instead of recolouring a shared template.

Everything is procedural (numpy + Pillow), drawn on top of the store controls library
(scripts/build-store-controls.py), which writes the packages, cover and in-game mock. Texts are in 18 locales.

Usage: python scripts/build-concept-skins.py [--only id,id] [--force] [--sheet out.png]
"""
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
LOCALES = ["en", "ar", "cs", "de", "es", "fa", "fr", "hi", "id", "it", "ja", "ko", "pl", "pt", "ru", "tr", "uk", "zh"]


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CL = _load("ecx_controls_lib", "build-store-controls.py")
S = CL.S
over, paint, clip, ring_of, shrink, blur, grad, rgrad, shift = CL.over, CL.paint, CL.clip, CL.ring_of, CL.shrink, CL.blur, CL.grad, CL.rgrad, CL.shift
lighten, darkc, mixc, shadow_of, bevel, gloss_top, LI, _img, _grid, _bb = (CL.lighten, CL.darkc, CL.mixc, CL.shadow_of, CL.bevel,
                                                                         CL.gloss_top, CL.LI, CL._img, CL._grid, CL._bb)


# ---------------------------------------------------------------------------------------------------- helpers
def polar(c):
    """Distance (tile px) and angle (degrees, 0 = right, 90 = down) of every pixel from the tile centre."""
    yy, xx = _grid(c)
    dx, dy = (xx - c.cx) / S, (yy - c.cy) / S
    return dx, dy, np.hypot(dx, dy), np.degrees(np.arctan2(dy, dx))


def band(r, r0, r1, soft=0.8):
    return np.clip((r - r0) / soft + 0.5, 0, 1) * np.clip((r1 - r) / soft + 0.5, 0, 1)


def ang_ticks(ang, r, every, r0, r1, width, start=0.0, sweep=360.0):
    """Radial tick marks every `every` degrees inside [r0, r1], `width` tile px wide, over an arc from `start`."""
    a = (ang - start) % 360.0
    d = np.minimum(a % every, every - (a % every))
    on = np.clip(width / 2.0 - np.radians(d) * np.maximum(r, 1.0) + 0.5, 0, 1)
    return on * band(r, r0, r1) * (a <= sweep + 0.01)


def chrome(c):
    return grad(c.w, c.h, [(0, (246, 247, 251)), (0.42, (150, 154, 166)), (0.5, (66, 68, 78)), (0.62, (120, 124, 136)), (1, (226, 230, 238))])


def solid(c, col):
    return Image.new("RGBA", (c.w, c.h), tuple(col) + (255,))


def noise(c, cell, seed, k=2.0):
    return CL._n(None if False else _Dummy, c, cell, seed, k)


class _Dummy:
    _c = {}

    @staticmethod
    def cache(key, fn):
        if key not in _Dummy._c:
            _Dummy._c[key] = fn()
        return _Dummy._c[key]


def led(c, x, y, r, col, on):
    """A small round indicator lamp at tile coordinates (x, y)."""
    m = c.new()
    ImageDraw.Draw(m).ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=255)
    out = paint(m, col if on else darkc(col, 0.62), 1.0)
    if on:
        out = over(paint(blur(m, 9), col, 0.9), out)
    hl = c.new()
    ImageDraw.Draw(hl).ellipse([(x - r * 0.5) * S, (y - r * 0.6) * S, (x + r * 0.1) * S, (y - r * 0.05) * S], fill=255)
    return over(out, paint(blur(hl, 1.2), (255, 255, 255), 0.55))


# ------------------------------------------------------------------------------------------------ Rally Cockpit
def m_rally(sk, c, M, hi, lo):
    k = c.kind
    dx, dy, r, ang = polar(c)
    if k in ("face", "l3"):
        # A dashboard push button: chrome bezel, black cap, a coloured LED ring that lights up when pressed.
        col = sk.sym_colors.get(c.part, (255, 150, 40))
        out = shadow_of(c, M, 4, 7, 0.55)
        out = over(out, clip(chrome(c), M))
        cap = shrink(M, 13)
        out = over(out, clip(rgrad(c.w, c.h, c.cx * 0.9, c.cy * 0.82, c.w * 0.5, [(0, (52, 54, 60)), (0.8, (20, 21, 24)), (1, (8, 8, 10))]), cap))
        ringm = ring_of(shrink(M, 17), 3.2)
        out = over(out, paint(blur(ringm, 7), col, 0.85 if c.p else 0.35))
        out = over(out, paint(ringm, col if c.p else darkc(col, 0.25), 1.0))
        return over(out, gloss_top(c, cap, 0.28, 1.8))
    if k == "dpad":
        return CL.MATS["brushed"](sk, c, M, (214, 218, 226), (120, 124, 134))
    if k == "sh1":
        # Carbon paddle shifters with a machined aluminium edge.
        yy, xx = _grid(c)
        u, v = (xx / S) // 7, (yy / S) // 7
        weave = 0.55 + 0.45 * ((u + v) % 2) * (0.6 + 0.4 * np.cos(((xx / S) % 7) / 7 * np.pi * 2))
        arr = np.stack([30 + 34 * weave] * 3, -1) * (1.08 if not c.p else 0.85)
        out = shadow_of(c, M, 4, 7, 0.5)
        out = over(out, clip(_img(arr), M))
        out = over(out, clip(chrome(c), ring_of(M, 4.0)))
        return over(out, gloss_top(c, M, 0.3, 1.6))
    if k == "sh2":
        # Floor pedals: an aluminium plate with rows of black rubber studs.
        out = shadow_of(c, M, 5, 8, 0.55)
        out = over(out, clip(grad(c.w, c.h, [(0, (120, 124, 134)), (1, (52, 54, 62))]), M))
        out = over(out, bevel(M, 3.2, 0.3 if c.p else 0.6, 0.5))
        studs = ImageChops.multiply(CL.dots_mask(c, spacing=24, r=5.2), shrink(M, 12))
        out = over(out, paint(shift(studs, 0, 1.5 * S), (255, 255, 255), 0.35))
        out = over(out, paint(studs, (24, 24, 28), 0.95))
        if c.p:
            out = over(out, paint(M, (0, 0, 0), 0.18))
        return out
    if k == "small":
        # Flip-up switch guards in signal red.
        out = shadow_of(c, M, 4, 6, 0.5)
        out = over(out, clip(grad(c.w, c.h, [(0, (240, 64, 52)), (1, (150, 20, 18))]), M))
        out = over(out, paint(ImageChops.multiply(CL.stripe_mask(c, 9, 0.35, 90), shrink(M, 6)), (90, 8, 8), 0.45))
        out = over(out, bevel(M, 2.6, 0.5, 0.45))
        return over(out, gloss_top(c, M, 0.35, 1.7))
    if k == "base":
        # A tachometer: black dial, white ticks, red line, chrome bezel.
        out = shadow_of(c, M, 5, 9, 0.55)
        out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.5, [(0, (40, 42, 48)), (1, (6, 6, 8))]), M))
        out = over(out, clip(chrome(c), LI(band(r, 111, 120.5))))
        major = ang_ticks(ang, r, 27, 97, 109, 2.6, start=135, sweep=270)
        minor = ang_ticks(ang, r, 9, 103, 109, 1.2, start=135, sweep=270)
        red = band(r, 103, 109.5) * (((ang - 135) % 360 >= 216) & ((ang - 135) % 360 <= 270))
        out = over(out, paint(LI(red), (230, 36, 30), 0.95))
        out = over(out, paint(LI(np.maximum(major, minor)), (246, 246, 250), 1.0))
        return out
    # Stick: a small three-spoke steering wheel over the dial.
    out = shadow_of(c, LI(np.clip((94.5 - r), 0, 1)), 6, 9, 0.6)
    rim = LI(band(r, 77, 94))
    leather = 0.85 + 0.15 * noise(c, 3, 61)
    out = over(out, clip(_img(np.stack([leather * 34, leather * 32, leather * 34], -1)), rim))
    out = over(out, bevel(rim, 3.0, 0.35, 0.55))
    stitch = band(r, 84.6, 86.4) * ((ang % 6.0) < 3.2)
    out = over(out, paint(LI(stitch), (150, 150, 156), 0.8))
    top = band(r, 77, 94) * (np.abs(((ang + 90 + 180) % 360) - 180) < 6.5)
    out = over(out, paint(LI(top), (255, 128, 24), 1.0))
    spokes = ((np.abs(dy) < 8.5) & (r < 80)) | ((np.abs(dx) < 9.5) & (dy > 0) & (r < 80))
    sp = LI(spokes.astype(np.float32))
    out = over(out, paint(shift(sp, 0, 3 * S), (0, 0, 0), 0.4))
    out = over(out, clip(grad(c.w, c.h, [(0, (190, 194, 204)), (1, (92, 96, 106))]), sp))
    out = over(out, bevel(sp, 2.0, 0.4, 0.5))
    hub = LI(np.clip(27 - r, 0, 1))
    out = over(out, clip(rgrad(c.w, c.h, c.cx * 0.95, c.cy * 0.9, c.w * 0.1, [(0, (60, 62, 70)), (1, (14, 14, 18))]), hub))
    out = over(out, clip(chrome(c), LI(band(r, 23, 27.5))))
    out = over(out, paint(LI(band(r, 0, 7)), (255, 128, 24), 0.95))
    return CL.tone(out, 0.85) if c.p else out


# -------------------------------------------------------------------------------------------------- Flight Deck
def m_flight(sk, c, M, hi, lo):
    k = c.kind
    dx, dy, r, ang = polar(c)
    yy, xx = _grid(c)
    if k in ("face", "l3"):
        # A lit cockpit push-button: gunmetal bezel, dark glass, an amber status bar that comes on when pressed.
        out = shadow_of(c, M, 4, 6, 0.55)
        out = over(out, clip(grad(c.w, c.h, [(0, (96, 100, 108)), (1, (40, 42, 48))]), M))
        out = over(out, bevel(M, 2.4, 0.4, 0.5))
        glass = shrink(M, 12)
        out = over(out, clip(grad(c.w, c.h, [(0, (30, 33, 40)), (1, (10, 11, 14))]), glass))
        bar = c.new()
        ImageDraw.Draw(bar).rounded_rectangle([(128 - 44) * S, (128 + 52) * S, (128 + 44) * S, (128 + 64) * S], radius=3 * S, fill=255)
        amber = (255, 186, 52)
        if c.p:
            out = over(out, paint(blur(bar, 8), amber, 0.8))
        out = over(out, paint(bar, amber if c.p else (86, 62, 22), 1.0))
        return over(out, gloss_top(c, glass, 0.22, 2.2))
    if k == "dpad":
        out = shadow_of(c, M, 4, 6, 0.5)
        out = over(out, clip(grad(c.w, c.h, [(0, (86, 90, 98)), (1, (36, 38, 44))]), M))
        ridges = ImageChops.multiply(CL.stripe_mask(c, 7, 0.4, 0), shrink(M, 10))
        out = over(out, paint(ridges, (20, 21, 24), 0.5))
        return over(out, bevel(M, 2.4, 0.25 if c.p else 0.45, 0.5))
    if k in ("sh1", "sh2", "small"):
        x0, y0, x1, y1, cx, cy = _bb(M)
        out = shadow_of(c, M, 4, 7, 0.55)
        if k == "small":
            # A guarded switch: yellow and black hazard frame, dark recess.
            hz = (((xx + yy) / S) % 18 < 9).astype(np.float32)
            arr = hz[..., None] * np.array((250, 204, 30), np.float32) + (1 - hz[..., None]) * np.array((24, 24, 26), np.float32)
            out = over(out, clip(_img(arr), M))
            out = over(out, clip(grad(c.w, c.h, [(0, (36, 38, 44)), (1, (14, 14, 16))]), shrink(M, 9)))
            return over(out, bevel(M, 2.2, 0.4, 0.5))
        # Throttle levers: ridged black grip, a hazard band at the outer end.
        ridge = 0.72 + 0.28 * np.cos((xx / S) / 5.0 * np.pi * 2)
        arr = np.stack([ridge * 46, ridge * 48, ridge * 54], -1) * (0.85 if c.p else 1.0)
        out = over(out, clip(_img(arr), M))
        outer = (xx < x0 + (x1 - x0) * 0.2) if c.part[0] == "l" else (xx > x1 - (x1 - x0) * 0.2)
        hz = (((xx + yy) / S) % 18 < 9)
        cap = LI(outer.astype(np.float32)) if True else None
        out = over(out, clip(_img(np.where(hz[..., None], np.array((250, 204, 30), np.float32), np.array((24, 24, 26), np.float32))), ImageChops.multiply(cap, M)))
        out = over(out, bevel(M, 3.0, 0.4, 0.55))
        return over(out, gloss_top(c, M, 0.2, 1.6))
    if k == "base":
        # An attitude indicator: sky over ground, a banked horizon, a pitch ladder and a black bezel with bank marks.
        out = shadow_of(c, M, 5, 9, 0.55)
        bank = math.radians(-10)
        h = dy * math.cos(bank) - dx * math.sin(bank)
        sky = np.stack([60 + 0 * h, 140 + 0.2 * h, 214 + 0.25 * h], -1)
        ground = np.stack([150 - 0.3 * h, 92 - 0.2 * h, 46 - 0.1 * h], -1)
        arr = np.where((h < 0)[..., None], sky, ground)
        inner = LI(np.clip(106.5 - r, 0, 1))
        out = over(out, clip(_img(arr), inner))
        along = dx * math.cos(bank) + dy * math.sin(bank)
        line = (np.abs(h) < 1.3) * (r < 106)
        ladder = np.zeros_like(r)
        for off, half in ((-36, 22), (-18, 14), (18, 14), (36, 22)):
            ladder = np.maximum(ladder, (np.abs(h - off) < 1.0) * (np.abs(along) < half))
        out = over(out, paint(LI(np.maximum(line, ladder).astype(np.float32)), (255, 255, 255), 0.95))
        out = over(out, paint(LI(band(r, 106, 120.5)), (18, 18, 20), 1.0))
        marks = np.zeros_like(r)
        for a in (-150, -135, -120, -110, -100, -80, -70, -60, -45, -30):
            d = np.abs(((ang - a + 180) % 360) - 180)
            marks = np.maximum(marks, np.clip(1.4 - np.radians(d) * r + 0.5, 0, 1) * band(r, 109, 117))
        tri = CL.poly_mask(c, [(128, 128 - 106), (128 - 5, 128 - 117), (128 + 5, 128 - 117)], 1)
        out = over(out, paint(LI(marks), (240, 240, 244), 1.0))
        return over(out, paint(tri, (255, 186, 52), 1.0))
    # Stick: the top of a flight stick, ridged rubber grip, a red trigger and a little hat switch.
    grip = LI(np.clip(90.5 - r, 0, 1))
    out = shadow_of(c, grip, 6, 9, 0.6)
    shade = 0.78 + 0.22 * np.cos(np.radians(ang) * 14) * np.clip((r - 40) / 40, 0, 1)
    arr = np.stack([shade * 40, shade * 42, shade * 46], -1)
    out = over(out, clip(_img(arr), grip))
    out = over(out, bevel(grip, 4.0, 0.35, 0.6))
    trig = c.new()
    ImageDraw.Draw(trig).rounded_rectangle([(128 - 20) * S, (128 - 72) * S, (128 + 20) * S, (128 - 50) * S], radius=8 * S, fill=255)
    out = over(out, clip(grad(c.w, c.h, [(0, (250, 70, 56)), (1, (150, 16, 14))]), trig))
    out = over(out, gloss_top(c, trig, 0.4, 1.5, ins=0))
    hat = LI(np.clip(15 - r, 0, 1))
    out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.05, [(0, (170, 174, 184)), (1, (70, 72, 80))]), hat))
    for a in (0, 90, 180, 270):
        nub = c.new()
        x, y = 128 + 21 * math.cos(math.radians(a)), 128 + 21 * math.sin(math.radians(a))
        ImageDraw.Draw(nub).ellipse([(x - 4) * S, (y - 4) * S, (x + 4) * S, (y + 4) * S], fill=255)
        out = over(out, paint(nub, (120, 124, 132), 1.0))
    return CL.tone(out, 0.85) if c.p else out


# --------------------------------------------------------------------------------------------------- Spellbook
def m_spell(sk, c, M, hi, lo):
    k = c.kind
    dx, dy, r, ang = polar(c)
    if k in ("face", "l3", "dpad"):
        # Carved rune stones: rough grey stone with a hint of each element's colour.
        Mw = CL.wobble(M, 3.2, 30, CL._pseed(c, 7))
        n1, n2 = noise(c, 6, CL._pseed(c, 3)), noise(c, 2, CL._pseed(c, 4))
        tint = sk.sym_colors.get(c.part, (150, 150, 150))
        base = np.array(mixc((112, 112, 118), tint, 0.12), np.float32)
        arr = base[None, None, :] * (0.72 + 0.32 * n1 + 0.12 * n2)[..., None]
        out = shadow_of(c, Mw, 5, 8, 0.6)
        out = over(out, clip(_img(arr * (0.85 if c.p else 1.0)), Mw))
        out = over(out, bevel(Mw, 4.0, 0.35, 0.6))
        if c.p:
            out = over(out, paint(blur(Mw, 14), tint, 0.45))
        return out
    if k in ("sh1", "sh2", "small"):
        # Leather bookmarks with gold stitching.
        n1 = noise(c, 3, CL._pseed(c, 5))
        arr = np.array((112, 62, 34), np.float32)[None, None, :] * (0.8 + 0.3 * n1)[..., None]
        out = shadow_of(c, M, 4, 7, 0.55)
        out = over(out, clip(_img(arr * (0.82 if c.p else 1.0)), M))
        out = over(out, bevel(M, 3.0, 0.3, 0.55))
        st = CL._dashes(c, ring_of(shrink(M, 9), 1.6), 9, 0.55, 45)
        return over(out, paint(st, (232, 186, 92), 0.95))
    if k == "base":
        # A summoning circle: ink-blue disc, two glowing gold rings, rune marks and a six-pointed star.
        gold = (255, 206, 104)
        out = shadow_of(c, M, 5, 9, 0.5)
        out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.5, [(0, (24, 36, 56)), (1, (8, 12, 22))]), M))
        lines = np.maximum(band(r, 112, 115), band(r, 99.5, 101))
        runes = ang_ticks(ang, r, 15, 103, 110, 2.2) * ((np.floor(((ang + 7.5) % 360) / 15) % 3) != 1)
        dots = ang_ticks(ang, r, 15, 105.5, 107.5, 2.0, start=7.5)
        star = np.zeros_like(r)
        for rot in (-90, 90):
            pts = [(98 * math.cos(math.radians(rot + 120 * i)), 98 * math.sin(math.radians(rot + 120 * i))) for i in range(3)]
            for i in range(3):
                (ax, ay), (bx, by) = pts[i], pts[(i + 1) % 3]
                ex, ey = bx - ax, by - ay
                t = np.clip(((dx - ax) * ex + (dy - ay) * ey) / (ex * ex + ey * ey), 0, 1)
                d = np.hypot(dx - (ax + t * ex), dy - (ay + t * ey))
                star = np.maximum(star, np.clip(1.0 - d + 0.5, 0, 1))
        m = LI(np.maximum.reduce([lines, runes, dots, star * 0.8]))
        out = over(out, paint(blur(m, 6), gold, 0.7))
        return over(out, paint(m, gold, 1.0))
    # Stick: a crystal orb lit from within.
    orb = LI(np.clip(88.5 - r, 0, 1))
    out = paint(blur(orb, 16), (90, 210, 255), 0.55 if c.p else 0.35)
    out = over(out, shadow_of(c, orb, 6, 9, 0.5))
    out = over(out, clip(rgrad(c.w, c.h, c.cx * 0.92, c.cy * 0.9, c.w * 0.36,
                               [(0, (236, 252, 255)), (0.35, (120, 214, 250)), (0.8, (24, 96, 150)), (1, (8, 36, 70))]), orb))
    swirl = np.clip(0.5 + 0.5 * np.sin(np.radians(ang) * 3 + r / 9.0), 0, 1) * np.clip((80 - r) / 30, 0, 1) * 0.35
    out = over(out, paint(LI(swirl), (255, 255, 255), 0.6))
    hl = c.new()
    ImageDraw.Draw(hl).ellipse([(128 - 52) * S, (128 - 62) * S, (128 - 6) * S, (128 - 30) * S], fill=255)
    out = over(out, paint(blur(hl, 6), (255, 255, 255), 0.55))
    return over(out, paint(LI(band(r, 86, 89)), (200, 240, 255), 0.6))


# ------------------------------------------------------------------------------------------------- Hi-Fi Deck
def m_hifi(sk, c, M, hi, lo):
    k = c.kind
    dx, dy, r, ang = polar(c)
    if k in ("face", "l3"):
        # Machined aluminium caps with fine concentric rings and a small status lamp.
        g = 0.9 + 0.06 * np.cos(r * 2.4) + 0.1 * np.cos(np.radians(ang) * 2 + 0.6)
        arr = np.stack([g * 214, g * 216, g * 222], -1) * (0.88 if c.p else 1.0)
        out = shadow_of(c, M, 4, 7, 0.5)
        out = over(out, clip(_img(arr), M))
        out = over(out, paint(ring_of(M, 4.0), (90, 92, 100), 0.6))
        out = over(out, bevel(M, 3.0, 0.5, 0.45))
        col = sk.led_cols.get(c.part, (255, 150, 40))
        return over(out, led(c, 128, 128 - 70, 6.5, col, c.p))
    if k in ("dpad", "sh1"):
        return CL.MATS["brushed"](sk, c, M, (220, 222, 228), (128, 130, 140))
    if k == "sh2":
        # Walnut side cheeks.
        yy, xx = _grid(c)
        n1 = noise(c, 20, CL._pseed(c, 9))
        grain = 0.5 + 0.5 * np.sin((yy / S) * 0.9 + n1 * 9.0 + (xx / S) * 0.05)
        arr = np.array((92, 52, 28), np.float32)[None, None, :] * (0.75 + 0.35 * grain)[..., None]
        out = shadow_of(c, M, 4, 7, 0.55)
        out = over(out, clip(_img(arr * (0.85 if c.p else 1.0)), M))
        out = over(out, bevel(M, 3.0, 0.35, 0.55))
        return over(out, gloss_top(c, M, 0.22, 1.7))
    if k == "small":
        out = shadow_of(c, M, 3, 5, 0.5)
        out = over(out, clip(grad(c.w, c.h, [(0, (46, 46, 50)), (1, (18, 18, 20))]), M))
        return over(out, bevel(M, 2.0, 0.25 if c.p else 0.4, 0.5))
    if k == "base":
        # A VU meter ring: cream face, black scale with a red zone, black bezel.
        out = shadow_of(c, M, 5, 9, 0.5)
        out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy * 0.8, c.w * 0.55, [(0, (246, 236, 206)), (1, (198, 182, 140))]), M))
        scale = np.maximum(ang_ticks(ang, r, 10, 98, 108, 1.8, start=-150, sweep=120),
                           ang_ticks(ang, r, 30, 96, 108, 3.0, start=-150, sweep=120))
        arc = band(r, 107.5, 109) * ((ang >= -150) & (ang <= -30))
        red = band(r, 99, 108) * ((ang >= -60) & (ang <= -30))
        out = over(out, paint(LI(red), (214, 40, 30), 0.85))
        out = over(out, paint(LI(np.maximum(scale, arc)), (26, 24, 22), 1.0))
        out = over(out, paint(LI(band(r, 112, 120.5)), (20, 20, 22), 1.0))
        return over(out, paint(LI(band(r, 111, 112.5)), (160, 160, 166), 0.7))
    # Stick: a big volume knob, knurled skirt, brushed top and a white pointer.
    knob = LI(np.clip(92.5 - r, 0, 1))
    out = shadow_of(c, knob, 7, 10, 0.6)
    knurl = 0.7 + 0.3 * (np.cos(np.radians(ang) * 72) > 0)
    skirt = band(r, 74, 92.5)
    top = np.clip(74.5 - r, 0, 1)
    sheen = 0.82 + 0.14 * np.cos(np.radians(ang) * 2 - 0.5) + 0.04 * np.cos(r * 3.0)
    lum = skirt * knurl * 0.55 + top * sheen
    arr = np.stack([lum * 70, lum * 72, lum * 78], -1)
    out = over(out, clip(_img(arr), knob))
    out = over(out, bevel(LI(top), 2.5, 0.4, 0.5))
    ptr = (np.abs(dx) < 3.2) & (dy < -28) & (dy > -68)
    return over(out, paint(LI(ptr.astype(np.float32)), (250, 250, 250), 1.0))


for _n, _f in (("rally", m_rally), ("flightdeck", m_flight), ("spellbook", m_spell), ("hifi", m_hifi)):
    CL.MATS[_n] = _f


def noise(c, cell, seed, k=2.0):  # noqa: F811  (late binding to the library's cached noise)
    return CL._n(_Dummy, c, cell, seed, k)


# ------------------------------------------------------------------------------------------------------ skins
IDS = ["pad-rally-cockpit", "pad-flight-deck", "pad-spellbook", "pad-hifi-deck"]
TEXT = json.loads((HERE / "concept_skins_text.json").read_text(encoding="utf-8"))

_common = dict(stick_style="none", base_style="none", well_a=0)
CL.form(id="pad-rally-cockpit", name=TEXT["pad-rally-cockpit"]["name"]["en"], desc=TEXT["pad-rally-cockpit"]["desc"]["en"],
        cats=["material", "playful"], pro=True, featured=True, press="glow", opacity=0.95, backdrop=((26, 30, 38), (96, 104, 118)), scene=0,
        mat="rally", face="circle", dpad="key", sh="rect", small="pill", glyph="glow", sym_thick=1.0, sym_scale=0.86,
        P={"main": ((40, 42, 48), (12, 12, 14)), "shoulder": ((220, 224, 232), (120, 124, 134))},
        sym_colors={"cross": (90, 170, 255), "circle": (255, 70, 60), "square": (255, 150, 220), "triangle": (80, 230, 150)},
        mark_col=(255, 255, 255), swatch=["#202228", "#FF8018", "#5AAAFF", "#E62420"], **_common)
CL.form(id="pad-flight-deck", name=TEXT["pad-flight-deck"]["name"]["en"], desc=TEXT["pad-flight-deck"]["desc"]["en"],
        cats=["material", "retro"], pro=True, press="glow", opacity=0.95, backdrop=((30, 52, 84), (120, 160, 200)), scene=2,
        mat="flightdeck", face="squircle", dpad="key", sh="rect", small="rect", glyph="glow", sym_thick=0.95, sym_scale=0.74, mark_dy=-9,
        P={"main": ((96, 100, 108), (40, 42, 48))},
        sym_colors={"cross": (120, 220, 255), "circle": (120, 220, 255), "square": (120, 220, 255), "triangle": (120, 220, 255)},
        mark_col=(240, 240, 240), swatch=["#2E3036", "#FFBA34", "#78DCFF", "#3C8CD6"], **_common)
CL.form(id="pad-spellbook", name=TEXT["pad-spellbook"]["name"]["en"], desc=TEXT["pad-spellbook"]["desc"]["en"],
        cats=["ornate", "playful"], pro=False, featured=True, press="glow", opacity=0.96, backdrop=((14, 22, 36), (60, 74, 96)), scene=3,
        mat="spellbook", face="circle", dpad="arm", sh="rect", small="rect", glyph="glow", sym_thick=1.05, sym_scale=0.9,
        P={"main": ((140, 140, 146), (70, 70, 76))},
        sym_colors={"cross": (110, 210, 255), "circle": (255, 112, 60), "square": (120, 230, 120), "triangle": (255, 212, 90)},
        mark_col=(255, 220, 150), swatch=["#18243A", "#FFCE68", "#6ED2FF", "#703E22"], **_common)
CL.form(id="pad-hifi-deck", name=TEXT["pad-hifi-deck"]["name"]["en"], desc=TEXT["pad-hifi-deck"]["desc"]["en"],
        cats=["material", "clean"], pro=False, press="shrink", opacity=0.96, backdrop=((44, 36, 30), (150, 128, 104)), scene=1,
        mat="hifi", face="circle", dpad="capsule", sh="rect", small="pill", glyph="engrave", sym_thick=1.0, sym_scale=0.8, mark_dy=6,
        P={"main": ((214, 216, 222), (120, 122, 130))}, mark_col=(52, 54, 60),
        sym_colors={"l2": (246, 226, 190), "r2": (246, 226, 190), "start": (226, 228, 234), "select": (226, 228, 234)},
        led_cols={"cross": (80, 160, 255), "circle": (255, 70, 50), "square": (255, 150, 40), "triangle": (80, 230, 120)},
        swatch=["#D6D8DE", "#5C341C", "#F6ECCE", "#D62820"], **_common)

orig = CL.digest_of
_self = (Path(__file__).read_bytes() + (HERE / "concept_skins_text.json").read_bytes()).replace(b"\r\n", b"\n")
CL.digest_of = lambda text: hashlib.sha256((orig(text) + "|concept|").encode() + _self).hexdigest()


def main(argv):
    force = "--force" in argv
    only = set()
    sheet = None
    for i, a in enumerate(argv):
        if a == "--only":
            only = set(argv[i + 1].split(","))
        if a == "--sheet":
            sheet = argv[i + 1]
    mine = [s for s in CL.SKINS if s.id in IDS and (not only or s.id in only)]
    for s in mine:
        t = TEXT[s.id]
        for key, lim in (("name", 40), ("desc", 160)):
            assert sorted(t[key]) == sorted(LOCALES), (s.id, key)
            for lc in LOCALES:
                assert len(t[key][lc]) <= lim, (s.id, key, lc, len(t[key][lc]))
        lp = CL.SRC / s.id / "listing.json"
        lp.parent.mkdir(parents=True, exist_ok=True)
        old = json.loads(lp.read_text(encoding="utf-8")) if lp.is_file() else {}
        old["name"], old["description"] = t["name"], t["desc"]
        lp.write_text(json.dumps(old, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(("built   " if CL.build_skin(s, force) else "skipped ") + s.id, flush=True)
    if sheet:
        CL.contact_sheet(mine, sheet)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
