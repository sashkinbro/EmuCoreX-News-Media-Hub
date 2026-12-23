#!/usr/bin/env python3
"""EmuCore Heroes: one on-screen controller skin per hero of the EmuCore anime trailer (kit:emucore-heroes).

Procedural art (numpy + Pillow) drawn on top of the store controls library (scripts/build-store-controls.py), which
writes the PlayStation package, the label-free neutral package for Nintendo and Sega apps, cover and in-game mock.
Every material keeps the middle of a button calm and its brightness steady between the two press states, so the
labels other apps draw on the blank art stay readable in the skin's own labelColors.

Usage: python scripts/build-heroes-controls.py [--only id,id] [--force] [--sheet out.png]
Names and descriptions (18 locales): scripts/heroes_kit_text.json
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
KIT = "emucore-heroes"
LOCALES = ["en", "ar", "cs", "de", "es", "fa", "fr", "hi", "id", "it", "ja", "ko", "pl", "pt", "ru", "tr", "uk", "zh"]


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CL = _load("ecx_controls_lib", "build-store-controls.py")
S = CL.S
over, paint, clip, ring_of, shrink, blur, grad, rgrad, shift = CL.over, CL.paint, CL.clip, CL.ring_of, CL.shrink, CL.blur, CL.grad, CL.rgrad, CL.shift
lighten, darkc, mixc, shadow_of, bevel, gloss_top = CL.lighten, CL.darkc, CL.mixc, CL.shadow_of, CL.bevel, CL.gloss_top
LI, A, _img, _grid, _bb = CL.LI, CL.A, CL._img, CL._grid, CL._bb
mul = ImageChops.multiply
WHITE, BLACK = (255, 255, 255), (0, 0, 0)


# ---------------------------------------------------------------------------------------------------- helpers
def polar(c):
    yy, xx = _grid(c)
    dx, dy = (xx - c.cx) / S, (yy - c.cy) / S
    return dx, dy, np.hypot(dx, dy), np.degrees(np.arctan2(dy, dx))


def up(c):
    """Tile coordinates of every pixel in the frame of the "up" arrow, so d-pad art is lit along its own axis."""
    yy, xx = _grid(c)
    x, y = xx / S, yy / S
    return {"up": (x, y), "down": (256 - x, 256 - y), "right": (y, 256 - x), "left": (256 - y, x)}[c.dir]


def band(r, r0, r1, soft=0.8):
    return np.clip((r - r0) / soft + 0.5, 0, 1) * np.clip((r1 - r) / soft + 0.5, 0, 1)


def adiff(a, b):
    return np.abs((a - b + 180.0) % 360.0 - 180.0)


def seg_ring(ang, n, gap, start=0.0):
    """1 inside each of n equal ring segments, 0 in the `gap` degrees between them."""
    step = 360.0 / n
    a = (ang - start) % step
    return np.clip(np.minimum(a, step - a) - gap / 2.0 + 0.5, 0, 1)


def shape_mask(c, fn):
    m = c.new()
    fn(ImageDraw.Draw(m))
    return m


def ell(c, x, y, r):
    return shape_mask(c, lambda d: d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=255))


def poly(c, pts, soft=0):
    return CL.poly_mask(c, pts, soft)


def vlin(c, stops):
    return grad(c.w, c.h, stops)


def noise(sk, c, cell, seed, k=2.0):
    return CL._n(sk, c, cell, seed, k)


def bolt_head(c, x, y, r, col=(150, 152, 160)):
    m = ell(c, x, y, r)
    out = paint(blur(shift(m, 0, 1.2), 1.2), BLACK, 0.6)
    out = over(out, clip(rgrad(c.w, c.h, (x - r * 0.3) * S, (y - r * 0.4) * S, r * 1.6 * S, [(0, lighten(col, 0.5)), (1, darkc(col, 0.45))]), m))
    slot = shape_mask(c, lambda d: d.line([((x - r * 0.6) * S, (y + r * 0.3) * S), ((x + r * 0.6) * S, (y - r * 0.3) * S)], fill=255, width=int(1.6 * S)))
    return over(out, paint(slot, darkc(col, 0.7), 0.8))


def lamp(out, c, m, col, r=8, a=0.8, core=0.0):
    """A glowing shape: halo, body, optional white core."""
    out = over(out, paint(blur(m, r), col, a))
    out = over(out, paint(m, col))
    return over(out, paint(shrink(m, 1.2), WHITE, core)) if core else out


def box_uv(c, M):
    """Shoulder/small buttons: u = 0 at the outer end (left for L buttons), 1 at the inner end; v top to bottom."""
    yy, xx = _grid(c)
    x0, y0, x1, y1, *_ = _bb(M)
    u, v = (xx - x0) / max(1.0, x1 - x0), (yy - y0) / max(1.0, y1 - y0)
    return (1 - u if c.part in ("r1", "r2", "start") else u), v


# ------------------------------------------------------------------------------------------- X: charged gauntlets
CYAN = (40, 226, 255)


def m_gauntlet(sk, c, M, hi, lo):
    k = c.kind
    dx, dy, r, ang = polar(c)
    metal = vlin(c, [(0, (74, 84, 108)), (0.45, (34, 40, 56)), (1, (14, 17, 26))])
    glow_a = 1.0 if c.p else 0.55
    if k in ("face", "l3"):
        out = shadow_of(c, M, 5, 8, 0.55)
        out = over(out, clip(metal, M))
        out = over(out, bevel(M, 3.4, 0.5, 0.55))
        well = shrink(M, 15)
        out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.36, [(0, (16, 52, 70)), (0.75, (7, 20, 32)), (1, (4, 10, 18))]), well))
        rg = ring_of(well, 5.0)
        # the light ring is cut into the plates of a gauntlet core
        rg = mul(rg, LI(seg_ring(ang, 6, 7, 30)))
        out = lamp(out, c, rg, CYAN, 9, glow_a, 0.55 if c.p else 0.0)
        return over(out, gloss_top(c, M, 0.16, 2.4))
    if k == "dpad":
        u, v = up(c)
        out = shadow_of(c, M, 5, 7, 0.5)
        out = over(out, clip(metal, M))
        joints = np.clip(1.6 - np.abs(((v - 176) % 22) - 11), 0, 1) * (v > 164)
        out = over(out, paint(mul(LI(joints), shrink(M, 5)), BLACK, 0.75))
        out = over(out, bevel(M, 3.0, 0.45, 0.55))
        edge = mul(ring_of(shrink(M, 7), 3.0), LI(np.clip((150 - v) / 20, 0, 1)))
        return lamp(out, c, edge, CYAN, 6, glow_a)
    if k in ("sh1", "sh2", "small"):
        u, v = box_uv(c, M)
        out = shadow_of(c, M, 5, 7, 0.55)
        out = over(out, clip(metal, M))
        out = over(out, bevel(M, 3.2, 0.5, 0.55))
        if k != "small":
            # power slits at both ends, leaning towards the middle; the middle stays calm for the label
            yy, xx = _grid(c)
            x0, y0, x1, y1, *_ = _bb(M)
            h, hx = (y1 - y0) / S, np.abs(xx / S - 128)
            lean = hx + np.abs(yy / S - (y0 + y1) / 2 / S) * 0.45
            half = (x1 - x0) / 2 / S
            on = np.zeros_like(hx)
            for off in (26, 38):
                on = np.maximum(on, np.clip(2.9 - np.abs(lean - (half - off + h * 0.12)), 0, 1))
            on = on * (np.abs(yy / S - (y0 + y1) / 2 / S) < h * 0.27)
            out = lamp(out, c, mul(LI(on), shrink(M, 8)), CYAN, 6, glow_a)
        line = mul(ring_of(shrink(M, 7), 2.2), LI((np.abs(v - 0.5) > 0.3).astype(np.float32)))
        return lamp(out, c, line, CYAN, 5, glow_a * 0.8)
    if k == "base":
        out = shadow_of(c, M, 5, 9, 0.5)
        out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.5, [(0, (12, 24, 38)), (1, (5, 8, 14))]), M))
        plates = band(r, 101, 118) * seg_ring(ang, 8, 6, 22.5)
        pm = LI(plates)
        out = over(out, clip(metal, pm))
        out = over(out, bevel(pm, 2.2, 0.45, 0.5))
        x = np.maximum(np.clip(4.0 - np.abs(dx - dy) * 0.707, 0, 1), np.clip(4.0 - np.abs(dx + dy) * 0.707, 0, 1)) * band(r, 0, 95)
        out = lamp(out, c, LI(x * 0.9), CYAN, 9, 0.5)
        return lamp(out, c, LI(band(r, 95.5, 98)), CYAN, 6, 0.6)
    out = shadow_of(c, M, 7, 10, 0.6)
    out = over(out, clip(metal, M))
    out = over(out, bevel(M, 4.0, 0.5, 0.6))
    plates = LI(band(r, 52, 86) * seg_ring(ang, 6, 9, 0))
    out = over(out, clip(vlin(c, [(0, (96, 108, 134)), (1, (30, 36, 50))]), plates))
    out = over(out, bevel(plates, 2.6, 0.5, 0.55))
    out = lamp(out, c, LI(band(r, 43, 48)), CYAN, 8, glow_a)
    core = LI(np.clip(35 - r, 0, 1))
    out = over(out, paint(blur(core, 14), CYAN, glow_a))
    return over(out, clip(rgrad(c.w, c.h, c.cx * 0.97, c.cy * 0.95, c.w * 0.15, [(0, (236, 254, 255)), (0.45, CYAN), (1, (0, 92, 150))]), core))


# ------------------------------------------------------------------------------------------------- R: old katana
SILVER = (222, 228, 238)


def m_katana(sk, c, M, hi, lo):
    k = c.kind
    dx, dy, r, ang = polar(c)
    n1 = noise(sk, c, 15, 31, 1.5)
    gy, gx = np.gradient(n1)
    lum = np.clip(1.0 - (gx + gy) * 9.0, 0.6, 1.5) * (1.12 - 0.3 * (dy + 128) / 256)
    iron = _img(np.array((60, 63, 72), np.float32)[None, None, :] * lum[..., None] * (1.0 if not c.p else 0.92))
    if k in ("face", "l3"):
        # an iron sword guard (tsuba): hammered plate, silver rim, two small slots beside the middle
        out = shadow_of(c, M, 5, 8, 0.55)
        out = over(out, clip(iron, M))
        out = over(out, bevel(M, 3.4, 0.45, 0.55))
        rim = ring_of(shrink(M, 3), 5.0)
        out = over(out, clip(vlin(c, [(0, WHITE), (0.45, (150, 156, 170)), (0.55, (92, 98, 112)), (1, (206, 212, 224))]), rim))
        for x in (128 - 78, 128 + 78):
            slot = shape_mask(c, lambda d: d.rounded_rectangle([(x - 5) * S, (128 - 21) * S, (x + 5) * S, (128 + 21) * S], radius=5 * S, fill=255))
            out = over(out, paint(shift(slot, 0, 1.6), WHITE, 0.35))
            out = over(out, paint(slot, (8, 9, 12)))
        if c.p:
            out = over(out, paint(mul(blur(rim, 9), M), (200, 226, 255), 0.9))
            sweep = np.clip(1 - np.abs(dx - dy * 0.6) / 24, 0, 1) * band(r, 62, 100, 12)
            out = over(out, paint(mul(LI(sweep), M), WHITE, 0.6))
        return out
    if k == "dpad":
        # a blade: dark spine, polished edge along a wavy temper line
        u, v = up(c)
        out = shadow_of(c, M, 5, 7, 0.5)
        e = np.abs(u - 128)
        wave = 33 + 4.0 * np.sin(v / 8.0) + 2.0 * np.sin(v / 3.7 + 1.0)
        t = np.clip((e - wave) / 2.4 + 0.5, 0, 1)[..., None]
        body = np.stack([112 + 34 * (u < 128), 118 + 34 * (u < 128), 132 + 34 * (u < 128)], -1).astype(np.float32)
        arr = body * (1 - t) + np.array((236, 241, 248), np.float32) * t
        out = over(out, clip(_img(arr * (0.86 if c.p else 1.0)), M))
        out = over(out, bevel(M, 2.0, 0.6, 0.45))
        if c.p:
            out = over(out, paint(blur(mul(LI(t[..., 0]), M), 5), (190, 224, 255), 0.7))
        return over(out, paint(ring_of(M, 1.6), (24, 26, 32), 0.7))
    if k in ("sh1", "sh2", "small"):
        u, v = box_uv(c, M)
        out = shadow_of(c, M, 5, 7, 0.55)
        out = over(out, clip(vlin(c, [(0.1, (54, 56, 64)), (0.42, (24, 25, 30)), (1, (10, 10, 13))]), M))
        if k == "small":
            st = CL._dashes(c, ring_of(shrink(M, 8), 1.8), 9, 0.55, 45)
            out = over(out, bevel(M, 2.6, 0.35, 0.5))
            return over(out, paint(st, SILVER, 0.9 if c.p else 0.7))
        # the outer end is the wrapped grip (diamond openings), then a silver collar, then black lacquer
        yy, xx = _grid(c)
        hv = (yy / S)
        x0, y0, x1, y1, *_ = _bb(M)
        ux = u * (x1 - x0) / S
        cell = 22.0
        a = np.abs(((ux - 6) % cell) - cell / 2) / (cell / 2)
        b = np.abs(((hv - (y0 + y1) / 2 / S + cell / 2) % cell) - cell / 2) / (cell / 2)
        diamond = np.clip((0.62 - (a + b)) * 12, 0, 1)
        grip = LI((u < 0.195).astype(np.float32))
        wrap = np.array((70, 74, 88), np.float32)[None, None, :] * (0.75 + 0.35 * np.cos((ux + hv) * 1.6))[..., None]
        ray = np.array((214, 210, 196), np.float32)
        arr = wrap * (1 - diamond[..., None]) + ray * diamond[..., None]
        out = over(out, clip(_img(arr), mul(grip, M)))
        collar = mul(LI(((u >= 0.195) & (u < 0.235)).astype(np.float32)), M)
        out = over(out, clip(vlin(c, [(0.1, WHITE), (0.45, (150, 156, 170)), (1, (84, 90, 104))]), collar))
        if c.p:
            out = over(out, paint(mul(blur(collar, 10), M), (200, 226, 255), 0.9))
        out = over(out, bevel(M, 3.0, 0.35, 0.55))
        return over(out, gloss_top(c, M, 0.2, 2.0))
    if k == "base":
        # an ink circle drawn with one stroke of a dry brush
        out = shadow_of(c, M, 5, 9, 0.5)
        out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.5, [(0, (34, 36, 42)), (1, (12, 13, 16))]), M))
        a = (ang + 70) % 360.0
        t = a / 360.0
        w = 11.5 * (1 - 0.62 * t)
        streak = 0.86 + 0.5 * np.sin(r * 1.15 + 1.7 * np.sin(np.radians(a) * 2)) * np.clip(t * 1.5 - 0.25, 0, 1)
        on = band(r, 105 - w, 105 + w, 1.4) * (a < 338) * np.clip(streak - 0.2 * t, 0, 1) * np.clip((338 - a) / 10, 0, 1) * np.clip(a / 4, 0, 1)
        out = over(out, paint(LI(on), (232, 236, 244), 0.95))
        return over(out, paint(ring_of(M, 2.4), (120, 126, 140), 0.8))
    # the guard seen from the front: eight openings around the slot of the blade
    out = shadow_of(c, M, 7, 10, 0.6)
    petals = band(r, 46, 74, 1.4) * np.clip(9 - adiff(ang * 8, 0) / 13.0, 0, 1) * (np.cos(np.radians(ang) * 8) > -0.15)
    out = over(out, clip(iron, M))
    out = over(out, bevel(M, 4.0, 0.5, 0.6))
    pm = CL.soften(LI(petals), 2.5)
    out = over(out, paint(pm, (10, 11, 14), 0.95))
    out = over(out, paint(ImageChops.subtract(shift(ring_of(pm, 2.0), 0, 1.4), pm), SILVER, 0.5))
    out = over(out, clip(vlin(c, [(0, WHITE), (0.45, (150, 156, 170)), (0.55, (92, 98, 112)), (1, (206, 212, 224))]), LI(band(r, 87, 93))))
    hub = LI(band(r, 0, 32))
    out = over(out, clip(vlin(c, [(0.35, (238, 242, 250)), (0.65, (112, 118, 132))]), hub))
    out = over(out, bevel(hub, 2.4, 0.5, 0.5))
    blade = poly(c, [(121, 104), (135, 104), (135, 148), (128, 156), (121, 148)], 1)
    out = over(out, paint(blade, (18, 19, 24)))
    if c.p:
        out = over(out, paint(LI(band(r, 85, 95)), (200, 226, 255), 0.55))
    return out


# --------------------------------------------------------------------------------------------- A: pocket rocket
ORANGE, CREAM = (255, 122, 26), (255, 244, 226)


def flame(c, m, a=1.0):
    out = paint(blur(m, 10), (255, 96, 10), a)
    out = over(out, paint(blur(m, 3), (255, 170, 30), a))
    return over(out, paint(shrink(m, 2.5), (255, 246, 190), a))


def m_rocket(sk, c, M, hi, lo):
    k = c.kind
    dx, dy, r, ang = polar(c)
    orange = vlin(c, [(0, (255, 168, 78)), (0.5, ORANGE), (1, (206, 70, 6))])
    cream = vlin(c, [(0, (255, 252, 244)), (1, (238, 216, 184))])
    if c.p:
        cream = vlin(c, [(0, (255, 246, 214)), (1, (255, 218, 150))])
    if k in ("face", "l3"):
        out = shadow_of(c, M, 5, 8, 0.45)
        out = over(out, clip(orange, M))
        out = over(out, bevel(M, 3.6, 0.6, 0.4))
        well = LI(band(r, 0, 74))
        out = over(out, paint(LI(band(r, 74, 78)), (124, 40, 4), 0.85))
        out = over(out, clip(cream, well))
        if c.p:
            teeth = band(r, 79, 84 + 11 * (0.5 + 0.5 * np.cos(np.radians(ang) * 16)))
            out = over(out, mul_alpha(flame(c, LI(teeth)), M))
        else:
            for i in range(8):
                a = math.radians(22.5 + 45 * i)
                out = over(out, bolt_head(c, 128 + 88 * math.cos(a), 128 + 88 * math.sin(a), 5.2, (255, 214, 170)))
        return over(out, gloss_top(c, M, 0.25, 2.2))
    if k == "dpad":
        u, v = up(c)
        out = shadow_of(c, M, 5, 7, 0.42)
        out = over(out, clip(cream, M))
        nose = LI(np.clip(82 + 10 * ((u - 128) / 62) ** 2 - v + 0.5, 0, 1))
        out = over(out, clip(orange, mul(nose, M)))
        tail = LI(((v > 180) & (v < 194)).astype(np.float32))
        out = over(out, clip(orange, mul(tail, M)))
        if c.p:
            out = over(out, mul_alpha(flame(c, LI((np.clip((v - 198 - 6 * np.cos(u / 4.5)) / 3, 0, 1)))), M))
        out = over(out, bevel(M, 3.4, 0.55, 0.4))
        return over(out, paint(ring_of(M, 1.8), (124, 40, 4), 0.6))
    if k in ("sh1", "sh2", "small"):
        u, v = box_uv(c, M)
        out = shadow_of(c, M, 5, 7, 0.45)
        out = over(out, clip(cream, M))
        lim = 0.16 if k == "small" else 0.22
        nose = LI(np.clip((lim - 0.06 * ((v - 0.5) * 2) ** 2 - u) * 90 + 0.5, 0, 1))
        out = over(out, clip(orange, mul(nose, M)))
        for s0, s1 in ((0.80, 0.84), (0.865, 0.905)):
            out = over(out, clip(orange, mul(LI(((u > s0) & (u < s1)).astype(np.float32)), M)))
        if c.p:
            out = over(out, mul_alpha(flame(c, LI(np.clip((u - 0.93 - 0.02 * np.cos(v * 26)) * 60, 0, 1))), M))
        out = over(out, bevel(M, 3.4, 0.55, 0.4))
        out = over(out, paint(ring_of(M, 1.8), (124, 40, 4), 0.6))
        return over(out, gloss_top(c, M, 0.3, 2.0))
    if k == "base":
        # looking into the engine nozzle: steel rim, flame petals
        out = shadow_of(c, M, 5, 9, 0.5)
        out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.5, [(0, (92, 26, 4)), (0.6, (60, 18, 6)), (1, (26, 12, 10))]), M))
        ray = 0.5 + 0.5 * np.cos(np.radians(ang) * 18)
        pet = band(r, 72 + 14 * (1 - ray), 100, 5)
        out = over(out, paint(blur(LI(pet), 5), (255, 96, 10), 0.8))
        out = over(out, paint(LI(pet * ray), (255, 186, 60), 0.85))
        rim = LI(band(r, 101, 119.5))
        out = over(out, clip(vlin(c, [(0, (246, 246, 250)), (0.45, (150, 152, 162)), (0.55, (96, 98, 110)), (1, (206, 208, 216))]), rim))
        out = over(out, bevel(rim, 2.4, 0.4, 0.5))
        for i in range(12):
            a = math.radians(30 * i)
            out = over(out, bolt_head(c, 128 + 110 * math.cos(a), 128 + 110 * math.sin(a), 4.2))
        return out
    # an aviator goggle: leather rim, steel ring, amber glass
    out = shadow_of(c, M, 7, 10, 0.55)
    n1 = noise(sk, c, 3, 17)
    out = over(out, clip(_img(np.array((112, 60, 30), np.float32)[None, None, :] * (0.75 + 0.35 * n1)[..., None]), M))
    out = over(out, bevel(M, 3.6, 0.4, 0.55))
    st = band(r, 88.5, 90.4) * ((ang % 9) < 5)
    out = over(out, paint(LI(st), (250, 220, 170), 0.9))
    rim = LI(band(r, 68, 83))
    out = over(out, clip(vlin(c, [(0.1, (250, 250, 252)), (0.5, (128, 130, 142)), (0.9, (214, 216, 224))]), rim))
    out = over(out, bevel(rim, 2.4, 0.45, 0.5))
    glass = LI(band(r, 0, 68))
    g = [(0, (255, 226, 130)), (0.6, (255, 150, 30)), (1, (170, 60, 4))] if not c.p else [(0, (255, 250, 214)), (0.6, (255, 190, 60)), (1, (226, 92, 6))]
    out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy * 1.12, c.w * 0.3, g), glass))
    shine = (np.abs(dx + dy * 0.7 + 26) < 8) | (np.abs(dx + dy * 0.7 + 46) < 3.5)
    return over(out, paint(mul(LI(shine * band(r, 0, 60, 3)), glass), WHITE, 0.62))


def mul_alpha(im, m):
    im = im.copy()
    im.putalpha(mul(im.getchannel("A"), m))
    return im


# --------------------------------------------------------------------------------------------- V: moonlit scythe
VIOLET = (176, 92, 255)


def m_scythe(sk, c, M, hi, lo):
    k = c.kind
    dx, dy, r, ang = polar(c)
    night = vlin(c, [(0, (58, 44, 84)), (0.5, (30, 22, 48)), (1, (13, 9, 22))])
    ga = 1.0 if c.p else 0.6
    if k in ("face", "l3"):
        # a new moon: dark disc, a crescent of light that closes into a full ring when pressed
        out = paint(blur(M, 10), VIOLET, 0.55) if c.p else shadow_of(c, M, 5, 8, 0.55)
        out = over(out, clip(night, M))
        outer = np.clip(96 - r, 0, 1)
        inner = np.clip(np.hypot(dx - (0 if c.p else 4), dy + (0 if c.p else 14)) - (85 if c.p else 84), 0, 1)
        cres = LI(outer * inner)
        out = over(out, paint(mul(blur(cres, 9), M), VIOLET, ga))
        out = over(out, clip(rgrad(c.w, c.h, c.cx * 0.7, c.cy * 1.4, c.w * 0.8, [(0, (246, 232, 255)), (0.5, (196, 128, 255)), (1, (120, 40, 210))]), cres))
        return over(out, paint(ring_of(M, 1.8), (120, 90, 170), 0.7))
    if k == "dpad":
        u, v = up(c)
        out = shadow_of(c, M, 5, 7, 0.5)
        out = over(out, clip(night, M))
        edge = mul(M, ImageChops.invert(shift_dir(c, M, 11)))
        out = over(out, paint(mul(blur(edge, 7), M), VIOLET, ga))
        out = over(out, clip(vlin(c, [(0, (240, 220, 255)), (1, (150, 70, 240))]), edge))
        return over(out, paint(ring_of(M, 1.8), (110, 80, 160), 0.8))
    if k in ("sh1", "sh2", "small"):
        u, v = box_uv(c, M)
        out = shadow_of(c, M, 5, 7, 0.55)
        out = over(out, clip(night, M))
        out = over(out, bevel(M, 2.4, 0.35, 0.5))
        # the cutting edge of the scythe sweeps along the bottom and rises at the outer end
        curve = 0.86 - 0.62 * np.clip(1 - u / 0.34, 0, 1) ** 2.2 if k != "small" else 0.86 + 0 * u
        edge = mul(LI(np.clip((v - curve) * 40, 0, 1)), shrink(M, 1.5))
        out = over(out, paint(mul(blur(edge, 7), M), VIOLET, ga))
        out = over(out, clip(vlin(c, [(0.2, (214, 168, 255)), (0.6, (170, 84, 255)), (1, (110, 40, 214))]), edge))
        out = over(out, paint(mul(ring_of(edge, 1.6), shrink(M, 1.5)), (246, 236, 255), 0.9))
        return over(out, paint(ring_of(M, 1.8), (110, 80, 160), 0.8))
    if k == "base":
        # an eclipse: black sun, violet corona
        ray = 0.5 + 0.28 * np.sin(np.radians(ang) * 9 + 0.6) + 0.22 * np.sin(np.radians(ang) * 23 + 2.1)
        out = shadow_of(c, M, 5, 9, 0.5)
        out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.5, [(0, (4, 2, 8)), (0.8, (16, 8, 30)), (1, (24, 12, 44))]), M))
        cor = np.clip(1 - (r - 92) / (8 + 20 * ray), 0, 1) * (r > 91)
        out = over(out, paint(mul(LI(cor), M), VIOLET, 0.85))
        out = over(out, paint(LI(np.clip(91.5 - r, 0, 1)), (5, 3, 10), 0.92))
        out = lamp(out, c, LI(band(r, 90.5, 93.5)), (222, 184, 255), 5, 0.8)
        return over(out, paint(ring_of(M, 1.6), (110, 80, 160), 0.8))
    # the moon itself
    out = paint(blur(M, 14), VIOLET, 0.75 if c.p else 0.35)
    out = over(out, shadow_of(c, M, 6, 9, 0.45))
    top = (250, 240, 255) if c.p else (224, 206, 246)
    out = over(out, clip(rgrad(c.w, c.h, c.cx * 0.86, c.cy * 0.82, c.w * 0.46, [(0, top), (0.55, (164, 124, 220)), (1, (66, 36, 116))]), M))
    for x, y, q, a in ((98, 104, 17, 0.32), (150, 86, 10, 0.28), (158, 146, 22, 0.34), (108, 164, 12, 0.3), (72, 138, 8, 0.26), (134, 122, 7, 0.24), (126, 58, 7, 0.22), (188, 112, 8, 0.24)):
        m = ell(c, x, y, q)
        out = over(out, paint(m, (76, 44, 130), a))
        out = over(out, paint(mul(ring_of(m, 2.0), ImageChops.invert(shift(m, -1.6, -1.8))), (250, 240, 255), 0.45))
    return over(out, paint(ring_of(M, 2.2), (240, 226, 255), 0.35))


def shift_dir(c, m, d):
    """Shift against the arrow's right-hand side, so the lit edge is on the same side of every arrow."""
    x, y = {"up": (-d, -d * 0.2), "right": (d * 0.2, -d), "down": (d, d * 0.2), "left": (-d * 0.2, d)}[c.dir]
    return shift(m, x, y)


# ------------------------------------------------------------------------------------------------ C: the reactor
RED, HOT = (214, 34, 30), (255, 92, 36)


def m_reactor(sk, c, M, hi, lo):
    k = c.kind
    dx, dy, r, ang = polar(c)
    red = vlin(c, [(0, (236, 62, 50)), (0.5, (168, 24, 24)), (1, (92, 8, 12))])
    dark = vlin(c, [(0, (50, 46, 50)), (1, (18, 15, 18))])
    n1 = noise(sk, c, 9, 44)
    wear = LI(np.clip((n1 - 0.78) * 3, 0, 1))
    hot = HOT if c.p else (150, 30, 20)
    if k in ("face", "l3"):
        out = shadow_of(c, M, 6, 8, 0.55)
        out = over(out, clip(red, M))
        out = over(out, paint(mul(wear, M), (60, 6, 8), 0.35))
        out = over(out, bevel(M, 4.2, 0.5, 0.6))
        size = 79 if k == "l3" else 72  # room for five-letter labels (HOME, TOUCH) on the neutral art
        well = CL.face_shape(c, "octagon", size)
        out = over(out, paint(CL.face_shape(c, "octagon", size + 5), (30, 4, 6), 0.95))
        out = over(out, clip(dark, well))
        rg = ring_of(well, 4.0)
        out = lamp(out, c, rg, hot, 9 if c.p else 3, 1.0 if c.p else 0.5)
        if c.p:
            out = over(out, paint(rg, (255, 220, 150), 0.6))
        for i in range(4):
            a = math.radians(45 + 90 * i)
            out = over(out, bolt_head(c, 128 + 88 * math.cos(a), 128 + 88 * math.sin(a), 6.0))
        return out
    if k == "dpad":
        u, v = up(c)
        out = shadow_of(c, M, 6, 8, 0.55)
        out = over(out, clip(red, M))
        out = over(out, paint(mul(wear, M), (60, 6, 8), 0.35))
        out = over(out, bevel(M, 4.0, 0.5, 0.6))
        inner = shrink(M, 13)
        out = over(out, clip(dark, inner))
        return lamp(out, c, ring_of(inner, 3.0), hot, 7 if c.p else 3, 1.0 if c.p else 0.4)
    if k in ("sh1", "sh2", "small"):
        u, v = box_uv(c, M)
        yy, xx = _grid(c)
        out = shadow_of(c, M, 6, 8, 0.55)
        out = over(out, clip(red, M))
        out = over(out, paint(mul(wear, M), (60, 6, 8), 0.35))
        out = over(out, bevel(M, 4.0, 0.5, 0.6))
        if k == "small":
            inner = shrink(M, 10)
            out = over(out, clip(dark, inner))
            return lamp(out, c, ring_of(inner, 2.6), hot, 6 if c.p else 3, 1.0 if c.p else 0.4)
        # vents at both ends that glow when the engine is pushed; dark name plate in the middle
        plate = mul(LI(((u > 0.27) & (u < 0.73)).astype(np.float32)), shrink(M, 13))
        plate = CL.soften(plate, 3)
        out = over(out, paint(CL.grow(plate, 3), (30, 4, 6), 0.95))
        out = over(out, clip(dark, plate))
        slots = (((yy / S) % 13) < 6.4) * (((u > 0.075) & (u < 0.215)) | ((u > 0.785) & (u < 0.925)))
        sm = mul(CL.soften(LI(slots.astype(np.float32)), 1.6), shrink(M, 14))
        out = over(out, paint(sm, (22, 4, 5)))
        if c.p:
            out = over(out, paint(blur(sm, 8), HOT, 0.9))
            out = over(out, paint(sm, (255, 196, 96), 0.95))
        else:
            out = over(out, paint(shrink(sm, 1.2), (150, 30, 14), 0.75))
        return lamp(out, c, ring_of(plate, 2.4), hot, 6 if c.p else 3, 1.0 if c.p else 0.4)
    if k == "base":
        out = shadow_of(c, M, 6, 9, 0.55)
        out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.5, [(0, (52, 10, 8)), (0.7, (26, 8, 8)), (1, (12, 8, 9))]), M))
        plates = LI(band(r, 92, 119) * seg_ring(ang, 6, 9, 0))
        out = over(out, clip(red, plates))
        out = over(out, bevel(plates, 3.4, 0.5, 0.6))
        for i in range(6):
            a = math.radians(30 + 60 * i)
            out = over(out, bolt_head(c, 128 + 105.5 * math.cos(a), 128 + 105.5 * math.sin(a), 5.6))
        return lamp(out, c, LI(band(r, 86, 89)), HOT, 8, 0.8)
    # the reactor core: hexagonal cells behind a heavy ring
    out = shadow_of(c, M, 7, 10, 0.6)
    out = over(out, clip(dark, M))
    out = over(out, bevel(M, 4.2, 0.45, 0.6))
    for i in range(6):
        a = math.radians(60 * i)
        out = over(out, bolt_head(c, 128 + 82 * math.cos(a), 128 + 82 * math.sin(a), 5.2))
    core = LI(band(r, 0, 66))
    out = over(out, paint(blur(core, 12), HOT, 1.0 if c.p else 0.6))
    stops = [(0, (255, 250, 214)), (0.35, (255, 176, 70)), (0.75, (240, 60, 26)), (1, (130, 12, 12))]
    if c.p:
        stops = [(0, WHITE), (0.45, (255, 220, 130)), (0.85, (255, 104, 40)), (1, (190, 30, 16))]
    out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.27, stops), core))
    q = 24.0  # hexagon lattice: distance to the nearest cell border
    gx, gy = dx / q, dy / (q * math.sqrt(3))
    ax, ay = gx - np.round(gx), (gy - np.round(gy)) * math.sqrt(3)
    bx, by = gx - np.floor(gx) - 0.5, (gy - np.floor(gy) - 0.5) * math.sqrt(3)
    near = np.hypot(ax, ay) < np.hypot(bx, by)
    hx, hy = np.where(near, ax, bx), np.where(near, ay, by)
    hexd = np.maximum(np.abs(hx), np.abs(hx) * 0.5 + np.abs(hy) * 0.866)
    out = over(out, paint(mul(LI(np.clip((hexd - 0.44) * q / 1.2, 0, 1)), core), (84, 8, 8), 0.8))
    return over(out, clip(vlin(c, [(0.15, (190, 190, 198)), (0.85, (54, 52, 60))]), LI(band(r, 65, 70))))


# -------------------------------------------------------------------------------------------- D: candy clones
PINK, MINT, PLUM = (255, 96, 168), (92, 236, 200), (84, 16, 62)
TEN = [(255, 96, 168), (255, 140, 110), (255, 190, 90), (250, 230, 110), (170, 236, 120), (92, 236, 200), (96, 206, 250), (120, 160, 255), (176, 134, 255), (236, 120, 236)]


def small_copy(M, c, f, dx=0, dy=0):
    w, h = int(M.width * f), int(M.height * f)
    m = Image.new("L", M.size, 0)
    m.paste(M.resize((w, h), Image.LANCZOS), (int((M.width - w) / 2 + dx * S), int((M.height - h) / 2 + dy * S)))
    return m


def m_clones(sk, c, M, hi, lo):
    k = c.kind
    dx, dy, r, ang = polar(c)
    if k in ("face", "l3"):
        # the button and its two clones, stepping out from behind it when pressed
        col = {"cross": (150, 200, 255), "circle": (255, 160, 196), "square": (255, 208, 130), "triangle": (140, 240, 208)}.get(c.part, (226, 190, 255))
        B = small_copy(M, c, 0.88)
        d = 13 if c.p else 8
        out = shadow_of(c, B, 5, 8, 0.35)
        out = over(out, paint(small_copy(M, c, 0.86, -d, 1.5), PINK, 0.85))
        out = over(out, paint(small_copy(M, c, 0.86, d, 1.5), MINT, 0.9))
        out = over(out, clip(vlin(c, [(0.1, lighten(col, 0.55)), (0.9, col)]), B))
        out = over(out, paint(ring_of(B, 6.5), WHITE, 0.96))
        out = over(out, paint(ring_of(B, 1.6), darkc(col, 0.35), 0.6))
        hl = shape_mask(c, lambda q: q.arc([(128 - 64) * S, (128 - 64) * S, (128 + 64) * S, (128 + 64) * S], 200, 262, fill=255, width=int(7 * S)))
        return over(out, paint(blur(hl, 1.0), WHITE, 0.85))
    if k == "dpad":
        u, v = up(c)
        out = shadow_of(c, M, 5, 7, 0.35)
        out = over(out, clip(vlin(c, [(0, lighten(MINT, 0.4 if not c.p else 0.15)), (1, darkc(MINT, 0.06 if not c.p else 0.14))]), M))
        cuff = np.clip(v - 186, 0, 1)
        rib = np.where((np.floor(u / 5.5) % 2 == 0)[..., None], np.array(PINK, np.float32), np.array((255, 236, 244), np.float32))
        out = over(out, clip(_img(rib), mul(LI(cuff), M)))
        out = over(out, paint(mul(LI(band(v, 183, 186)), M), PLUM, 0.35))
        out = over(out, bevel(M, 3.2, 0.6, 0.28))
        return over(out, paint(ring_of(M, 3.2), WHITE, 0.95))
    if k in ("sh1", "sh2", "small"):
        u, v = box_uv(c, M)
        base = MINT if k != "small" else PINK
        lite = lighten(base, 0.42 if not c.p else 0.2)
        out = shadow_of(c, M, 5, 7, 0.35)
        out = over(out, clip(vlin(c, [(0.1, lite), (0.9, lighten(base, 0.08) if k != "small" else lighten(base, 0.22))]), M))
        if k != "small":
            # bomber jacket cuffs: knitted pink and white ribs at both ends
            yy, xx = _grid(c)
            rib = np.where((np.floor(yy / S / 6) % 2 == 0)[..., None], np.array(PINK, np.float32), np.array((255, 236, 244), np.float32))
            for on in ((u < 0.13), (u > 0.87)):
                out = over(out, clip(_img(rib), mul(LI(on.astype(np.float32)), M)))
            seam = band(u * 100, 13, 14.2, 0.5) + band(u * 100, 85.8, 87, 0.5)
            out = over(out, paint(mul(LI(seam), M), PLUM, 0.35))
        out = over(out, bevel(M, 3.2, 0.6, 0.28))
        out = over(out, paint(ring_of(M, 3.4), WHITE, 0.95))
        return over(out, gloss_top(c, M, 0.4, 2.4))
    if k == "base":
        # ten candies, one for each of the systems this hero copies
        out = shadow_of(c, M, 5, 9, 0.4)
        out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.5, [(0, (255, 236, 246)), (0.75, (255, 214, 232)), (1, (250, 190, 218))]), M))
        out = over(out, paint(ring_of(M, 4.0), WHITE, 0.95))
        for i, col in enumerate(TEN):
            a = math.radians(-90 + 36 * i)
            x, y = 128 + 101 * math.cos(a), 128 + 101 * math.sin(a)
            m = ell(c, x, y, 11.5)
            out = over(out, paint(blur(shift(m, 0, 2.5), 2.5), PLUM, 0.35))
            out = over(out, clip(rgrad(c.w, c.h, (x - 3) * S, (y - 4) * S, 18 * S, [(0, lighten(col, 0.6)), (1, col)]), m))
            out = over(out, paint(ell(c, x - 3.5, y - 4.5, 2.8), WHITE, 0.9))
        return out
    # a bubble gum bubble with a star hair clip
    out = shadow_of(c, M, 7, 10, 0.42)
    a0 = (255, 206, 228) if not c.p else (255, 178, 212)
    out = over(out, clip(rgrad(c.w, c.h, c.cx * 0.8, c.cy * 0.72, c.w * 0.52, [(0, a0), (0.55, (255, 122, 184)), (1, (214, 44, 128))]), M))
    out = over(out, paint(blur(mul(ring_of(M, 9), LI(np.clip((dy + 20) / 90, 0, 1))), 4), (255, 224, 240), 0.8))
    st = poly(c, [(128 + (44 if i % 2 == 0 else 20) * math.cos(math.radians(-90 + 36 * i)), 130 + (44 if i % 2 == 0 else 20) * math.sin(math.radians(-90 + 36 * i))) for i in range(10)], 5)
    out = over(out, paint(blur(shift(st, 0, 3), 3), PLUM, 0.45))
    out = over(out, clip(vlin(c, [(0.3, (255, 250, 200)), (0.7, (255, 206, 70))]), st))
    out = over(out, bevel(st, 2.2, 0.6, 0.3))
    hl = shape_mask(c, lambda q: q.ellipse([(128 - 62) * S, (128 - 72) * S, (128 - 18) * S, (128 - 46) * S], fill=255))
    return over(out, paint(blur(hl.rotate(24, center=(88 * S, 69 * S)), 3), WHITE, 0.85))


# ---------------------------------------------------------------------------------------------- H: gone already
VOLT = (255, 210, 24)
BOLT = [(140, 60), (92, 138), (122, 138), (108, 200), (168, 112), (136, 112), (156, 60)]


def arc_ring(c, r0, amp, seed, width, n=36):
    rnd = np.random.default_rng(seed)
    pts = []
    for i in range(n + 1):
        a = math.radians(i * 360.0 / n)
        rr = r0 + (rnd.random() * 2 - 1) * amp if i < n else None
        pts.append((a, rr))
    pts[-1] = (pts[-1][0], pts[0][1])
    return shape_mask(c, lambda d: d.line([((128 + rr * math.cos(a)) * S, (128 + rr * math.sin(a)) * S) for a, rr in pts], fill=255, width=int(width * S), joint="curve"))


def m_volt(sk, c, M, hi, lo):
    k = c.kind
    dx, dy, r, ang = polar(c)
    yy, xx = _grid(c)
    yellow = vlin(c, [(0.05, (255, 240, 130)), (0.5, VOLT), (1, (240, 160, 0))])
    if k in ("face", "l3"):
        out = paint(blur(M, 10), (255, 236, 120), 0.9) if c.p else shadow_of(c, M, 5, 7, 0.45)
        out = over(out, paint(M, (20, 18, 14)))
        B = shrink(M, 7)
        out = over(out, clip(yellow, B))
        # speed lines torn out of the trailing side
        rows = np.floor(yy / S / 9)
        ln = (np.sin(rows * 12.9898) * 43758.5453) % 1.0
        x0 = _bb(B)[0] / S
        streak = ((yy / S) % 9 < 3.2) * (xx / S < x0 + 12 + 30 * ln)
        out = over(out, paint(mul(LI(streak.astype(np.float32)), B), (20, 18, 14), 0.92))
        out = over(out, bevel(B, 3.0, 0.6, 0.3))
        if c.p:
            out = over(out, paint(ring_of(B, 5), WHITE, 0.95))
        return out
    if k == "dpad":
        u, v = up(c)
        out = paint(blur(M, 9), (255, 236, 120), 0.85) if c.p else shadow_of(c, M, 5, 7, 0.45)
        out = over(out, paint(M, (20, 18, 14)))
        B = shrink(M, 7)
        out = over(out, clip(yellow, B))
        ln = (np.sin(np.floor(u / 9) * 12.9898) * 43758.5453) % 1.0
        streak = ((u % 9) < 3.2) * (v > 206 - 24 * ln)
        out = over(out, paint(mul(LI(streak.astype(np.float32)), B), (20, 18, 14), 0.92))
        out = over(out, bevel(B, 3.0, 0.6, 0.3))
        return over(out, paint(ring_of(B, 4), WHITE, 0.95)) if c.p else out
    if k in ("sh1", "sh2", "small"):
        u, v = box_uv(c, M)
        out = paint(blur(M, 9), (255, 236, 120), 0.85) if c.p else shadow_of(c, M, 5, 7, 0.45)
        out = over(out, paint(M, (20, 18, 14)))
        B = shrink(M, 6)
        out = over(out, clip(yellow, B))
        if k != "small":
            # windbreaker chevrons at the inner end, pointing where H is already gone
            w = np.abs(v - 0.5) * 0.16
            for s0 in (0.80, 0.87, 0.94):
                on = np.clip((0.017 - np.abs(u + w - s0)) * 160, 0, 1)
                out = over(out, paint(mul(LI(on), B), (20, 18, 14), 0.95))
        out = over(out, bevel(B, 2.8, 0.6, 0.3))
        out = over(out, gloss_top(c, B, 0.4, 2.2))
        return over(out, paint(ring_of(B, 4), WHITE, 0.95)) if c.p else out
    if k == "base":
        out = shadow_of(c, M, 5, 9, 0.5)
        out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy, c.w * 0.5, [(0, (44, 40, 30)), (1, (14, 13, 12))]), M))
        out = over(out, paint(ring_of(M, 4.5), VOLT, 1.0))
        a1, a2 = arc_ring(c, 100, 8, 5, 3.4), arc_ring(c, 97, 9, 11, 2.0)
        out = over(out, paint(blur(a2, 4), VOLT, 0.7))
        out = over(out, paint(a2, (255, 226, 110), 0.75))
        out = over(out, paint(blur(a1, 7), VOLT, 0.95))
        return over(out, paint(a1, (255, 250, 214)))
    # the wraparound shades: black glass, a hard glare and a golden bolt
    out = shadow_of(c, M, 7, 10, 0.6)
    if c.p:
        out = over(out, paint(blur(M, 12), VOLT, 0.8))
    out = over(out, clip(rgrad(c.w, c.h, c.cx, c.cy * 0.7, c.w * 0.5, [(0, (76, 74, 78)), (0.6, (26, 25, 28)), (1, (8, 8, 10))]), M))
    out = over(out, paint(ring_of(M, 6), VOLT))
    out = over(out, bevel(M, 3.0, 0.5, 0.5))
    glare = ((dx + dy * 0.55 > -62) & (dx + dy * 0.55 < -42)) | ((dx + dy * 0.55 > -34) & (dx + dy * 0.55 < -28))
    out = over(out, paint(LI(glare * band(r, 0, 84, 2)), WHITE, 0.28))
    b = poly(c, BOLT, 2)
    out = over(out, paint(blur(b, 9), VOLT, 1.0 if c.p else 0.6))
    return over(out, clip(vlin(c, [(0.2, (255, 252, 210)), (0.7, VOLT)]), b))


_face_shape = CL.face_shape


def face_shape(c, name, R):
    """Adds "guard": the four-lobed outline of an old sword guard."""
    if name != "guard" or R <= 0:
        return _face_shape(c, name, R)
    pts = []
    for i in range(240):
        a = math.radians(i * 1.5)
        rr = R * (0.885 + 0.125 * abs(math.cos(a * 2)) ** 0.55)
        pts.append((128 + rr * math.cos(a), 128 + rr * math.sin(a)))
    return CL.poly_mask(c, pts, 2.5)


CL.face_shape = face_shape

for _n, _f in (("gauntlet", m_gauntlet), ("katana", m_katana), ("rocket", m_rocket), ("scythe", m_scythe), ("reactor", m_reactor), ("clones", m_clones), ("volt", m_volt)):
    CL.MATS[_n] = _f


# ------------------------------------------------------------------------------------------------------ skins
TEXT_FILE = HERE / "heroes_kit_text.json"
TEXT = json.loads(TEXT_FILE.read_text(encoding="utf-8"))["controls"]
_c = dict(stick_style="none", base_style="none", well_a=0, scene=0)


def hero(id, pro, cats, **kw):
    # Registered in English; the 18-locale texts are written to listing.json before the build.
    CL.kit(KIT, id, TEXT[id]["name"]["en"], TEXT[id]["description"]["en"], cats, pro, **{**_c, **kw})


def ink(face, rest, dpad=None):
    d = {p: rest for p in ("l1", "l2", "r1", "r2", "l3", "r3", "start", "select")}
    d.update({p: face for p in CL.FACE + ["l3", "r3"]})
    d.update({"dpad_" + p: dpad or rest for p in CL.DIRS})
    return d


hero("pad-hero-x", False, ["neon"], featured=True, press="glow", opacity=0.95, backdrop=((8, 14, 30), (24, 74, 104)), scene=2,
     mat="gauntlet", face="hexf", dpad="house", sh="chamfer", small="chamfer", glyph="glow", sym_thick=1.0, sym_scale=0.88,
     P={"main": ((74, 84, 108), (14, 17, 26))}, sym_colors=ink((140, 240, 255), (140, 240, 255)), mark_col=(140, 240, 255), swatch=["#0E111A", "#28E2FF", "#4A546C", "#EAFEFF"])
hero("pad-hero-r", False, ["material"], press="shrink", opacity=0.96, backdrop=((26, 28, 34), (110, 116, 130)), scene=1,
     mat="katana", face="guard", dpad="blade", sh="rect", small="rect", glyph="emboss", sym_thick=0.95, sym_scale=0.84,
     P={"main": ((90, 94, 104), (20, 21, 26))}, sym_colors=ink((236, 240, 248), (236, 240, 248), (24, 26, 34)), mark_col=(236, 240, 248), swatch=["#17181C", "#DEE4EE", "#3E4048", "#7C8496"])
hero("pad-hero-a", False, ["playful"], press="spring", opacity=0.97, backdrop=((120, 44, 8), (255, 170, 80)), scene=1,
     mat="rocket", face="circle", dpad="house", sh="pill", small="pill", glyph="solid", sym_thick=1.05, sym_scale=0.82,
     P={"main": (CREAM, ORANGE)}, sym_colors=ink((92, 28, 2), (92, 28, 2)), mark_col=(92, 28, 2), swatch=["#FF7A1A", "#FFF4E2", "#703C1E", "#FFC23C"])
hero("pad-hero-v", True, ["neon", "ornate"], press="glow", opacity=0.95, backdrop=((12, 6, 26), (70, 32, 116)), scene=3,
     mat="scythe", face="circle", dpad="fang", sh="rect", small="hexbar", glyph="glow", sym_thick=0.95, sym_scale=0.84,
     P={"main": ((58, 44, 84), (13, 9, 22))}, sym_colors=ink((214, 170, 255), (222, 190, 255)), mark_col=(214, 170, 255), swatch=["#0D0916", "#B05CFF", "#3A2C54", "#F0DCFF"])
hero("pad-hero-c", True, ["material"], press="shrink", opacity=0.97, backdrop=((30, 8, 8), (120, 30, 20)), scene=0,
     mat="reactor", face="octagon", dpad="clip", sh="chamfer", small="chamfer", glyph="glow", sym_thick=1.0, sym_scale=0.72,
     P={"main": ((236, 62, 50), (92, 8, 12))}, sym_colors=ink((255, 196, 140), (255, 196, 140)), mark_col=(255, 196, 140), swatch=["#A81818", "#FF5C24", "#32292C", "#FFE6A0"])
hero("pad-hero-d", False, ["playful", "sweet"], featured=True, press="spring", opacity=0.97, backdrop=((255, 150, 196), (150, 240, 214)), scene=1,
     mat="clones", face="circle", dpad="capsule", sh="pill", small="pill", glyph="solid", sym_thick=1.05, sym_scale=0.82,
     P={"main": (PINK, MINT)}, sym_colors=ink((104, 16, 72), (84, 16, 62)), mark_col=(84, 16, 62), swatch=["#FF60A8", "#5CECC8", "#FFD6E8", "#FFCE46"])
hero("pad-hero-h", True, ["playful"], press="grow", opacity=0.97, backdrop=((26, 22, 10), (150, 112, 10)), scene=2,
     mat="volt", face="slash", dpad="spike", sh="slant", small="slant", glyph="solid", sym_thick=1.1, sym_scale=0.84,
     P={"main": (VOLT, (30, 26, 14))}, sym_colors=ink((22, 18, 10), (22, 18, 10)), mark_col=(22, 18, 10), swatch=["#FFD218", "#14120E", "#FFFAD6", "#F0A000"])
IDS = ["pad-hero-x", "pad-hero-r", "pad-hero-a", "pad-hero-v", "pad-hero-c", "pad-hero-d", "pad-hero-h"]

PUBLISHED = "2026-12-23T12:00:00Z"
_listing_of, _digest_of = CL.listing_of, CL.digest_of
CL.listing_of = lambda skin: {**_listing_of(skin), "publishedAt": PUBLISHED}
_self = (Path(__file__).read_bytes() + TEXT_FILE.read_bytes()).replace(b"\r\n", b"\n")
CL.digest_of = lambda text: hashlib.sha256((_digest_of(text) + "|heroes|").encode() + _self).hexdigest()


def main(argv):
    force, only, sheet = "--force" in argv, set(), None
    for i, a in enumerate(argv):
        if a == "--only":
            only = set(argv[i + 1].split(","))
        if a == "--sheet":
            sheet = argv[i + 1]
    mine = [s for s in CL.SKINS if s.id in IDS and (not only or s.id in only)]
    for s in mine:
        t = TEXT[s.id]
        for key, lim in (("name", 40), ("description", 160)):
            assert sorted(t[key]) == sorted(LOCALES), (s.id, key)
            for lc in LOCALES:
                assert 0 < len(t[key][lc]) <= lim, (s.id, key, lc, len(t[key][lc]))
        lp = CL.SRC / s.id / "listing.json"
        lp.parent.mkdir(parents=True, exist_ok=True)
        old = json.loads(lp.read_text(encoding="utf-8")) if lp.is_file() else {}
        old["name"], old["description"] = t["name"], t["description"]
        lp.write_text(json.dumps(old, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(("built   " if CL.build_skin(s, force) else "skipped ") + s.id, flush=True)
    if sheet:
        CL.contact_sheet(mine, sheet)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
