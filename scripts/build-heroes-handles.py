#!/usr/bin/env python3
"""EmuCore Heroes: one game-menu handle per hero of the EmuCore anime trailer (kit:emucore-heroes).

Procedural art on top of the handle library (scripts/build-store-handles.py), which writes the packages and previews.
Every handle is an object the hero carries: idle at rest, active while it is pulled.

Usage: python scripts/build-heroes-handles.py [--only id,id] [--force]
Names and descriptions (18 locales): scripts/heroes_kit_text.json
"""
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KIT = "emucore-heroes"


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


HL = _load("ecx_handles_lib", "build-store-handles.py")
W, H, CY, WHITE, BLACK = HL.W, HL.H, HL.CY, HL.WHITE, HL.BLACK
hexc, mixc, ramp, smooth = HL.hexc, HL.mixc, HL.ramp, HL.smooth
sd_box, sd_circle, sd_seg, sd_path, sd_poly, sparkle, vnoise = HL.sd_box, HL.sd_circle, HL.sd_seg, HL.sd_path, HL.sd_poly, HL.sparkle, HL.vnoise


def metal(cv, d, stops, x0, x1, bevel=2.4, amt=0.5):
    cv.put(ramp((cv.X - x0) / (x1 - x0), stops), cv.cov(d))
    cv.bevel(d, bevel, amt)


def screw(cv, x, y, r=2.6):
    d = sd_circle(cv, x, y, r)
    cv.put(BLACK, cv.cov(sd_circle(cv, x, y + 0.9, r + 0.6)) * 0.5)
    cv.put(ramp((cv.Y - y + r) / (2 * r), [(0, "#E8EAF0"), (1, "#70747E")]), cv.cov(d))
    cv.put(BLACK, cv.cov(sd_seg(cv, x - r * 0.55, y + r * 0.3, x + r * 0.55, y - r * 0.3, 0.35)) * 0.7)


# --------------------------------------------------------------------------------------------------- X: gauntlet core
def sk_gauntlet(cv, p):
    e = 7 * p
    cyan = hexc("#28E2FF")
    x0 = W - 40 - e
    pts = [(W + 3, CY - 104), (x0 + 22, CY - 104), (x0 + 6, CY - 78), (x0 + 6, CY - 44), (x0 - 4, CY - 30), (x0 - 4, CY + 30),
           (x0 + 6, CY + 44), (x0 + 6, CY + 78), (x0 + 22, CY + 104), (W + 3, CY + 104)]
    d = sd_poly(cv, pts) - 2.0
    if p:
        cv.glow(d, cyan, 7, 0.5)
    cv.shadow(d)
    metal(cv, d, [(0, "#566180"), (0.45, "#2A3144"), (1, "#10131C")], x0, W, 3.2, 0.55)
    for s in (-1, 1):  # layered plates with a lit gap between them
        gap = sd_path(cv, [(x0 + 8, CY + s * 45), (W - 14, CY + s * 45), (W, CY + s * 56)], 1.5)
        cv.put(BLACK, cv.cov(np.maximum(gap - 1.2, d + 1.5)) * 0.8)
        if p:
            cv.glow(gap, cyan, 4, 0.7, mask=cv.cov(d))
        cv.put(cyan, cv.cov(np.maximum(gap + 0.4, d + 2)) * (1.0 if p else 0.55))
        for k in range(3):
            slit = sd_seg(cv, x0 + 20, CY + s * (66 + 9 * k), W - 9, CY + s * (66 + 9 * k), 1.6)
            cv.put(hexc("#080A10"), cv.cov(np.maximum(slit, d + 3)) * 0.9)
            if p:
                cv.put(cyan, cv.cov(np.maximum(slit + 0.7, d + 3)) * 0.8)
    cx = W - 17 - e * 0.5
    cv.put(hexc("#080B12"), cv.cov(sd_circle(cv, cx, CY, 20)))
    ring = np.abs(sd_circle(cv, cx, CY, 17)) - 1.5
    ang = np.degrees(np.arctan2(cv.Y - CY, cv.X - cx))
    ring_m = cv.cov(ring) * (np.abs((ang % 60) - 30) < 26)
    if p:
        cv.glow(ring, cyan, 5, 0.8)
    cv.put(cyan, ring_m * (1 if p else 0.7))
    core = sd_circle(cv, cx, CY, 10.5)
    cv.glow(core, cyan, 6 if p else 3, 0.9 if p else 0.4)
    r = np.hypot(cv.X - cx + 2, cv.Y - CY + 3) / 14
    cv.put(ramp(r, [(0, "#FFFFFF" if p else "#A9F2FF"), (0.5, "#5BEBFF" if p else "#1FB4D2"), (1, "#0A8FBE" if p else "#07506E")]), cv.cov(core))


# ------------------------------------------------------------------------------------------------------- R: the katana
def _curve(y):
    return 7.0 * ((y - 100.0) / 100.0) ** 2


def sk_katana(cv, p):
    """Sheathed at rest; pulled, the scabbard is gone and the blade shows its temper line."""
    top, guard, end = 14.0, 190.0, 266.0
    cx = W - 15 - 3 * p
    bend = cx - _curve(cv.Y) + 6
    if not p:
        d = np.maximum(np.abs(cv.X - bend) - 9.0, np.maximum(top - cv.Y, cv.Y - guard))
        d = np.maximum(d, np.hypot(np.maximum(np.abs(cv.X - bend) - 2.5, 0), np.maximum(top + 8 - cv.Y, 0)) - 7.4)
        cv.shadow(d)
        cv.put(ramp((cv.X - bend + 9) / 18, [(0, "#1A1B20"), (0.28, "#5C606C"), (0.45, "#24262C"), (1, "#08090B")]), cv.cov(d))
        for y0, y1 in ((top, top + 13), (72, 79), (guard - 12, guard)):
            band = np.maximum(d, np.maximum(y0 - cv.Y, cv.Y - y1))
            cv.put(ramp((cv.X - bend + 9) / 18, [(0, "#7E8494"), (0.3, "#FFFFFF"), (0.6, "#9CA2B2"), (1, "#4A4E5A")]), cv.cov(band))
        for k in range(4):  # the cord tied around the scabbard
            y = 86 + k * 6.5
            cord = np.maximum(sd_seg(cv, cx - 12, y + 3, cx + 12, y - 3, 2.5), d - 1.5)
            cv.put(hexc("#8D94A6") if k % 2 else hexc("#B8BECC"), cv.cov(cord))
            cv.put(BLACK, cv.cov(np.abs(cord) - 0.4) * 0.35)
    else:
        u = cv.X - bend
        tip = np.maximum(0, (top + 30 - cv.Y)) * 0.42
        d = np.maximum(np.maximum(-7.5 - u + tip, u - 7.0), np.maximum(top - cv.Y, cv.Y - guard))
        cv.glow(d, hexc("#CFE6FF"), 8, 0.7)
        cv.shadow(d)
        wave = -1.6 + 1.5 * np.sin(cv.Y / 5.0) + 0.8 * np.sin(cv.Y / 2.3 + 1)
        edge = 1 - smooth(-0.8, 0.8, u - wave - tip * 0.6)
        body = ramp((u + 7.5) / 14.5, [(0, "#C8D0DE"), (0.55, "#8C95A8"), (0.62, "#525A6C"), (0.68, "#AEB6C6"), (1, "#666E80")])
        cv.put(body * (1 - edge[..., None]) + hexc("#F6FAFF") * edge[..., None], cv.cov(d))
        gleam = np.clip(1 - np.abs(cv.Y + u * 1.3 - 78) / 11, 0, 1)
        cv.put(WHITE, gleam * cv.cov(d))
        sparkle(cv, bend[0, 0] - 5, 76, 20, WHITE, 0.95)
        collar = np.maximum(np.abs(u) - 8.2, np.maximum(guard - 13 - cv.Y, cv.Y - guard))
        cv.put(ramp((u + 8) / 16, [(0, "#8A6A24"), (0.35, "#FFE9A8"), (1, "#8A6A24")]), cv.cov(collar))
    gx = cx + 4
    g = sd_box(cv, gx - 21, guard - 1, gx + 22, guard + 8, 4)
    cv.shadow(g, 0, 2, 3, 0.5)
    metal(cv, g, [(0, "#4A4E58"), (0.4, "#A4AAB8"), (1, "#3A3D46")], gx - 21, gx + 21, 2.0, 0.5)
    grip = sd_box(cv, gx - 8.5, guard + 8, gx + 8.5, end, 4)
    cv.shadow(grip)
    cv.put(ramp((cv.X - gx + 8.5) / 17, [(0, "#22252E"), (0.35, "#5A6070"), (1, "#15171D")]), cv.cov(grip))
    a = np.abs(cv.X - gx) / 8.5
    b = np.abs(np.mod(cv.Y - guard - 8, 15.5) - 7.75) / 7.75
    dia = np.clip((0.62 - (a * 0.85 + b * 0.8)) * 9, 0, 1)
    cv.put(hexc("#D9D4C4"), dia * cv.cov(grip + 1))
    cv.put(BLACK, np.clip(1 - np.abs(a * 0.85 + b * 0.8 - 0.66) * 12, 0, 1) * 0.5 * cv.cov(grip + 1))
    cap = sd_box(cv, gx - 10, end - 7, gx + 10, end + 3, 3.5)
    metal(cv, cap, [(0, "#7E8494"), (0.35, "#F4F6FB"), (1, "#4A4E5A")], gx - 10, gx + 10, 1.6, 0.4)


# --------------------------------------------------------------------------------------------------- A: pocket rocket
def sk_rocket(cv, p):
    cx, up = W - 25, 12 * p
    t, b = 44 - up, 196 - up
    if p:
        for w, ln, c in ((15, 58, "#FF5A0A"), (10.5, 45, "#FFA21E"), (5.5, 29, "#FFF3B8")):
            y0 = b + 8
            v = np.clip((cv.Y - y0) / ln, 0, 1)
            fw = w * np.maximum(1 - v, 0) ** 0.75 * (1 + 0.12 * np.sin(cv.Y / 4.0))
            f = np.maximum(np.abs(cv.X - cx) - fw, np.maximum(y0 - cv.Y, cv.Y - y0 - ln))
            if w == 15:
                cv.glow(f, hexc("#FF7A1A"), 8, 0.6)
            cv.put(hexc(c), cv.cov(f))
    v = (cv.Y - t) / (b - t)
    hw = 21.5 * np.maximum(np.sin(np.pi * np.clip(0.006 + v * 0.82, 0, 1)), 0) ** 0.62
    body = (np.maximum(np.abs(cv.X - cx) - hw, np.maximum(t - cv.Y, cv.Y - b))) * 0.92
    fins = [sd_poly(cv, [(cx + s * 11, b - 46), (cx + s * 28, b - 14), (cx + s * 28, b + 14), (cx + s * 19, b + 3), (cx + s * 9, b - 4)]) - 1.5 for s in (-1, 1)]
    noz = sd_poly(cv, [(cx - 9, b - 3), (cx + 9, b - 3), (cx + 12, b + 9), (cx - 12, b + 9)])
    alld = np.minimum(np.minimum(fins[0], fins[1]), np.minimum(body, noz))
    cv.shadow(alld)
    metal(cv, noz, [(0, "#50535E"), (0.4, "#C4C7D2"), (1, "#3C3E48")], cx - 12, cx + 12, 2, 0.4)
    for f in fins:
        cv.put(ramp((cv.Y - b + 46) / 60, [(0, "#FF9A48"), (1, "#D24A06")]), cv.cov(f))
        cv.bevel(f, 2.2, 0.45)
    side = (cv.X - cx) / 21.5
    cv.put(ramp(side * 0.5 + 0.5, [(0, "#E9D6B8"), (0.3, "#FFFBF2"), (0.7, "#F3E2C8"), (1, "#C9AE86")]), cv.cov(body))
    shade = ramp(side * 0.5 + 0.5, [(0, "#E8660E"), (0.3, "#FFA95C"), (0.65, "#FF7A1A"), (1, "#B84204")])
    for y0, y1 in ((-99, t + 42), (b - 34, b - 25), (b - 20, b - 15)):
        yy = cv.Y - 3.5 * (1 - side ** 2)
        cv.put(shade, cv.cov(np.maximum(body, np.maximum(y0 - yy, yy - y1))))
    cv.bevel(body, 3.0, 0.35)
    wy = t + 68
    cv.put(BLACK, cv.cov(sd_circle(cv, cx, wy + 1.4, 13.5)) * 0.35)
    rim = sd_circle(cv, cx, wy, 13)
    metal(cv, rim, [(0, "#8A8D98"), (0.4, "#F6F7FA"), (1, "#6A6D78")], cx - 13, cx + 13, 1.8, 0.4)
    r = np.hypot(cv.X - cx + 2, cv.Y - wy + 3) / 11
    cv.put(ramp(r, [(0, "#FFF6CC" if p else "#FFD98A"), (0.6, "#FFB428" if p else "#F08A1A"), (1, "#E0700C" if p else "#9A3C04")]), cv.cov(sd_circle(cv, cx, wy, 9)))
    cv.put(WHITE, cv.cov(sd_seg(cv, cx - 4.5, wy - 1, cx - 1, wy - 5, 1.1)) * 0.85)


# ------------------------------------------------------------------------------------------------------- V: the scythe
def sk_scythe(cv, p):
    vio = hexc("#B05CFF")
    sx = W - 9
    shaft = sd_path(cv, [(sx, 24), (sx - 2, 96), (sx + 1, 170), (sx - 1, 266)], 3.6)
    # the blade: the crescent between two circles, so both edges are clean arcs that meet in a point
    outer = sd_circle(cv, W - 4, 116, 78 + 2 * p)
    inner = sd_circle(cv, W + 6, 142, 78 + 2 * p)
    blade = np.maximum(np.maximum(outer, -inner), np.maximum(cv.X - (sx + 2), cv.Y - 170))
    cv.glow(blade, vio, 9 if p else 4, 0.75 if p else 0.25)
    cv.shadow(np.minimum(blade, shaft))
    cv.put(ramp((cv.X + cv.Y * 0.4 - 30) / 90, [(0, "#6E4AA6" if p else "#4A3A6C"), (0.6, "#3A2660" if p else "#241A3A"), (1, "#140E22")]), cv.cov(blade))
    edge = np.maximum(blade, inner - 6.0)
    cv.put(ramp((cv.Y - 40) / 110, [(0, "#F2E2FF"), (0.5, "#C88CFF"), (1, "#8A34F0")]), cv.cov(edge) * (1 if p else 0.8))
    if p:
        cv.put(WHITE, cv.cov(np.maximum(blade, inner - 2.0)) * 0.9)
    cv.put(hexc("#8C6CC0"), cv.cov(np.abs(blade + 0.6) - 0.6) * 0.8)
    cv.put(ramp((cv.X - sx + 4) / 8, [(0, "#2A2438"), (0.4, "#6C6288"), (1, "#17131F")]), cv.cov(shaft))
    for y in (150, 158, 166, 214, 222, 230):
        cv.put(vio, cv.cov(np.maximum(shaft - 0.4, np.abs(cv.Y - y) - 1.5)) * (1 if p else 0.7))
    knot = sd_poly(cv, [(sx - 11, 44), (sx + 1, 30), (W + 3, 38), (W + 3, 66), (sx - 1, 74)]) - 1.5
    metal(cv, knot, [(0, "#4C4266"), (0.4, "#8A7EAC"), (1, "#221C30")], sx - 11, W, 2.4, 0.5)
    gem = sd_circle(cv, sx, 52, 4.2)
    if p:
        cv.glow(gem, vio, 4, 0.9)
    cv.put(hexc("#F4E4FF") if p else hexc("#B98CF0"), cv.cov(gem))


# ---------------------------------------------------------------------------------------------------- C: the reactor
def sk_reactor(cv, p):
    cx, e = W + 6 - 5 * p, 4 * p
    hot = hexc("#FF5C24")
    r = np.hypot(cv.X - cx, cv.Y - CY)
    ang = np.degrees(np.arctan2(cv.Y - CY, cv.X - cx)) % 360
    slab = sd_poly(cv, [(W + 3, CY - 112), (W - 20, CY - 112), (W - 30, CY - 98), (W - 30, CY + 98), (W - 20, CY + 112), (W + 3, CY + 112)]) - 2
    ring = r - (56 + e)
    alld = np.minimum(slab, ring)
    if p:
        cv.glow(alld, hot, 8, 0.45)
    cv.shadow(alld)
    metal(cv, slab, [(0, "#E8402F"), (0.35, "#A81818"), (1, "#5C080C")], W - 32, W, 3.4, 0.5)
    for s in (-1, 1):
        for k in range(4):
            y = CY + s * (72 + 8.5 * k)
            sl = np.maximum(sd_seg(cv, W - 21, y, W - 6, y, 2.2), slab + 3)
            cv.put(hexc("#1A0405"), cv.cov(sl))
            if p:
                cv.glow(sl, hot, 3, 0.6, mask=cv.cov(slab))
            cv.put(hexc("#FFC060") if p else hexc("#7A1A0E"), cv.cov(sl + 0.8))
    cv.put(hexc("#1C1618"), cv.cov(ring))
    seg = np.maximum(np.maximum(ring + 1.5, 39 + e - r), 3.0 - np.minimum((ang - 15) % 30, 30 - (ang - 15) % 30) * np.pi / 180 * r)
    cv.put(ramp((cv.Y - CY + 60) / 120, [(0, "#EE4A3A"), (0.5, "#A81A1A"), (1, "#5E0A0E")]), cv.cov(seg))
    cv.bevel(seg, 2.6, 0.5)
    for a in (150, 180, 210):
        screw(cv, cx + (48 + e) * math.cos(math.radians(a)), CY + (48 + e) * math.sin(math.radians(a)), 2.8)
    core = r - (34 + e * 0.5)
    cv.glow(core, hot, 7 if p else 4, 0.95 if p else 0.5, mask=cv.cov(ring))
    stops = [(0, "#FFFFFF"), (0.4, "#FFE28A"), (0.8, "#FF7A2C"), (1, "#D23A14")] if p else [(0, "#FFC46A"), (0.45, "#F0602A"), (0.85, "#A81E12"), (1, "#6A0E0A")]
    cv.put(ramp(r / 36, stops), cv.cov(core))
    q = 11.0
    dx, dy = cv.X - W + 2, cv.Y - CY
    gx, gy = dx / q, dy / (q * math.sqrt(3))
    ax, ay = gx - np.round(gx), (gy - np.round(gy)) * math.sqrt(3)
    bx, by = gx - np.floor(gx) - 0.5, (gy - np.floor(gy) - 0.5) * math.sqrt(3)
    near = np.hypot(ax, ay) < np.hypot(bx, by)
    hx, hy = np.where(near, ax, bx), np.where(near, ay, by)
    hd = np.maximum(np.abs(hx), np.abs(hx) * 0.5 + np.abs(hy) * 0.866)
    cv.put(hexc("#5A0A08"), np.clip((hd - 0.43) * q / 0.5, 0, 1) * cv.cov(core + 1) * 0.75)
    cv.put(ramp((cv.Y - CY + 36) / 72, [(0, "#D8DAE2"), (0.5, "#6A6872"), (1, "#A0A2AE")]), cv.cov(np.abs(core) - 1.6))


# ------------------------------------------------------------------------------------------------- D: bubble gum bubble
def sk_bubble(cv, p):
    pink, mint = hexc("#FF60A8"), hexc("#5CECC8")
    x0 = W - 22
    tab = sd_box(cv, x0, CY - 92, W + 14, CY + 92, 12)
    cv.shadow(tab)
    cv.put(ramp((cv.X - x0) / 22, [(0, "#B8FBE8"), (0.4, "#6CEFD0"), (1, "#3CCBA8")]), cv.cov(tab))
    for s in (-1, 1):
        cuff = np.maximum(tab, 66 - s * (cv.Y - CY))
        rib = np.mod(cv.X - x0, 5) < 2.5
        cv.put(np.where(rib[..., None], pink, hexc("#FFE8F2")), cv.cov(cuff))
        cv.put(hexc("#54103E"), cv.cov(np.maximum(tab, np.abs(s * (cv.Y - CY) - 66) - 0.7)) * 0.35)
    cv.put(WHITE, cv.cov(np.abs(tab + 1.3) - 1.3) * 0.95)
    R = 33 if p else 19
    cx = W - 40 if p else W - 23
    d = sd_circle(cv, cx, CY, R)
    if p:
        cv.glow(d, pink, 7, 0.35)
    cv.shadow(d, -1, 3, 5, 0.35)
    r = np.hypot(cv.X - cx + R * 0.32, cv.Y - CY + R * 0.38) / (R * 1.45)
    cv.put(ramp(r, [(0, "#FFE4F0"), (0.4, "#FF9CC8"), (0.8, "#FF5CA4"), (1, "#E03486")]), cv.cov(d) * (0.93 if p else 1))
    cv.put(hexc("#FFD6EA"), np.clip(1 - np.abs(d + R * 0.13) / (R * 0.09), 0, 1) * np.clip((cv.Y - CY) / R, 0, 1) * 0.8)
    hx, hy = cx - R * 0.42, CY - R * 0.48
    cv.put(WHITE, cv.cov(sd_seg(cv, hx - R * 0.12, hy + R * 0.14, hx + R * 0.14, hy - R * 0.1, R * 0.11)) * 0.95)
    s = 12.5 if p else 8
    star = [(cx + (s if i % 2 == 0 else s * 0.47) * math.cos(math.radians(-90 + 36 * i)), CY + 2 + (s if i % 2 == 0 else s * 0.47) * math.sin(math.radians(-90 + 36 * i))) for i in range(10)]
    sd = sd_poly(cv, star) - 1.2
    cv.put(hexc("#7A1450"), cv.cov(cv.shift(sd, 0, 1.6)) * 0.35)
    cv.put(ramp((cv.Y - CY + s) / (2 * s), [(0, "#FFF6BE"), (1, "#FFC93C")]), cv.cov(sd))
    if p:
        for x, y, q in ((cx - 24, CY - 46, 13), (cx + 12, CY - 50, 9), (cx - 18, CY + 48, 10)):
            sparkle(cv, x, y, q, hexc("#FFF2A8"), 1.0)


# ------------------------------------------------------------------------------------------------------ H: the lightning
def sk_bolt(cv, p):
    volt = hexc("#FFD218")
    k = 5 * p
    pts = [(W - 6, 22), (W - 44 - k, 134), (W - 26 - k, 134), (W - 40 - k, 256), (W + 1, 112), (W - 17, 112), (W + 3, 40), (W + 3, 22)]
    d = sd_poly(cv, pts) - 1.5
    if p:
        cv.glow(d - 4, hexc("#FFE680"), 9, 0.75)
    cv.shadow(d - 4)
    cv.put(hexc("#14120E"), cv.cov(d - 4.2))
    cv.put(ramp((cv.Y - 22) / 234, [(0, "#FFF6B0"), (0.35, "#FFDC3C"), (1, "#F09A00")]), cv.cov(d))
    cv.bevel(d, 3.0, 0.45)
    if p:
        cv.put(WHITE, np.clip(-(d + 2.0) / 5.0, 0, 1) * 0.95)
        for seed, pts2 in ((1, [(W - 40, 96), (W - 58, 84), (W - 54, 68), (W - 74, 52)]), (2, [(W - 46, 176), (W - 62, 186), (W - 58, 202), (W - 78, 216)]), (3, [(W - 52, 138), (W - 66, 134), (W - 80, 142)])):
            a = sd_path(cv, pts2, 0.9)
            cv.glow(a, volt, 3.2, 0.9)
            cv.put(hexc("#FFFCE0"), cv.cov(a))
    else:
        for y, x1 in ((150, 60), (168, 54), (186, 57)):  # speed lines: H has just left
            ln = np.maximum(sd_seg(cv, W - 34 - (y - 134) * 0.12, y, W - 6, y, 1.2), d + 3)
            cv.put(hexc("#14120E"), cv.cov(ln) * 0.75)


# id, painter, Pro, category, effect, backdrop pair, scene (kind, variant), swatch, featured
SKINS = [
    ("handle-hero-x", sk_gauntlet, True, "neon", "pulse", ("#081020", "#154658"), ("synth", 1), ["#10131C", "#28E2FF", "#566180", "#EAFEFF"], False),
    ("handle-hero-r", sk_katana, True, "material", "sweep", ("#17181C", "#4A4E58"), ("dusk", 0), ["#17181C", "#DEE4EE", "#5C606C", "#FFE9A8"], True),
    ("handle-hero-a", sk_rocket, False, "retro", "stretch", ("#5A2006", "#E88A3A"), ("dusk", 1), ["#FF7A1A", "#FFFBF2", "#C4C7D2", "#FFB428"], False),
    ("handle-hero-v", sk_scythe, False, "neon", "tilt", ("#0C061A", "#3A1E60"), ("space", 0), ["#140E22", "#B05CFF", "#4A3A6C", "#F2E2FF"], False),
    ("handle-hero-c", sk_reactor, False, "material", "glow", ("#1C0606", "#5A1812"), ("road", 1), ["#A81818", "#FF5C24", "#1C1618", "#FFE28A"], False),
    ("handle-hero-d", sk_bubble, True, "premium", "pop", ("#C04C8C", "#58C8AC"), ("synth", 0), ["#FF60A8", "#5CECC8", "#FFE8F2", "#FFC93C"], False),
    ("handle-hero-h", sk_bolt, False, "neon", "flicker", ("#1A160A", "#6A500C"), ("road", 2), ["#FFD218", "#14120E", "#FFF6B0", "#F09A00"], False),
]
PUBLISHED = "2026-12-23T12:00:00Z"
TEXT_FILE = HERE / "heroes_kit_text.json"


def main(argv):
    force, only = "--force" in argv, set()
    for i, a in enumerate(argv):
        if a == "--only":
            only = set(argv[i + 1].split(","))
    texts = json.loads(TEXT_FILE.read_text(encoding="utf-8"))["handles"]
    _listing_of, _digest_of = HL.listing_of, HL.digest_of
    HL.listing_of = lambda sk: {**_listing_of(sk), "tags": ["kit:" + KIT], "publishedAt": PUBLISHED}
    own = (Path(__file__).read_bytes() + TEXT_FILE.read_bytes()).replace(b"\r\n", b"\n")
    HL.digest_of = lambda text: hashlib.sha256((_digest_of(text) + "|heroes|").encode() + own).hexdigest()
    bad = 0
    for sid, fn, pro, cat, effect, bg, scene, swatch, feat in SKINS:
        if only and sid not in only:
            continue
        t = texts[sid]
        for loc in HL.LOCALES:
            assert 0 < len(t["name"][loc]) <= 40 and 0 < len(t["description"][loc]) <= 160, (sid, loc)
        HL.TEXT[sid] = {loc: (t["name"][loc], t["description"][loc]) for loc in HL.LOCALES}
        HL.EFFECTS[sid] = effect
        sk = dict(id=sid, fn=fn, pro=pro, cat=cat, tint=False, accent=None, bg=bg, scene=scene, swatch=swatch, featured=feat)
        status, size = HL.build_one(sk, force, True)
        print(f"{status:8} {sid} {size / 1024:.1f} KB", flush=True)
        bad += status not in ("built", "skip")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
