#!/usr/bin/env python3
"""EmuCore Store: game-menu handle skins (kind "handle").

Everything is procedural art (numpy + Pillow only: no downloads, no fonts, no third-party artwork, no logos).
Each skin is drawn for a handle sitting on the RIGHT screen edge (the right side of the image is the edge).

Writes (idempotent, deterministic; the listing.json files and categories.json come from the data in this script):
  store/handle/categories.json
  store/handle/src/<id>/listing.json
  store/handle/dist/<id>/item.ecxhandle   deterministic flat ZIP: handle.json + idle.png + active.png (88x280)
  store/handle/dist/<id>/cover.webp       640x360 card: idle and pulled handle on the edge of a game screen
  store/handle/dist/<id>/gallery-1.webp   1280x720 in-game mock
  store/handle/dist/<id>/gallery-2.webp   1280x720 close-up: idle, pulled, mirrored on the left edge
  store/handle/dist/<id>/build.json       {"sourceSha256": hash(listing + this script)}

  python scripts/build-store-handles.py                 # build everything that changed
  python scripts/build-store-handles.py --force         # rebuild all
  python scripts/build-store-handles.py --only a,b      # selected ids
  python scripts/build-store-handles.py --sheet out.png # also write a contact sheet of covers
  python scripts/build-store-handles.py --retranslate   # overwrite stored translations with the built-in ones

Package format (store/README.md): handle.json {formatVersion 1, id, version, idle, active, tint, mirror, effect}.
tint=true skins are white art whose alpha carries every detail: the app paints them with the theme accent.
"""
import argparse
import colorsys
import hashlib
import io
import json
import math
import random
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HUB = Path(__file__).resolve().parents[1]
ROOT = HUB / "store" / "handle"
PUBLISHED = "2026-12-17T12:00:00Z"
LOCALES = ["en", "ar", "cs", "de", "es", "fa", "fr", "hi", "id", "it", "ja", "ko", "pl", "pt", "ru", "tr", "uk", "zh"]
PACKAGE_VERSION = 1

# How each skin reacts when pressed or pulled (handle.json "effect"; the app animates it, older apps
# ignore it). Chosen per skin so they differ in motion too.
EFFECTS = {
    "handle-hairline": "ripple",
    "handle-ribbon": "reveal-down",
    "handle-grip-ridges": "stretch",
    "handle-pixel-tab": "pop",
    "handle-dpad-tab": "pulse",
    "handle-shoulder": "tilt",
    "handle-cartridge": "shake",
    "handle-walnut": "sweep",
    "handle-led-segments": "reveal-up",
    "handle-riveted-steel": "shake",
    "handle-carbon-fin": "stretch",
    "handle-royal-scepter": "sparkle",
    "handle-crystal-shard": "glow",
    "handle-holo-ticket": "sweep",
    "handle-cyber-blade": "reveal-down",
    "handle-neon-bracket": "flicker",
    "handle-plasma-orb": "orbit",
    "handle-arcade-buttons": "pulse",
}
MAX_PACKAGE = 1024 * 1024
W, H = 88, 280          # package image size: 22x70 dp at 4 px/dp, ratio 3.18 (app box 22x70 dp)
CY = H / 2.0
F32 = np.float32


# ----------------------------------------------------------------------------- colour + field helpers
def hexc(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], F32) / 255.0


WHITE = np.ones(3, F32)
BLACK = np.zeros(3, F32)


def mixc(a, b, t):
    a = hexc(a) if isinstance(a, str) else a
    b = hexc(b) if isinstance(b, str) else b
    return a + (b - a) * t


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(t, stops):
    pos = [p for p, _ in stops]
    cols = np.array([hexc(c) if isinstance(c, str) else c for _, c in stops], F32)
    t = np.clip(t, 0, 1)
    return np.stack([np.interp(t, pos, cols[:, i]) for i in range(3)], -1).astype(F32)


def hsv_rgb(h, s, v):
    h = np.mod(h, 1.0) * 6.0
    i = np.floor(h).astype(np.int32) % 6
    f = h - np.floor(h)
    p = v * (1 - s)
    q = v * (1 - s * f)
    t = v * (1 - s * (1 - f))
    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], -1).astype(F32)


class Cv:
    """Supersampled premultiplied RGBA canvas in handle units (88 x 280), any output resolution."""

    def __init__(self, res=1.0, ss=4):
        self.ss = ss
        self.k = res * ss
        self.gw, self.gh = int(round(W * self.k)), int(round(H * self.k))
        ys, xs = np.mgrid[0:self.gh, 0:self.gw].astype(F32)
        self.X = (xs + 0.5) / self.k
        self.Y = (ys + 0.5) / self.k
        self.C = np.zeros((self.gh, self.gw, 3), F32)
        self.A = np.zeros((self.gh, self.gw), F32)

    def cov(self, d):
        return np.clip(0.5 - d * self.k, 0, 1).astype(F32)

    def put(self, col, a):
        a = np.clip(a, 0, 1).astype(F32)
        col = np.asarray(col, F32)
        a3 = a[..., None]
        self.C = col * a3 + self.C * (1 - a3)
        self.A = a + self.A * (1 - a)

    def glow(self, d, col, r, a, inside=False, mask=None):
        g = a * np.exp(-np.maximum(d, 0) / r)
        if not inside:
            g = g * (1 - self.cov(d))
        if mask is not None:
            g = g * mask
        self.put(col, g)

    def shift(self, arr, dx, dy):
        px, py = int(round(dx * self.k)), int(round(dy * self.k))
        pad = max(abs(px), abs(py)) + 1
        a = np.pad(arr, pad, mode="edge")
        return a[pad - py:pad - py + arr.shape[0], pad - px:pad - px + arr.shape[1]]

    def shadow(self, d, dx=-1.0, dy=2.4, blur=5.0, a=0.42):
        ds = self.shift(d, dx, dy)
        self.put(BLACK, a * (1 - smooth(-blur * 0.35, blur, ds)))

    def bevel(self, d, width, amt, light=(-0.6, -0.8), hi=WHITE, lo=BLACK, mask=None):
        h = smooth(0, width, -d)
        gy, gx = np.gradient(h, 1.0 / self.k)
        s = -(gx * light[0] + gy * light[1]) * width
        m = self.cov(d) if mask is None else mask
        self.put(hi, np.clip(s, 0, 1) * amt * m)
        self.put(lo, np.clip(-s, 0, 1) * amt * m)

    def image(self):
        s = self.ss
        h, w = self.gh // s, self.gw // s
        A = self.A[:h * s, :w * s].reshape(h, s, w, s).mean((1, 3))
        C = self.C[:h * s, :w * s].reshape(h, s, w, s, 3).mean((1, 3))
        rgb = np.where(A[..., None] > 1e-4, C / np.maximum(A[..., None], 1e-4), 0)
        out = np.dstack([np.clip(rgb, 0, 1) * 255, np.clip(A, 0, 1)[..., None] * 255])
        return Image.fromarray(np.round(out).astype(np.uint8), "RGBA")


def vnoise(cv, cx, cy, seed):
    rng = np.random.default_rng(seed)
    nx, ny = int(W / cx) + 3, int(H / cy) + 3
    g = rng.random((ny, nx)).astype(F32)
    fx, fy = cv.X / cx, cv.Y / cy
    ix, iy = np.floor(fx).astype(np.int32), np.floor(fy).astype(np.int32)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a, b, c, d = g[iy, ix], g[iy, ix + 1], g[iy + 1, ix], g[iy + 1, ix + 1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


# ----------------------------------------------------------------------------- signed distance fields (units)
def sd_box(cv, x0, y0, x1, y1, r=0.0):
    cx, cy, hw, hh = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    r = min(r, hw, hh)
    qx = np.abs(cv.X - cx) - hw + r
    qy = np.abs(cv.Y - cy) - hh + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def tab(cv, bw, bh, r, cy=CY, inset=0.0):
    """A tab of width bw hugging the right edge (inset > 0 keeps a gap and rounds the right side too)."""
    x1 = W - inset if inset else W + r + 2
    return sd_box(cv, W - inset - bw, cy - bh / 2, x1, cy + bh / 2, r)


def sd_circle(cv, cx, cy, r):
    return np.hypot(cv.X - cx, cv.Y - cy) - r


def sd_seg(cv, ax, ay, bx, by, r):
    px, py, ex, ey = cv.X - ax, cv.Y - ay, bx - ax, by - ay
    h = np.clip((px * ex + py * ey) / (ex * ex + ey * ey + 1e-9), 0, 1)
    return np.hypot(px - ex * h, py - ey * h) - r


def sd_path(cv, pts, r):
    d = None
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        s = sd_seg(cv, ax, ay, bx, by, r)
        d = s if d is None else np.minimum(d, s)
    return d


def sd_poly(cv, pts):
    X, Y = cv.X, cv.Y
    d = (X - pts[0][0]) ** 2 + (Y - pts[0][1]) ** 2
    s = np.ones_like(X)
    j = len(pts) - 1
    for i in range(len(pts)):
        vix, viy = pts[i]
        vjx, vjy = pts[j]
        ex, ey, wx, wy = vjx - vix, vjy - viy, X - vix, Y - viy
        h = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        bx, by = wx - ex * h, wy - ey * h
        d = np.minimum(d, bx * bx + by * by)
        c1, c2, c3 = Y >= viy, Y < vjy, ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        j = i
    return s * np.sqrt(d)


def sparkle(cv, cx, cy, s, col, a):
    dx, dy = np.abs(cv.X - cx), np.abs(cv.Y - cy)
    m = np.maximum(np.clip(1 - (dx * 5 + dy) / s, 0, 1), np.clip(1 - (dx + dy * 5) / s, 0, 1)) ** 1.6
    core = np.exp(-(dx * dx + dy * dy) / (2 * (s * 0.16) ** 2))
    cv.put(col, np.clip(m + core * 0.8, 0, 1) * a)


def chevron(cx, cy, w, h):
    return [(cx + w / 2, cy - h / 2), (cx - w / 2, cy), (cx + w / 2, cy + h / 2)]


# ----------------------------------------------------------------------------- skins (p = 0 idle, 1 pulled)
# Every skin has its own silhouette and construction; nothing here is a recolour of another skin.
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def sk_hairline(cv, p):
    """Tint mask: a hairline with end dots; pulled it lengthens, glows and shows a chevron."""
    x, L, r = 80 - 3 * p, 74 + 24 * p, 1.6 + 1.2 * p
    d = sd_seg(cv, x, CY - L, x, CY + L, r)
    dots = np.minimum(sd_circle(cv, x, CY - L - 9, 1.7 + 0.5 * p), sd_circle(cv, x, CY + L + 9, 1.7 + 0.5 * p))
    if p:
        cv.glow(np.minimum(d, dots), WHITE, 6, 0.5)
    cv.put(WHITE, cv.cov(d))
    cv.put(WHITE, 0.75 * cv.cov(dots))
    if p:
        c = sd_path(cv, chevron(x - 17, CY, 9, 20), 1.6)
        cv.glow(c, WHITE, 4, 0.35)
        cv.put(WHITE, cv.cov(c))


def sk_ribbon(cv, p):
    """Tint mask: a ribbon bookmark folded over the edge; pulled it unfurls longer and its tails splay."""
    x0, x1 = W - 20 - 3 * p, W - 5
    top, bot, nd = CY - 92, CY + 72 + 26 * p, 12 + 4 * p
    xm = (x0 + x1) / 2
    body = sd_poly(cv, [(x0, top), (x1, top), (x1 + 1.5 * p, bot), (xm, bot - nd), (x0 - 4 * p, bot)])
    fold = sd_poly(cv, [(x0, top), (x1, top), (x1 + 3, top - 9), (x0 + 3, top - 9)])
    if p:
        cv.glow(np.minimum(body, fold), WHITE, 6, 0.35)
    sheen = 0.86 + 0.14 * np.exp(-((cv.X - (x0 + 4)) / 2.5) ** 2)
    crease = 1 - 0.3 * np.exp(-((cv.X - xm) / 0.5) ** 2) * (cv.Y < bot - nd - 2)
    cv.put(WHITE, cv.cov(fold) * 0.5)
    cv.put(WHITE, cv.cov(body) * sheen * crease)


def sk_ridges(cv, p):
    """Tint mask: loose ridges with no body; pulled they stretch into an arrow profile."""
    sp = 13 + 2 * p
    D = None
    for i in range(9):
        k = abs(i - 4) / 4
        ln = 14 if not p else 16 + 20 * (1 - k)
        y, x1 = CY + (i - 4) * sp, W - 5
        di = sd_seg(cv, x1 - ln + 2.6, y, x1 - 2.6, y, 2.6)
        D = di if D is None else np.minimum(D, di)
    if p:
        cv.glow(D, WHITE, 5, 0.3)
    cv.put(WHITE, cv.cov(D) * (0.84 + 0.16 * p))


def sk_pixel(cv, p):
    """Tint mask: an 8-bit tab on a 4-unit grid; pulled it grows, shows a pixel arrow and sparkle pixels."""
    cell = 4
    cols, rows = W // cell, H // cell
    g = np.zeros((rows, cols), F32)
    tw = 5 + 2 * p
    top, bot = 17 - 3 * p, 52 + 3 * p
    left = cols - tw
    g[top:bot + 1, left:] = 1
    for r_, c_ in ((top, left), (top, left + 1), (top + 1, left), (bot, left), (bot, left + 1), (bot - 1, left)):
        g[r_, c_] = 0
    mid, cc = 35, left + tw // 2
    if p:
        body = g >= 1
        ring = np.zeros_like(body)
        ring[1:, :] |= body[:-1, :]
        ring[:-1, :] |= body[1:, :]
        ring[:, 1:] |= body[:, :-1]
        ring[:, :-1] |= body[:, 1:]
        g[ring & ~body] = 0.35
        for r_, c_, a in ((mid - 7, left - 3, 0.55), (mid + 6, left - 2, 0.5), (mid, left - 4, 0.4)):
            g[r_, c_] = a
        for r_, c_ in ((mid - 2, cc + 1), (mid - 1, cc), (mid, cc - 1), (mid + 1, cc), (mid + 2, cc + 1)):
            g[r_, c_] = 0
    else:
        for r_ in (mid - 5, mid - 1, mid + 3):
            g[r_, cc] = 0
            g[r_ + 1, cc] = 0
    iy = np.clip((cv.Y // cell).astype(np.int32), 0, rows - 1)
    ix = np.clip((cv.X // cell).astype(np.int32), 0, cols - 1)
    cv.put(WHITE, g[iy, ix])


def sk_dpad(cv, p):
    """Cross-shaped moulded plastic, half a d-pad; pulled the arm extends and its arrow lights."""
    acc = hexc("#FFB23E")
    arm = 40 + 9 * p
    vbar = sd_box(cv, W - 19, CY - 76, W + 12, CY + 76, 7)
    harm = sd_box(cv, W - arm, CY - 13.5, W + 12, CY + 13.5, 6)
    d = smin(vbar, harm, 3.0)
    if p:
        cv.glow(d, acc, 5, 0.35)
    cv.shadow(d)
    base = ramp((cv.X - (W - arm)) / arm, [(0, "#3B3F49"), (0.5, "#2A2D35"), (1, "#1C1E24")])
    base = base * (0.97 + 0.06 * vnoise(cv, 1.2, 1.2, 11))[..., None]
    cv.put(base, cv.cov(d))
    cv.bevel(d, 3, 0.38)
    cxv = W - 9.5
    dimple = sd_circle(cv, cxv, CY, 5.2)
    cv.put(hexc("#16181C"), cv.cov(dimple) * 0.8)
    cv.bevel(dimple, 2.5, 0.35, light=(0.6, 0.8))
    for s in (-1, 1):
        tri = sd_poly(cv, [(cxv, CY + s * 64), (cxv - 3.2, CY + s * 58), (cxv + 3.2, CY + s * 58)])
        cv.put(hexc("#121316"), cv.cov(tri) * 0.9)
        cv.bevel(tri, 1, 0.3, light=(0.6, 0.8))
    ax = W - arm + 8
    lt = sd_poly(cv, [(ax - 3.5, CY), (ax + 3.5, CY - 5), (ax + 3.5, CY + 5)])
    if p:
        cv.glow(lt, acc, 4, 0.85, mask=cv.cov(d))
        cv.put(mixc(acc, WHITE, 0.25), cv.cov(lt))
        rim = cv.cov(np.abs(d + 0.9) - 0.9) * smooth(W - 22, W - arm, cv.X)
        cv.put(acc, rim * 0.7)
    else:
        cv.put(hexc("#121316"), cv.cov(lt) * 0.9)
        cv.bevel(lt, 1, 0.3, light=(0.6, 0.8))


def sk_shoulder(cv, p):
    """A lens-shaped bumper cut from a large circle, glossy black plastic; pulled it is pressed and lit blue."""
    bw, Rc = 28 + 6 * p, 150.0
    cxc = W - bw + Rc
    d = np.maximum(np.hypot(cv.X - cxc, cv.Y - CY) - Rc, np.abs(cv.Y - CY) - 82)
    blue = hexc("#4DA3FF")
    if p:
        cv.glow(d, blue, 6, 0.5)
    cv.shadow(d)
    t = (cv.X - (W - bw)) / bw
    stops = [(0, "#3B4556"), (0.6, "#222833"), (1, "#12151B")] if p else [(0, "#30333B"), (0.6, "#1A1C21"), (1, "#0E0F12")]
    cv.put(ramp(t, stops), cv.cov(d))
    cv.bevel(d, 4, 0.3)
    weight = 0.35 + 0.65 * np.clip((CY + 30 - cv.Y) / 110, 0, 1)
    cv.put(WHITE, np.exp(-((d + 4.5) / 1.6) ** 2) * weight * 0.55 * cv.cov(d))
    cv.put(hexc("#07080A"), np.exp(-((d + 11) / 0.6) ** 2) * 0.75 * cv.cov(d))
    cv.put(WHITE, np.exp(-((d + 12.3) / 0.45) ** 2) * 0.12 * cv.cov(d))
    if p:
        cv.put(blue, 0.25 * np.exp(np.minimum(d, 0) / 6) * cv.cov(d))
        cv.put(mixc(blue, WHITE, 0.35), cv.cov(np.abs(d + 0.8) - 0.8) * 0.9)


def sk_walnut(cv, p):
    """Carved wood grip with finger grooves along the inner side; pulled a brass chevron glows."""
    bw = 30 + 6 * p
    x0 = W - bw
    scal = 3.4 * (0.5 + 0.5 * np.cos(2 * np.pi * (cv.Y - CY) / 36))
    d = tab(cv, bw, 196, 12) + scal * smooth(x0 + 12, x0, cv.X)
    warm = hexc("#FFC46B")
    if p:
        cv.glow(d, warm, 6, 0.3)
    cv.shadow(d)
    warp = vnoise(cv, 6, 40, 21) * 6 + vnoise(cv, 2, 12, 22) * 1.5
    g = np.sin((cv.X + warp) * 2 * math.pi / 4.2)
    f = vnoise(cv, 3, 25, 23)
    base = ramp(0.5 + 0.28 * g + 0.3 * (f - 0.5), [(0, "#3A2414"), (0.45, "#5E3B22"), (0.75, "#7D5232"), (1, "#9A6A42")])
    base = base * (0.9 + 0.1 * vnoise(cv, 0.6, 5, 24))[..., None]
    cv.put(base, cv.cov(d))
    cv.put(WHITE, np.exp(-((cv.X - (x0 + 9)) / 2.2) ** 2) * 0.18 * cv.cov(d + 2))
    cv.bevel(d, 3.5, 0.45)
    cx = x0 + bw / 2 + 3
    if not p:
        bar = sd_seg(cv, cx, CY - 20, cx, CY + 20, 2.6)
        cv.put(hexc("#24150A"), cv.cov(bar - 0.7) * 0.8)
        cv.put(ramp((cv.Y - (CY - 20)) / 40, [(0, "#7A5A22"), (0.3, "#E9C46A"), (0.55, "#A98232"), (0.8, "#F3D98A"), (1, "#6E4F1C")]), cv.cov(bar))
        cv.bevel(bar, 1.2, 0.4)
    else:
        ch = sd_path(cv, chevron(cx - 1, CY, 8, 30), 2.3)
        cv.glow(ch, warm, 5, 0.7, mask=cv.cov(d))
        cv.put(ramp((cv.Y - (CY - 15)) / 30, [(0, "#FFD98A"), (0.5, "#FFF4D6"), (1, "#FFD98A")]), cv.cov(ch))


def sk_led(cv, p):
    """An open metal frame holding ten LED segments; pulled they light as a level meter, green to red."""
    bw = 18 + 4 * p
    xa, xb = W - 4 - bw, W - 4
    fr = sd_box(cv, xa, CY - 106, xb, CY + 106, 5)
    if p:
        cv.glow(fr, hexc("#5DFF9A"), 7, 0.25)
    cv.shadow(fr, a=0.35)
    cv.put(hexc("#06080A"), cv.cov(fr) * 0.72)
    ring = np.abs(fr + 1.1) - 1.1
    cv.put(ramp((cv.X - xa) / bw, [(0, "#6B7480"), (1, "#3A424C")]), cv.cov(ring))
    cv.bevel(fr, 2.2, 0.35, mask=cv.cov(ring))
    for i in range(10):
        y = CY - 94 + i * 20.9 + 10.45 - 10.45
        seg = sd_box(cv, xa + 3.6, y - 7, xb - 3.6, y + 7, 1.6)
        k = abs(i - 4.5) / 4.5
        if p:
            col = ramp(np.full_like(cv.X, k), [(0, "#39FF88"), (0.55, "#FFE14D"), (1, "#FF4D4D")])[0, 0]
            cv.glow(seg, col, 3.5, 0.55)
            cv.put(mixc(col, WHITE, 0.25), cv.cov(seg))
            cv.put(WHITE, cv.cov(seg + 3.2) * 0.35)
        else:
            cv.put(hexc("#16312A") if k < 0.6 else hexc("#2A2A18") if k < 0.9 else hexc("#321818"), cv.cov(seg))
            cv.put(WHITE, cv.cov(sd_box(cv, xa + 4.6, y - 6, xb - 4.6, y - 4.6, 0.6)) * 0.12)


def sk_cartridge(cv, p):
    """A game-cartridge shell: one clipped corner, a key notch, a paper label and a ribbed grip."""
    bw = 32 + 6 * p
    x0 = W - bw
    shell = sd_poly(cv, [(W + 2, CY - 96), (x0 + 11, CY - 96), (x0, CY - 85), (x0, CY + 96), (W + 2, CY + 96)])
    d = np.maximum(shell, -sd_box(cv, x0 - 2, CY + 74, x0 + 4, CY + 84, 1))
    if p:
        cv.glow(d, hexc("#FFD166"), 5, 0.3)
    cv.shadow(d)
    base = ramp((cv.X - x0) / bw, [(0, "#A3A5AC"), (1, "#7A7C83")]) * (1.06 if p else 1.0)
    base = base * (0.97 + 0.06 * vnoise(cv, 0.9, 0.9, 31))[..., None]
    cv.put(np.clip(base, 0, 1), cv.cov(d))
    cv.bevel(d, 2.5, 0.45)
    for y in np.arange(CY + 30, CY + 69, 5.5):
        cv.put(hexc("#55575D"), cv.cov(sd_seg(cv, x0 + 6, y, W - 4, y, 1.0)) * 0.9)
        cv.put(WHITE, cv.cov(sd_seg(cv, x0 + 6, y + 1.6, W - 4, y + 1.6, 0.55)) * 0.35)
    lab = sd_box(cv, x0 + 6, CY - 78, W - 5, CY + 18, 3)
    cv.put(hexc("#55575D"), cv.cov(lab - 0.9) * 0.8)
    paper = ramp((cv.Y - (CY - 78)) / 96, [(0, "#E9E2D0"), (1, "#CFC6B0")]) * (1.05 if p else 1.0)
    cv.put(np.clip(paper, 0, 1), cv.cov(lab))
    cv.put(hexc("#2B59C3"), cv.cov(np.maximum(lab, cv.Y - (CY - 66))))
    cv.put(hexc("#E63946"), cv.cov(np.maximum(lab, np.abs(cv.Y - (CY - 62)) - 1.2)))
    xc = x0 + 6 + (W - 5 - x0 - 6) / 2
    for y in (CY + 6, CY + 11):
        cv.put(hexc("#3A3A40"), cv.cov(sd_seg(cv, xc - 6, y, xc + 6, y, 0.45)) * 0.35)
    arrow = sd_poly(cv, [(xc - 7, CY - 22), (xc + 5, CY - 31), (xc + 5, CY - 13)])
    if p:
        cv.glow(arrow, hexc("#E63946"), 4, 0.55, mask=cv.cov(lab))
        cv.put(hexc("#E63946"), cv.cov(arrow))
    else:
        cv.put(hexc("#3A3A40"), cv.cov(arrow))


def sk_steel(cv, p):
    """A pointed, riveted plate of brushed steel; pulled it extends and its slanted edges light ice blue."""
    bw = 30 + 6 * p
    x0 = W - bw
    pts = [(W + 3, CY - 102), (x0 + 12, CY - 102), (x0, CY), (x0 + 12, CY + 102), (W + 3, CY + 102)]
    d = sd_poly(cv, pts)
    ice = hexc("#5CC8FF")
    if p:
        cv.glow(d, ice, 6, 0.55)
    cv.shadow(d)
    streak = vnoise(cv, 0.35, 30, 41) * 0.6 + vnoise(cv, 0.8, 60, 42) * 0.4
    metal = ramp((cv.X - x0) / bw, [(0, "#7E858E"), (0.22, "#D9DFE6"), (0.45, "#99A0A9"), (0.75, "#C9CFD6"), (1, "#767D86")])
    cv.put(np.clip(metal * (0.88 + 0.24 * streak)[..., None], 0, 1), cv.cov(d))
    cv.bevel(d, 2.2, 0.55)
    rivets = []
    for t in (0.15, 0.38, 0.62, 0.85):
        for sgn in (-1, 1):
            y = CY + sgn * 102 * (1 - t)
            x = x0 + 12 * (1 - t) + 6.5
            rivets.append((x, y))
    rivets += [(W - 6, CY - 92), (W - 6, CY + 92)]
    for x, y in rivets:
        rv = sd_circle(cv, x, y, 2.3)
        cv.put(BLACK, cv.cov(sd_circle(cv, x + 0.5, y + 0.8, 2.5)) * 0.35)
        cv.put(ramp((cv.Y - (y - 2.3)) / 4.6, [(0, "#F2F5F8"), (1, "#6B727B")]), cv.cov(rv))
        cv.put(WHITE, cv.cov(sd_circle(cv, x - 0.8, y - 0.8, 0.7)) * 0.8)
    if p:
        sweep = np.exp(-(((cv.X - x0) * 1.0 + (cv.Y - CY) * 0.35 - bw * 0.5) / 3) ** 2)
        cv.put(WHITE, sweep * 0.35 * cv.cov(d))
        edge = cv.cov(np.abs(d + 0.7) - 0.7) * smooth(x0 + 15, x0 + 11, cv.X)
        cv.put(mixc(ice, WHITE, 0.3), edge * 0.95)


def sk_carbon(cv, p):
    """An asymmetric aero fin in woven carbon with red stitching; pulled a red light strip runs along its curve."""
    bulge = 44 + 8 * p
    pts = [(W + 3, CY - 104)]
    a, c, b = (W - 6, CY - 104), (W - bulge, CY + 70), (W - 10, CY + 104)
    for i in range(25):
        t = i / 24
        pts.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]))
    pts.append((W + 3, CY + 104))
    d = sd_poly(cv, pts)
    red = hexc("#FF2D3D")
    if p:
        cv.glow(d, red, 6, 0.3)
    cv.shadow(d)
    cs = 3.0
    u, v = cv.X / cs, cv.Y / cs
    i, j = np.floor(u), np.floor(v)
    fu, fv = u - i, v - j
    hor = np.mod(i - j, 4) < 2
    sheen = np.where(hor, np.sin(np.pi * fv), np.sin(np.pi * fu)) ** 1.5
    edge = np.where(hor, np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv))
    val = (0.2 + 0.8 * sheen) * (0.75 + 0.25 * smooth(0, 0.12, edge))
    cv.put(ramp(val, [(0, "#0F1012"), (0.6, "#2A2C31"), (1, "#4C4F57")]), cv.cov(d))
    cv.put(WHITE, np.exp(-((d + 6) / 3) ** 2) * 0.12 * cv.cov(d))
    cv.bevel(d, 3, 0.4)
    stitch = np.exp(-((d + 3.4) / 0.5) ** 2) * (np.mod(cv.Y, 5) < 3) * (cv.X < W - 2)
    cv.put(hexc("#D7263D"), stitch * 0.95)
    band = np.abs(d + 8.5) - 1.3
    reach = smooth(CY - 70, CY - 50, cv.Y) * smooth(CY + 96, CY + 84, cv.Y)
    cv.put(hexc("#060607"), cv.cov(band - 0.7) * reach)
    if p:
        cv.glow(band, red, 4.5, 0.75 * reach, inside=True, mask=cv.cov(d))
        cv.put(hexc("#FF3B4A"), cv.cov(band) * reach)
        cv.put(hexc("#FFD0D5"), cv.cov(np.abs(d + 8.5) - 0.5) * reach)
    else:
        cv.put(hexc("#4A0E14"), cv.cov(band) * reach)


def sk_gold(cv, p):
    """A gold scepter: rod, orb finials, collars, wall brackets and a set diamond that blazes when pulled."""
    rx = W - 13
    rod = sd_seg(cv, rx, CY - 80, rx, CY + 80, 2.7)
    orbs = np.minimum(sd_circle(cv, rx, CY - 88, 7.5), sd_circle(cv, rx, CY + 88, 7.5))
    collars = np.minimum(sd_box(cv, rx - 5, CY - 78, rx + 5, CY - 73, 1.5), sd_box(cv, rx - 5, CY + 73, rx + 5, CY + 78, 1.5))
    brackets = np.minimum(sd_seg(cv, rx, CY - 48, W + 2, CY - 48, 1.6), sd_seg(cv, rx, CY + 48, W + 2, CY + 48, 1.6))
    mount = sd_poly(cv, [(rx, CY - 19), (rx + 11, CY), (rx, CY + 19), (rx - 11, CY)])
    d = np.minimum.reduce([rod, orbs, collars, brackets, mount])
    warm = hexc("#FFD36B")
    if p:
        cv.glow(d, warm, 8, 0.5)
    cv.shadow(d, a=0.38)
    cv.put(hexc("#D4A537"), cv.cov(d))
    cv.bevel(d, 3.2, 0.7, hi=hexc("#FFF3C0"), lo=hexc("#5A3A06"))
    for oy in (CY - 88, CY + 88):
        cv.put(WHITE, cv.cov(sd_circle(cv, rx - 2.5, oy - 2.8, 1.8)) * 0.75)
    gem = sd_poly(cv, [(rx, CY - 13), (rx + 7.5, CY), (rx, CY + 13), (rx - 7.5, CY)])
    quad = (cv.X > rx).astype(F32) + 2 * (cv.Y > CY).astype(F32)
    facets = np.choose(quad.astype(np.int32), [F32(0.95), F32(0.55), F32(0.7), F32(0.35)])
    gcol = ramp(facets + 0.25 * p, [(0, "#3F8FC8"), (0.5, "#A9E4FF"), (1, "#FFFFFF")])
    cv.put(gcol, cv.cov(gem))
    cv.put(WHITE, cv.cov(np.abs(gem + 0.4) - 0.4) * 0.6)
    if p:
        cv.glow(gem, hexc("#BFF4FF"), 5, 0.8)
        sparkle(cv, rx - 10, CY - 14, 10, WHITE, 0.95)
        sparkle(cv, rx + 4, CY - 92, 7, hexc("#FFF6D8"), 0.9)
        sparkle(cv, rx - 7, CY + 84, 6, hexc("#FFF6D8"), 0.85)


def sk_crystal(cv, p):
    """A faceted ice shard (Voronoi facets, translucent); pulled it grows and lights up from inside."""
    e = 8 * p
    pts = [(W + 1, CY - 114), (W - 20 - e * 0.5, CY - 94), (W - 34 - e, CY - 40), (W - 37 - e, CY + 6),
           (W - 31 - e, CY + 58), (W - 17 - e * 0.5, CY + 104), (W + 1, CY + 116)]
    d = sd_poly(cv, pts)
    if p:
        cv.glow(d, hexc("#7FE3FF"), 9, 0.55)
    cv.shadow(d, a=0.25)
    seeds = [(W - 8, CY - 96), (W - 22, CY - 60), (W - 10, CY - 30), (W - 28 - e * 0.5, CY - 12), (W - 12, CY + 14),
             (W - 25 - e * 0.5, CY + 40), (W - 9, CY + 70), (W - 20, CY + 92)]
    vals = np.array([0.2, 0.75, 0.45, 0.9, 0.35, 0.62, 0.15, 0.5], F32)
    D = np.stack([np.hypot(cv.X - sx, cv.Y - sy) for sx, sy in seeds])
    v = vals[np.argmin(D, 0)]
    Ds = np.sort(D, 0)
    col = ramp(v * 0.8 + 0.2 * np.clip(1 - (cv.X - (W - 44)) / 44, 0, 1), [(0, "#2F7FB8"), (0.4, "#5EC8F2"), (0.75, "#A6E8FF"), (1, "#EFFCFF")])
    if p:
        col = np.clip(col * 1.12, 0, 1)
    cv.put(col, cv.cov(d) * (0.72 + 0.1 * v + 0.12 * p))
    cv.put(WHITE, np.exp(-((Ds[1] - Ds[0]) / 1.1) ** 2) * 0.55 * cv.cov(d + 0.5))
    cv.put(WHITE, cv.cov(np.abs(d + 0.6) - 0.6) * 0.85)
    if p:
        L = np.exp(-((cv.X - (W - 16)) ** 2 / (2 * 12 ** 2) + (cv.Y - CY) ** 2 / (2 * 55 ** 2)))
        cv.put(hexc("#E9FDFF"), L * 0.7 * cv.cov(d))
        sparkle(cv, W - 34 - e, CY - 50, 8, WHITE, 0.95)
        sparkle(cv, W - 12, CY + 62, 6, WHITE, 0.85)


def sk_holo(cv, p):
    """A holographic ticket stub with side bites and a perforation; pulled the foil shifts hue and sparkles."""
    bw = 26 + 5 * p
    x0, x1 = W - 4 - bw, W - 4
    py = CY + 52
    rect = sd_box(cv, x0, CY - 96, x1, CY + 96, 3.5)
    d = np.maximum.reduce([rect, -sd_circle(cv, x0, py, 5), -sd_circle(cv, x1, py, 5)])
    if p:
        gl = ramp((cv.Y - (CY - 110)) / 220, [(0, "#FF9AE0"), (0.5, "#FFF3A6"), (1, "#8AF2FF")])
        cv.glow(d, gl, 9, 0.5)
    cv.shadow(d, a=0.35)
    n = vnoise(cv, 10, 30, 61)
    hue = 0.004 * (cv.X * 4 + cv.Y * 1.2) + 0.35 * n + 0.12 * p
    rgb = hsv_rgb(hue, F32(0.32 + 0.25 * p), F32(0.97))
    lines = 0.5 + 0.5 * np.sin((cv.X * 0.8 + cv.Y * 0.45) * 2.4)
    perf = np.minimum.reduce([sd_circle(cv, xx, py, 0.9) for xx in np.arange(x0 + 7, x1 - 5, 3.6)])
    cv.put(rgb * (0.94 + 0.06 * lines)[..., None], cv.cov(d) * (1 - cv.cov(perf)))
    for off, a in ((-40 + 30 * p, 0.38), (25 + 30 * p, 0.25)):
        band = np.exp(-(((cv.X - x0) * 1.4 + (cv.Y - CY) * 0.6 - off) / 5) ** 2)
        cv.put(WHITE, band * a * cv.cov(d))
    sx, sy = (x0 + x1) / 2, CY - 34
    seal = np.hypot(cv.X - sx, cv.Y - sy)
    rings = (0.5 + 0.5 * np.cos(seal * 2.2)) * cv.cov(seal - 9)
    cv.put(hsv_rgb(np.arctan2(cv.Y - sy, cv.X - sx) / (2 * np.pi) + 0.2 * p, F32(0.5), F32(1.0)), rings * 0.45)
    cv.put(WHITE, cv.cov(np.abs(seal - 9) - 0.45) * 0.7)
    cv.bevel(d, 2.0, 0.22)
    cv.put(WHITE, cv.cov(np.abs(d + 0.5) - 0.5) * 0.9)
    if p:
        sparkle(cv, x0 + 3, CY - 66, 8, WHITE, 0.95)
        sparkle(cv, x1 - 4, CY + 8, 6, WHITE, 0.9)
        sparkle(cv, x0 - 5, CY + 80, 7, WHITE, 0.85)


def sk_cyber(cv, p):
    """An angular notched blade with circuit traces and a hazard band; pulled the blade extends and lights."""
    e = 6 * p
    x0 = W - 34 - e
    pts = [(W + 2, CY - 102), (x0 + 12, CY - 102), (x0, CY - 88), (x0, CY - 30), (x0 + 8, CY - 22), (x0 + 8, CY + 22),
           (x0, CY + 30), (x0, CY + 88), (x0 + 12, CY + 102), (W + 2, CY + 102)]
    d = sd_poly(cv, pts)
    mag, cyan = hexc("#FF2BD6"), hexc("#2AF5FF")
    if p:
        cv.glow(d, mag, 8, 0.55)
    cv.shadow(d)
    cv.put(ramp((cv.X - x0) / (W - x0), [(0, "#161B30"), (1, "#0A0D18")]), cv.cov(d))
    grid = (np.abs(np.mod(cv.Y, 6) - 3) > 2.6) | (np.abs(np.mod(cv.X - x0, 6) - 3) > 2.6)
    cv.put(cyan, grid * 0.06 * cv.cov(d + 2))
    hz = cv.cov(np.maximum.reduce([d + 2, np.abs(cv.Y - (CY - 92)) - 3.5, x0 + 12 - cv.X]))
    stripes = np.mod(cv.X + cv.Y, 6) < 3
    cv.put(np.where(stripes[..., None], hexc("#FFD400"), hexc("#14151A")), hz * 0.9)
    paths = [[(W - 5, CY - 72), (W - 13, CY - 64), (W - 13, CY - 34), (x0 + 16, CY - 20)],
             [(W - 5, CY + 72), (W - 13, CY + 64), (W - 13, CY + 34), (x0 + 16, CY + 20)],
             [(x0 + 16, CY - 10), (x0 + 16, CY + 10)]]
    dt = np.minimum.reduce([sd_path(cv, pp, 0.7) for pp in paths])
    nodes = np.minimum.reduce([sd_circle(cv, x, y, 1.8) for pp in paths for (x, y) in (pp[0], pp[-1])])
    tr = np.minimum(dt, nodes)
    if p:
        cv.glow(tr, cyan, 3.5, 0.85, mask=cv.cov(d))
        cv.put(hexc("#C8FCFF"), cv.cov(tr))
    else:
        cv.put(cyan, cv.cov(dt) * 0.45)
        cv.put(cyan, cv.cov(nodes) * 0.6)
    cv.put(mixc(mag, WHITE, 0.15 * p), cv.cov(np.abs(d + 0.8) - 0.8) * (0.75 + 0.25 * p))


def _neon_path():
    pts = [(W - 8, CY - 86), (W - 24, CY - 24)]
    a, c, b = (W - 24, CY - 24), (W - 34, CY), (W - 24, CY + 24)
    for i in range(1, 12):
        t = i / 12
        pts.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]))
    return pts + [(W - 24, CY + 24), (W - 8, CY + 86)]


def sk_neon(cv, p):
    """A bent glass neon tube with electrodes on a smoked mount; pulled the gas lights at full glow."""
    plate = tab(cv, 40, 214, 16)
    cv.put(hexc("#0A0B10"), cv.cov(plate) * 0.45)
    cv.put(WHITE, cv.cov(np.abs(plate + 0.5) - 0.5) * 0.12)
    pts = _neon_path()
    dt = sd_path(cv, pts, 0)
    tube = dt - 3.3
    if p:
        cv.glow(tube, hexc("#FF3DAF"), 11, 0.45)
        cv.glow(tube, hexc("#FF4FB8"), 4.5, 0.8)
        cv.put(hexc("#FF5EC0"), cv.cov(tube))
        cv.put(WHITE, cv.cov(dt - 1.6))
    else:
        cv.glow(tube, hexc("#FF4FB8"), 4, 0.22)
        cv.put(hexc("#FF8FD0"), cv.cov(tube) * 0.6)
        cv.put(hexc("#FFD6EE"), cv.cov(dt - 1.0) * 0.65)
    for end, prev in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        dx, dy = end[0] - prev[0], end[1] - prev[1]
        ln = math.hypot(dx, dy)
        ux, uy = dx / ln, dy / ln
        cap = sd_seg(cv, end[0] - ux * 1, end[1] - uy * 1, end[0] + ux * 5, end[1] + uy * 5, 3.8)
        cv.put(hexc("#3A3D45"), cv.cov(cap))
        cv.bevel(cap, 1.5, 0.45)


def sk_plasma(cv, p):
    """A glass orb on an arm and rail, filled with plasma filaments; pulled it flares and arcs to the glass."""
    R = 15 + 2 * p
    ox = W - 12 - R
    rail = sd_seg(cv, W - 4, CY - 92, W - 4, CY + 92, 1.8)
    caps = np.minimum(sd_circle(cv, W - 4, CY - 92, 3), sd_circle(cv, W - 4, CY + 92, 3))
    arm = sd_box(cv, ox + R - 2, CY - 3, W - 4, CY + 3, 1.5)
    hw = np.minimum.reduce([rail, caps, arm])
    orb = sd_circle(cv, ox, CY, R)
    blue = hexc("#4FC3FF")
    if p:
        cv.glow(orb, blue, 10, 0.55)
    cv.shadow(np.minimum(hw, orb), a=0.35)
    cv.put(ramp((cv.Y - (CY - 92)) / 184, [(0, "#9AA3AE"), (0.5, "#5B636E"), (1, "#3A414A")]), cv.cov(hw))
    cv.bevel(hw, 1.5, 0.45)
    cv.put(hexc("#05070F"), cv.cov(orb) * 0.92)
    rx, ry = cv.X - ox, cv.Y - CY
    r = np.hypot(rx, ry)
    th = np.arctan2(ry, rx)
    n = vnoise(cv, 4, 4, 71)
    lines = np.exp(-(np.sin(th * (4 + p) + n * 5 + r * 0.12) ** 2) / (0.03 + 0.02 * p))
    reach = smooth(R * (0.75 + 0.25 * p), R * 0.2, r)
    col = ramp(r / R, [(0, "#FFFFFF"), (0.3, "#9FE6FF"), (1, "#3A6BFF")])
    cv.put(col, lines * reach * cv.cov(orb) * (0.55 + 0.45 * p))
    core = np.exp(-(r / (2.5 + 1.5 * p)) ** 2)
    cv.put(WHITE, core * (0.8 + 0.2 * p))
    cv.put(blue, np.exp(-(r / (6 + 3 * p)) ** 2) * cv.cov(orb) * (0.35 + 0.3 * p))
    cv.put(hexc("#9FD8FF"), cv.cov(np.abs(orb + 0.7) - 0.7) * 0.6)
    spec = np.exp(-(((cv.X - (ox - R * 0.38)) / 2.6) ** 2 + ((cv.Y - (CY - R * 0.45)) / 1.6) ** 2))
    cv.put(WHITE, spec * 0.75 * cv.cov(orb))


def sk_arcade(cv, p):
    """Three chrome-ringed arcade buttons strung on a slim spine (bead silhouette); pulled they light up."""
    cx = W - 15.5
    ys = (CY - 50, CY, CY + 50)
    spine = sd_box(cv, W - 9, CY - 72, W + 10, CY + 72, 4)
    d = spine
    for y in ys:
        d = smin(d, sd_circle(cv, cx, y, 14), 5.0)
    if p:
        cv.glow(d, hexc("#FFB347"), 6, 0.3)
    cv.shadow(d)
    cv.put(ramp((cv.X - (W - 30)) / 30, [(0, "#22232A"), (1, "#0D0E11")]), cv.cov(d))
    cv.bevel(d, 3, 0.35)
    for xa, xb, col in ((W - 7.5, W - 6.2, "#E8423F"), (W - 5.2, W - 4.0, "#F5C518")):
        s = np.maximum(sd_box(cv, xa, CY - 70, xb, CY + 70, 0.5), d + 1.0)
        cv.put(hexc(col) if not p else mixc(col, WHITE, 0.25), cv.cov(s) * 0.85)
    idle_cols, lit_cols = ["#A92B29", "#B8900F", "#1F56A8"], ["#FF5A55", "#FFD84A", "#4A9BFF"]
    for y, c0, c1 in zip(ys, idle_cols, lit_cols):
        col = hexc(c1 if p else c0)
        rb = sd_circle(cv, cx, y, 10.6)
        cv.put(ramp((cv.Y - (y - 10.6)) / 21.2, [(0, "#E2E5EA"), (0.5, "#8D929B"), (1, "#4B4F57")]), cv.cov(rb))
        cv.put(hexc("#0A0A0C"), cv.cov(sd_circle(cv, cx, y, 9.0)))
        dome = sd_circle(cv, cx, y, 8.2)
        if p:
            cv.glow(dome, col, 5, 0.6)
        hl = np.exp(-((cv.X - (cx - 2.5)) ** 2 + (cv.Y - (y - 3)) ** 2) / (2 * 3.2 ** 2))
        shade = np.clip((cv.Y - y) / 8.2, 0, 1) * (0.1 if p else 0.3)
        dcol = col[None, None, :] * (1 - shade[..., None]) + (WHITE - col)[None, None, :] * (hl * (0.45 if p else 0.3))[..., None]
        cv.put(np.clip(dcol, 0, 1), cv.cov(dome))
        cv.put(WHITE, cv.cov(sd_circle(cv, cx - 2.6, y - 3.4, 1.6)) * 0.7)


# ----------------------------------------------------------------------------- catalogue data
CATEGORIES = ["minimal", "retro", "material", "neon", "premium"]

CAT_LABELS = {
    "minimal": dict(en="Minimal", ar="بسيط", cs="Minimalistické", de="Minimal", es="Minimalistas", fa="مینیمال", fr="Minimalistes", hi="न्यूनतम", id="Minimalis", it="Minimali", ja="ミニマル", ko="미니멀", pl="Minimalistyczne", pt="Minimalistas", ru="Минимализм", tr="Minimal", uk="Мінімалізм", zh="极简"),
    "retro": dict(en="Retro", ar="كلاسيكي", cs="Retro", de="Retro", es="Retro", fa="رترو", fr="Rétro", hi="रेट्रो", id="Retro", it="Retrò", ja="レトロ", ko="레트로", pl="Retro", pt="Retrô", ru="Ретро", tr="Retro", uk="Ретро", zh="复古"),
    "material": dict(en="Materials", ar="خامات", cs="Materiály", de="Materialien", es="Materiales", fa="جنس‌ها", fr="Matières", hi="सामग्री", id="Material", it="Materiali", ja="素材", ko="소재", pl="Materiały", pt="Materiais", ru="Материалы", tr="Malzemeler", uk="Матеріали", zh="材质"),
    "neon": dict(en="Neon", ar="نيون", cs="Neon", de="Neon", es="Neón", fa="نئون", fr="Néon", hi="नियॉन", id="Neon", it="Neon", ja="ネオン", ko="네온", pl="Neon", pt="Neon", ru="Неон", tr="Neon", uk="Неон", zh="霓虹"),
    "premium": dict(en="Premium", ar="فاخر", cs="Prémiové", de="Premium", es="Prémium", fa="ممتاز", fr="Premium", hi="प्रीमियम", id="Premium", it="Premium", ja="プレミアム", ko="프리미엄", pl="Premium", pt="Premium", ru="Премиум", tr="Premium", uk="Преміум", zh="尊享"),
}

# Each category gets its own kind of mock game screen in the previews.
SCENE_KIND = {"minimal": "dusk", "retro": "pixel", "material": "road", "neon": "synth", "premium": "space"}

# id, painter, Pro, category, tint, preview accent (tint skins), backdrop pair, scene variant, swatch, featured
SKINS = [
    ("handle-hairline", sk_hairline, False, "minimal", True, "#4FC3F7", ("#0C1722", "#1A3245"), 0, ["#0C1722", "#1A3245", "#4FC3F7", "#E1F5FE"], False),
    ("handle-ribbon", sk_ribbon, False, "minimal", True, "#FF7A59", ("#1E100C", "#3A2018"), 1, ["#1E100C", "#3A2018", "#FF7A59", "#FFE0D6"], False),
    ("handle-grip-ridges", sk_ridges, False, "minimal", True, "#5EE6A8", ("#0A1A14", "#173528"), 2, ["#0A1A14", "#173528", "#5EE6A8", "#D9FBEA"], False),
    ("handle-pixel-tab", sk_pixel, False, "retro", True, "#FFD54A", ("#1C180A", "#3A3214"), 0, ["#1C180A", "#3A3214", "#FFD54A", "#FFF4C2"], False),
    ("handle-dpad-tab", sk_dpad, False, "retro", False, None, ("#16171C", "#2C2F38"), 1, ["#1C1E24", "#3B3F49", "#FFB23E", "#6B707C"], False),
    ("handle-shoulder", sk_shoulder, False, "retro", False, None, ("#0D1320", "#1C2A40"), 2, ["#0E0F12", "#30333B", "#4DA3FF", "#E6F1FF"], False),
    ("handle-cartridge", sk_cartridge, False, "retro", False, None, ("#17181C", "#2E3036"), 0, ["#7A7C83", "#A3A5AC", "#E9E2D0", "#E63946"], False),
    ("handle-walnut", sk_walnut, False, "material", False, None, ("#1C120B", "#3A2618"), 0, ["#3A2414", "#7D5232", "#E9C46A", "#FFC46B"], False),
    ("handle-led-segments", sk_led, False, "neon", False, None, ("#071410", "#10281E"), 0, ["#06080A", "#39FF88", "#FFE14D", "#FF4D4D"], False),
    ("handle-riveted-steel", sk_steel, True, "material", False, None, ("#10161E", "#26313F"), 1, ["#767D86", "#D9DFE6", "#99A0A9", "#5CC8FF"], False),
    ("handle-carbon-fin", sk_carbon, True, "material", False, None, ("#121214", "#2A2B30"), 2, ["#0F1012", "#2A2C31", "#D7263D", "#FF2D3D"], False),
    ("handle-royal-scepter", sk_gold, True, "premium", False, None, ("#1A1206", "#3A2A0C"), 0, ["#5A3A06", "#D4A537", "#FFF3C0", "#A9E4FF"], False),
    ("handle-crystal-shard", sk_crystal, True, "premium", False, None, ("#08141E", "#123049"), 1, ["#2F7FB8", "#5EC8F2", "#A6E8FF", "#EFFCFF"], False),
    ("handle-holo-ticket", sk_holo, True, "premium", False, None, ("#120E1E", "#1E2A3A"), 2, ["#FF9AE0", "#FFF3A6", "#8AF2FF", "#F5F5FF"], True),
    ("handle-cyber-blade", sk_cyber, True, "neon", False, None, ("#0A0B16", "#1A1530"), 1, ["#0A0D18", "#161B30", "#FF2BD6", "#2AF5FF"], False),
    ("handle-neon-bracket", sk_neon, True, "neon", False, None, ("#150812", "#2A1026"), 2, ["#0A0B10", "#FF4FB8", "#FF8FD0", "#FFD6EE"], False),
    ("handle-plasma-orb", sk_plasma, True, "neon", False, None, ("#060A16", "#0F1E36"), 0, ["#05070F", "#3A6BFF", "#9FE6FF", "#FFFFFF"], False),
    ("handle-arcade-buttons", sk_arcade, True, "retro", False, None, ("#140C0C", "#2C1C16"), 2, ["#0D0E11", "#E8423F", "#F5C518", "#4A9BFF"], False),
]

# name ≤ 40, description ≤ 160; every line is a natural translation (no placeholders).
TEXT = {
    "handle-hairline": {
        "en": ("Hairline", "A whisper-thin line in your accent colour that grows longer and glows when you pull it."),
        "ar": ("خط رفيع", "خط رفيع للغاية بلون التمييز الخاص بك يطول ويتوهج عند سحبه."),
        "cs": ("Vlasová linka", "Tenoučká linka v barvě vašeho akcentu, která se při tažení prodlouží a rozzáří."),
        "de": ("Haarlinie", "Eine hauchdünne Linie in deiner Akzentfarbe, die beim Ziehen länger wird und leuchtet."),
        "es": ("Línea fina", "Una línea finísima en tu color de acento que se alarga y brilla al tirar de ella."),
        "fa": ("خط مویی", "خطی بسیار نازک به رنگ تأکیدی شما که هنگام کشیدن بلندتر می‌شود و می‌درخشد."),
        "fr": ("Trait fin", "Un trait ultrafin aux couleurs de votre accent, qui s'allonge et s'illumine quand vous le tirez."),
        "hi": ("बारीक रेखा", "आपके एक्सेंट रंग की बेहद पतली रेखा, जो खींचने पर लंबी होकर चमक उठती है।"),
        "id": ("Garis Tipis", "Garis super tipis berwarna aksen Anda yang memanjang dan menyala saat ditarik."),
        "it": ("Linea sottile", "Una linea sottilissima nel tuo colore d'accento che si allunga e si illumina quando la tiri."),
        "ja": ("ヘアライン", "アクセントカラーの極細ライン。引くと伸びて光ります。"),
        "ko": ("헤어라인", "강조 색상의 아주 가는 선으로, 당기면 길어지며 빛납니다."),
        "pl": ("Cienka linia", "Cieniutka linia w kolorze akcentu, która wydłuża się i świeci, gdy ją pociągniesz."),
        "pt": ("Linha fina", "Uma linha finíssima na sua cor de destaque que se alonga e brilha ao ser puxada."),
        "ru": ("Тонкая линия", "Едва заметная линия в акцентном цвете, которая удлиняется и светится, когда её тянешь."),
        "tr": ("İnce Çizgi", "Vurgu renginizde, çektiğinizde uzayıp parlayan incecik bir çizgi."),
        "uk": ("Тонка лінія", "Ледь помітна лінія в акцентному кольорі, що подовжується й світиться, коли її тягнеш."),
        "zh": ("细线", "强调色的极细线条，拉动时会伸长并发光。"),
    },
    "handle-ribbon": {
        "en": ("Ribbon Bookmark", "A swallowtail ribbon in your accent colour, folded over the edge, that unfurls when pulled."),
        "ar": ("شريط إشارة", "شريط بذيل مشقوق بلون التمييز، مطوي فوق الحافة، ينبسط عند السحب."),
        "cs": ("Stužka záložky", "Stuha s vlaštovčím ocasem v barvě akcentu přehnutá přes okraj, která se při tažení rozvine."),
        "de": ("Lesebändchen", "Ein Schwalbenschwanz-Band in deiner Akzentfarbe, über den Rand gefaltet, das sich beim Ziehen entrollt."),
        "es": ("Cinta marcapáginas", "Una cinta de cola de golondrina en tu color de acento, doblada sobre el borde, que se despliega al tirar."),
        "fa": ("روبان نشانک", "روبانی دم‌چلچله‌ای به رنگ تأکیدی که روی لبه تا خورده و هنگام کشیدن باز می‌شود."),
        "fr": ("Signet ruban", "Un ruban à queue d'aronde aux couleurs de votre accent, plié sur le bord, qui se déroule quand on tire."),
        "hi": ("रिबन बुकमार्क", "आपके एक्सेंट रंग का दोफाँक सिरे वाला रिबन, किनारे पर मुड़ा हुआ, जो खींचने पर खुल जाता है।"),
        "id": ("Pita Pembatas", "Pita ekor walet berwarna aksen yang terlipat di tepi dan terurai saat ditarik."),
        "it": ("Nastro segnalibro", "Un nastro a coda di rondine nel tuo colore d'accento, ripiegato sul bordo, che si srotola quando tiri."),
        "ja": ("リボンしおり", "端に折り掛けたアクセントカラーのツバメの尾形リボン。引くと広がります。"),
        "ko": ("리본 책갈피", "가장자리에 접혀 걸린 강조 색상의 제비꼬리 리본으로, 당기면 펼쳐집니다."),
        "pl": ("Wstążka zakładki", "Wstążka z jaskółczym ogonem w kolorze akcentu, przełożona przez krawędź, która rozwija się po pociągnięciu."),
        "pt": ("Fita marcadora", "Uma fita em cauda de andorinha na sua cor de destaque, dobrada sobre a borda, que se desenrola ao puxar."),
        "ru": ("Лента-закладка", "Лента с вырезом «ласточкин хвост» в акцентном цвете, перекинутая через край; разворачивается, когда тянешь."),
        "tr": ("Kurdele Ayraç", "Vurgu renginizde, kenara katlanmış ve çektiğinizde açılan kırlangıç kuyruklu bir kurdele."),
        "uk": ("Стрічка-закладка", "Стрічка з вирізом «ластівчин хвіст» в акцентному кольорі, перекинута через край; розгортається, коли тягнеш."),
        "zh": ("丝带书签", "折挂在边缘的强调色燕尾丝带，拉动时舒展开来。"),
    },
    "handle-grip-ridges": {
        "en": ("Grip Ridges", "Tactile ridges in your accent colour that stretch into an arrow as you pull."),
        "ar": ("نتوءات الإمساك", "نتوءات ملموسة بلون التمييز تمتد لتشكّل سهماً أثناء السحب."),
        "cs": ("Úchopová žebra", "Hmatová žebra v barvě akcentu, která se při tažení protáhnou do tvaru šipky."),
        "de": ("Griffrillen", "Fühlbare Rillen in deiner Akzentfarbe, die sich beim Ziehen zu einem Pfeil strecken."),
        "es": ("Estrías de agarre", "Estrías táctiles en tu color de acento que se estiran en forma de flecha al tirar."),
        "fa": ("برجستگی‌های گیره", "برجستگی‌های لمسی به رنگ تأکیدی که هنگام کشیدن به شکل پیکان کشیده می‌شوند."),
        "fr": ("Stries de prise", "Des stries tactiles aux couleurs de votre accent qui s'étirent en flèche quand vous tirez."),
        "hi": ("ग्रिप धारियाँ", "आपके एक्सेंट रंग की उभरी धारियाँ, जो खींचते ही तीर के आकार में फैल जाती हैं।"),
        "id": ("Gerigi Genggam", "Gerigi bertekstur berwarna aksen yang memanjang membentuk panah saat ditarik."),
        "it": ("Rilievi di presa", "Rilievi tattili nel tuo colore d'accento che si allungano a forma di freccia mentre tiri."),
        "ja": ("グリップリッジ", "アクセントカラーの凹凸リッジ。引くと矢印の形に伸びます。"),
        "ko": ("그립 리지", "강조 색상의 촉감 있는 돌기로, 당기면 화살표 모양으로 늘어납니다."),
        "pl": ("Żeberka chwytu", "Wyczuwalne żeberka w kolorze akcentu, które przy pociągnięciu układają się w strzałkę."),
        "pt": ("Frisos de pegada", "Frisos táteis na sua cor de destaque que se esticam em forma de seta ao puxar."),
        "ru": ("Рифлёный хват", "Рельефные рёбра в акцентном цвете, которые вытягиваются в стрелку, пока тянешь."),
        "tr": ("Tutuş Sırtları", "Vurgu renginizde, çektikçe ok biçiminde uzayan dokulu sırtlar."),
        "uk": ("Рифлений хват", "Рельєфні ребра в акцентному кольорі, що витягуються у стрілку, поки тягнеш."),
        "zh": ("防滑棱纹", "强调色的触感棱纹，拉动时伸展成箭头形状。"),
    },
    "handle-pixel-tab": {
        "en": ("Pixel Tab", "A blocky 8-bit tab in your accent colour that shows a pixel arrow when pulled."),
        "ar": ("لسان بكسلي", "لسان مكعّب بأسلوب 8 بت بلون التمييز يظهر فيه سهم بكسلي عند السحب."),
        "cs": ("Pixelová záložka", "Kostičková 8bitová záložka v barvě akcentu, ve které se při tažení objeví pixelová šipka."),
        "de": ("Pixel-Lasche", "Eine kantige 8-Bit-Lasche in deiner Akzentfarbe, die beim Ziehen einen Pixelpfeil zeigt."),
        "es": ("Pestaña píxel", "Una pestaña pixelada de 8 bits en tu color de acento que muestra una flecha al tirar."),
        "fa": ("زبانه پیکسلی", "زبانه‌ای مکعبی به سبک ۸ بیتی به رنگ تأکیدی که هنگام کشیدن پیکانی پیکسلی نشان می‌دهد."),
        "fr": ("Onglet pixel", "Un onglet 8 bits tout en blocs aux couleurs de votre accent, qui affiche une flèche pixel quand on tire."),
        "hi": ("पिक्सेल टैब", "आपके एक्सेंट रंग का चौकोर 8-बिट टैब, जिसमें खींचने पर पिक्सेल तीर उभरता है।"),
        "id": ("Tab Piksel", "Tab kotak-kotak 8-bit berwarna aksen yang memunculkan panah piksel saat ditarik."),
        "it": ("Linguetta pixel", "Una linguetta squadrata a 8 bit nel tuo colore d'accento che mostra una freccia pixel quando tiri."),
        "ja": ("ピクセルタブ", "アクセントカラーのカクカクした8ビット風タブ。引くとドット絵の矢印が現れます。"),
        "ko": ("픽셀 탭", "강조 색상의 각진 8비트 탭으로, 당기면 픽셀 화살표가 나타납니다."),
        "pl": ("Pikselowa zakładka", "Kanciasta 8-bitowa zakładka w kolorze akcentu, w której po pociągnięciu pojawia się pikselowa strzałka."),
        "pt": ("Aba pixel", "Uma aba quadriculada de 8 bits na sua cor de destaque que mostra uma seta em pixels ao puxar."),
        "ru": ("Пиксельный язычок", "Угловатый 8-битный язычок в акцентном цвете: при натяжении на нём появляется пиксельная стрелка."),
        "tr": ("Piksel Sekme", "Vurgu renginizde, çektiğinizde piksel ok beliren köşeli 8 bit sekme."),
        "uk": ("Піксельний язичок", "Кутастий 8-бітний язичок в акцентному кольорі: коли тягнеш, на ньому з'являється піксельна стрілка."),
        "zh": ("像素拉片", "强调色的方块 8 位风拉片，拉动时显出像素箭头。"),
    },
    "handle-dpad-tab": {
        "en": ("D-Pad Tab", "A cross-shaped charcoal tab like half a d-pad; its arm extends and the arrow lights up."),
        "ar": ("لسان الأسهم", "لسان فحمي على شكل صليب كنصف لوحة أسهم؛ يمتد ذراعه ويضيء السهم عند السحب."),
        "cs": ("Křížová záložka", "Antracitová záložka ve tvaru kříže jako půlka směrového kříže; rameno se vysune a šipka rozsvítí."),
        "de": ("Steuerkreuz-Lasche", "Eine kreuzförmige Anthrazit-Lasche wie ein halbes Steuerkreuz; der Arm fährt aus, der Pfeil leuchtet."),
        "es": ("Pestaña cruceta", "Una pestaña grafito en forma de cruz, como media cruceta; su brazo se alarga y la flecha se ilumina."),
        "fa": ("زبانه دکمه جهت", "زبانه‌ای زغالی به شکل صلیب مثل نیمی از دکمه جهت؛ بازویش بیرون می‌آید و پیکان روشن می‌شود."),
        "fr": ("Onglet croix", "Un onglet anthracite en forme de croix, comme une demi-croix directionnelle ; son bras s'allonge et la flèche s'allume."),
        "hi": ("डी-पैड टैब", "आधे डी-पैड जैसा क्रॉस आकार का चारकोल टैब; खींचने पर इसकी भुजा बढ़ती है और तीर जलता है।"),
        "id": ("Tab D-Pad", "Tab arang berbentuk silang seperti separuh D-pad; lengannya memanjang dan panahnya menyala."),
        "it": ("Linguetta croce", "Una linguetta antracite a forma di croce, come mezza croce direzionale; il braccio si allunga e la freccia si accende."),
        "ja": ("十字キータブ", "十字キーの半分のような十字形のチャコールタブ。引くと腕が伸びて矢印が点灯します。"),
        "ko": ("방향키 탭", "방향키 절반 같은 십자 모양 차콜 탭으로, 당기면 팔이 늘어나고 화살표가 켜집니다."),
        "pl": ("Zakładka z krzyżakiem", "Grafitowa zakładka w kształcie krzyża jak pół krzyżaka; ramię się wysuwa, a strzałka zapala."),
        "pt": ("Aba de direcional", "Uma aba grafite em forma de cruz, como meio direcional; o braço se estende e a seta acende."),
        "ru": ("Язычок-крестовина", "Графитовый язычок в форме креста, как половина крестовины: плечо выдвигается, а стрелка загорается."),
        "tr": ("Yön Tuşu Sekmesi", "Yarım yön tuşu gibi artı biçimli kömür grisi bir sekme; kolu uzar ve ok yanar."),
        "uk": ("Язичок-хрестовина", "Графітовий язичок у формі хреста, як половина хрестовини: плече висувається, а стрілка спалахує."),
        "zh": ("十字键拉片", "宛如半个十字键的炭灰色十字形拉片，拉动时横臂伸出、箭头亮起。"),
    },
    "handle-shoulder": {
        "en": ("Shoulder Bumper", "A glossy curved bumper shaped like a shoulder button that glows blue when pulled."),
        "ar": ("زر الكتف", "زر لامع منحنٍ على شكل زر الكتف في وحدات التحكم يتوهج بالأزرق عند السحب."),
        "cs": ("Ramenní tlačítko", "Lesklé zakřivené tlačítko ve tvaru ramenní spouště, které se při tažení modře rozzáří."),
        "de": ("Schultertaste", "Eine glänzende, gewölbte Taste in Form einer Schultertaste, die beim Ziehen blau leuchtet."),
        "es": ("Gatillo superior", "Un botón curvo y brillante con forma de gatillo superior que brilla en azul al tirar."),
        "fa": ("دکمه شانه", "دکمه‌ای براق و خمیده به شکل دکمه شانه دسته بازی که هنگام کشیدن آبی می‌درخشد."),
        "fr": ("Gâchette d'épaule", "Une gâchette bombée et brillante en forme de bouton d'épaule qui s'illumine en bleu quand on tire."),
        "hi": ("शोल्डर बटन", "शोल्डर बटन जैसा चमकदार घुमावदार बम्पर, जो खींचने पर नीला चमकता है।"),
        "id": ("Tombol Bahu", "Bumper melengkung mengilap berbentuk tombol bahu yang menyala biru saat ditarik."),
        "it": ("Tasto dorsale", "Un tasto curvo e lucido a forma di dorsale che si illumina di blu quando lo tiri."),
        "ja": ("ショルダーボタン", "ショルダーボタン型の光沢のある曲面バンパー。引くと青く光ります。"),
        "ko": ("숄더 버튼", "숄더 버튼 모양의 광택 있는 곡면 범퍼로, 당기면 파랗게 빛납니다."),
        "pl": ("Przycisk ramienny", "Błyszczący, wygięty przycisk w kształcie spustu ramiennego, który świeci na niebiesko po pociągnięciu."),
        "pt": ("Botão de ombro", "Um botão curvo e brilhante no formato de gatilho de ombro que brilha em azul ao puxar."),
        "ru": ("Плечевая кнопка", "Глянцевая изогнутая кнопка в форме плечевого курка, которая светится синим, когда тянешь."),
        "tr": ("Omuz Tuşu", "Omuz tuşu biçiminde, çektiğinizde mavi parlayan parlak kavisli bir tuş."),
        "uk": ("Плечова кнопка", "Глянцева вигнута кнопка у формі плечового курка, що світиться синім, коли тягнеш."),
        "zh": ("肩键", "形似手柄肩键的光亮弧形按键，拉动时发出蓝光。"),
    },
    "handle-cartridge": {
        "en": ("Cartridge Tab", "A grey game-cartridge shell with a paper label and ribbed grip; the arrow lights up when pulled."),
        "ar": ("لسان الخرطوشة", "غلاف خرطوشة ألعاب رمادي بملصق ورقي ومقبض مضلّع، ويضيء السهم عند السحب."),
        "cs": ("Záložka kazety", "Šedé pouzdro herní kazety s papírovou etiketou a žebrovaným úchopem; šipka se při tažení rozsvítí."),
        "de": ("Modul-Lasche", "Ein graues Spielmodul-Gehäuse mit Papieretikett und gerippter Griffzone; der Pfeil leuchtet beim Ziehen."),
        "es": ("Pestaña cartucho", "Una carcasa gris de cartucho con etiqueta de papel y agarre estriado; la flecha se ilumina al tirar."),
        "fa": ("زبانه کارتریج", "بدنه خاکستری کارتریج بازی با برچسب کاغذی و دستگیره شیاردار؛ پیکان هنگام کشیدن روشن می‌شود."),
        "fr": ("Onglet cartouche", "Une coque grise de cartouche avec étiquette en papier et prise striée ; la flèche s'allume quand on tire."),
        "hi": ("कार्ट्रिज टैब", "कागज़ी लेबल और धारीदार पकड़ वाला ग्रे गेम कार्ट्रिज खोल; खींचने पर तीर जल उठता है।"),
        "id": ("Tab Kartrid", "Cangkang kartrid gim abu-abu berlabel kertas dan pegangan bergerigi; panahnya menyala saat ditarik."),
        "it": ("Linguetta cartuccia", "Un guscio grigio da cartuccia con etichetta di carta e presa rigata; la freccia si accende quando tiri."),
        "ja": ("カートリッジタブ", "紙ラベルと溝付きグリップのあるグレーのゲームカートリッジ。引くと矢印が点灯します。"),
        "ko": ("카트리지 탭", "종이 라벨과 홈 파인 그립이 있는 회색 게임 카트리지로, 당기면 화살표가 켜집니다."),
        "pl": ("Zakładka kartridża", "Szara obudowa kartridża z papierową etykietą i żebrowanym chwytem; strzałka zapala się po pociągnięciu."),
        "pt": ("Aba de cartucho", "Uma carcaça cinza de cartucho com rótulo de papel e pegada frisada; a seta acende ao puxar."),
        "ru": ("Картридж", "Серый корпус игрового картриджа с бумажной наклейкой и рифлёным хватом; стрелка загорается, когда тянешь."),
        "tr": ("Kartuş Sekmesi", "Kağıt etiketli, oluklu tutma yerli gri bir oyun kartuşu kabı; çektiğinizde ok yanar."),
        "uk": ("Картридж", "Сірий корпус ігрового картриджа з паперовою наліпкою та рифленим хватом; стрілка спалахує, коли тягнеш."),
        "zh": ("卡带拉片", "带纸质标签和防滑棱纹的灰色游戏卡带外壳，拉动时箭头亮起。"),
    },
    "handle-walnut": {
        "en": ("Walnut Grip", "Carved walnut with finger grooves and a brass inlay that glows warmly when you pull it."),
        "ar": ("مقبض الجوز", "خشب جوز منحوت بتجاويف للأصابع وتطعيم نحاسي يتوهج بدفء عند السحب."),
        "cs": ("Ořechový úchop", "Vyřezávaný ořech s prohlubněmi pro prsty a mosaznou intarzií, která se při tažení teple rozzáří."),
        "de": ("Walnussgriff", "Geschnitztes Walnussholz mit Fingermulden und Messingeinlage, die beim Ziehen warm aufleuchtet."),
        "es": ("Agarre de nogal", "Nogal tallado con huecos para los dedos y una incrustación de latón que brilla con calidez al tirar."),
        "fa": ("دستگیره گردویی", "چوب گردوی کنده‌کاری‌شده با شیار انگشت و منبت برنجی که هنگام کشیدن گرم می‌درخشد."),
        "fr": ("Prise en noyer", "Du noyer sculpté avec empreintes de doigts et incrustation de laiton qui rayonne quand vous tirez."),
        "hi": ("अखरोट ग्रिप", "उंगलियों के खाँचों वाली नक्काशीदार अखरोट की लकड़ी और पीतल की जड़ाई, जो खींचने पर गर्माहट से चमकती है।"),
        "id": ("Genggaman Walnut", "Kayu walnut berukir dengan lekuk jari dan tatahan kuningan yang berpendar hangat saat ditarik."),
        "it": ("Impugnatura in noce", "Noce intagliato con incavi per le dita e un intarsio in ottone che si accende di luce calda quando tiri."),
        "ja": ("ウォールナットグリップ", "指のくぼみを彫ったウォールナットに真鍮の象嵌。引くと温かく光ります。"),
        "ko": ("월넛 그립", "손가락 홈을 깎은 월넛에 황동 상감이 있어 당기면 따뜻하게 빛납니다."),
        "pl": ("Orzechowy uchwyt", "Rzeźbiony orzech z wgłębieniami na palce i mosiężną intarsją, która ciepło świeci po pociągnięciu."),
        "pt": ("Pegada de nogueira", "Nogueira entalhada com encaixes para os dedos e incrustação de latão que brilha ao puxar."),
        "ru": ("Ореховая рукоять", "Резной орех с выемками под пальцы и латунной вставкой, которая тепло светится, когда тянешь."),
        "tr": ("Ceviz Tutamak", "Parmak yuvalı oyma ceviz ve çektiğinizde sıcacık parlayan pirinç kakma."),
        "uk": ("Горіхове руків'я", "Різьблений горіх із виїмками під пальці та латунною вставкою, що тепло світиться, коли тягнеш."),
        "zh": ("胡桃木握柄", "雕有指槽的胡桃木配黄铜镶嵌，拉动时泛出暖光。"),
    },
    "handle-led-segments": {
        "en": ("LED Segments", "A slim frame of LED segments that sit dim and light up like a level meter when pulled."),
        "ar": ("مقاطع LED", "إطار نحيف من مقاطع LED خافتة تضيء كمقياس مستوى عند السحب."),
        "cs": ("LED segmenty", "Úzký rámeček s LED segmenty, které v klidu slabě svítí a při tažení se rozsvítí jako ukazatel úrovně."),
        "de": ("LED-Segmente", "Ein schmaler Rahmen mit LED-Segmenten, die gedimmt ruhen und beim Ziehen wie eine Pegelanzeige aufleuchten."),
        "es": ("Segmentos LED", "Un marco estrecho de segmentos LED tenues que se encienden como un medidor de nivel al tirar."),
        "fa": ("بخش‌های LED", "قابی باریک از بخش‌های LED کم‌نور که هنگام کشیدن مثل نمایشگر سطح روشن می‌شوند."),
        "fr": ("Segments LED", "Un cadre fin de segments LED, tamisés au repos, qui s'allument comme un vumètre quand on tire."),
        "hi": ("एलईडी खंड", "एलईडी खंडों वाला पतला फ़्रेम, जो आराम में धीमे रहते हैं और खींचने पर लेवल मीटर की तरह जलते हैं।"),
        "id": ("Segmen LED", "Bingkai ramping berisi segmen LED redup yang menyala seperti pengukur level saat ditarik."),
        "it": ("Segmenti LED", "Una cornice sottile di segmenti LED, tenui a riposo, che si accendono come un indicatore di livello quando tiri."),
        "ja": ("LEDセグメント", "細いフレームに並ぶLEDセグメント。普段はほのかに、引くとレベルメーターのように点灯します。"),
        "ko": ("LED 세그먼트", "얇은 프레임 속 LED 세그먼트가 평소엔 은은하다가 당기면 레벨 미터처럼 켜집니다."),
        "pl": ("Segmenty LED", "Smukła ramka z segmentami LED, przygaszonymi w spoczynku, które po pociągnięciu świecą jak wskaźnik poziomu."),
        "pt": ("Segmentos de LED", "Uma moldura fina de segmentos de LED, discretos em repouso, que acendem como um medidor de nível ao puxar."),
        "ru": ("LED-сегменты", "Узкая рамка со светодиодными сегментами: в покое едва тлеют, а при натяжении горят, как индикатор уровня."),
        "tr": ("LED Segmentler", "Beklerken loş duran, çektiğinizde seviye göstergesi gibi yanan LED segmentli ince bir çerçeve."),
        "uk": ("LED-сегменти", "Вузька рамка зі світлодіодними сегментами: у спокої ледь жевріють, а коли тягнеш, горять, як індикатор рівня."),
        "zh": ("LED 段码", "细框内的 LED 灯段，静止时微亮，拉动时像电平表一样亮起。"),
    },
    "handle-riveted-steel": {
        "en": ("Riveted Steel", "A pointed plate of brushed steel with rivets and an icy blue edge light when pulled."),
        "ar": ("فولاذ مبرشم", "صفيحة مدببة من الفولاذ المصقول بمسامير برشام وضوء حافة أزرق جليدي عند السحب."),
        "cs": ("Nýtovaná ocel", "Hrotitá deska z broušené oceli s nýty a ledově modrým světlem na hraně při tažení."),
        "de": ("Genieteter Stahl", "Eine spitz zulaufende Platte aus gebürstetem Stahl mit Nieten und eisblauem Kantenlicht beim Ziehen."),
        "es": ("Acero remachado", "Una placa en punta de acero cepillado con remaches y una luz azul hielo en el borde al tirar."),
        "fa": ("فولاد پرچ‌شده", "صفحه‌ای نوک‌تیز از فولاد براشد با پرچ‌ها و نور لبه آبی یخی هنگام کشیدن."),
        "fr": ("Acier riveté", "Une plaque pointue en acier brossé, rivetée, avec un liseré bleu glacier quand on tire."),
        "hi": ("रिवेटेड स्टील", "रिवेट जड़ी नुकीली ब्रश्ड स्टील प्लेट, जिसकी किनारी खींचने पर बर्फ़ीली नीली चमकती है।"),
        "id": ("Baja Berpaku Keling", "Pelat baja brushed runcing berpaku keling dengan cahaya tepi biru es saat ditarik."),
        "it": ("Acciaio rivettato", "Una piastra appuntita in acciaio spazzolato con rivetti e una luce blu ghiaccio sul bordo quando tiri."),
        "ja": ("リベットスチール", "リベット留めした尖ったヘアライン鋼のプレート。引くと縁がアイスブルーに光ります。"),
        "ko": ("리벳 스틸", "리벳을 박은 뾰족한 브러시드 스틸 판으로, 당기면 가장자리가 얼음빛 파랑으로 빛납니다."),
        "pl": ("Nitowana stal", "Spiczasta płyta ze szczotkowanej stali z nitami i lodowato niebieskim światłem krawędzi po pociągnięciu."),
        "pt": ("Aço rebitado", "Uma placa pontiaguda de aço escovado com rebites e uma luz azul-gelo na borda ao puxar."),
        "ru": ("Клёпаная сталь", "Заострённая пластина из шлифованной стали с заклёпками; при натяжении кромка светится ледяным синим."),
        "tr": ("Perçinli Çelik", "Perçinli, sivri uçlu fırçalanmış çelik plaka; çektiğinizde kenarı buz mavisi parlar."),
        "uk": ("Клепана сталь", "Загострена пластина зі шліфованої сталі із заклепками; коли тягнеш, край світиться крижаним синім."),
        "zh": ("铆钉钢板", "带铆钉的尖头拉丝钢板，拉动时边缘亮起冰蓝光。"),
    },
    "handle-carbon-fin": {
        "en": ("Carbon Fin", "An aero fin of woven carbon with red stitching and a red light strip that switches on."),
        "ar": ("زعنفة كربون", "زعنفة انسيابية من الكربون المنسوج بخياطة حمراء وشريط ضوئي أحمر يعمل عند السحب."),
        "cs": ("Karbonová ploutev", "Aerodynamická ploutev z tkaného karbonu s červeným prošitím a červeným světelným pruhem."),
        "de": ("Carbon-Finne", "Eine Aero-Finne aus gewebtem Carbon mit roter Naht und einem roten Leuchtstreifen, der angeht."),
        "es": ("Aleta de carbono", "Una aleta aerodinámica de carbono tejido con costuras rojas y una franja de luz roja que se enciende."),
        "fa": ("باله کربنی", "باله‌ای آیرودینامیک از کربن بافته با دوخت قرمز و نوار نوری قرمزی که روشن می‌شود."),
        "fr": ("Aileron carbone", "Un aileron en carbone tissé à surpiqûres rouges, avec une bande lumineuse rouge qui s'allume."),
        "hi": ("कार्बन फ़िन", "लाल सिलाई वाला बुने कार्बन का एयरो फ़िन, जिसकी लाल लाइट पट्टी खींचते ही जलती है।"),
        "id": ("Sirip Karbon", "Sirip aero dari karbon anyam berjahitan merah dengan strip lampu merah yang menyala."),
        "it": ("Pinna in carbonio", "Una pinna aerodinamica in carbonio intrecciato con cuciture rosse e una striscia luminosa rossa."),
        "ja": ("カーボンフィン", "赤いステッチの織りカーボン製エアロフィン。引くと赤いライトが点灯します。"),
        "ko": ("카본 핀", "빨간 스티치의 직조 카본 에어로 핀으로, 당기면 빨간 라이트가 켜집니다."),
        "pl": ("Karbonowa płetwa", "Aerodynamiczna płetwa z tkanego karbonu z czerwonym przeszyciem i czerwonym paskiem światła."),
        "pt": ("Aleta de carbono", "Uma aleta aerodinâmica de carbono trançado com costura vermelha e uma faixa de luz vermelha."),
        "ru": ("Карбоновый плавник", "Аэродинамический плавник из плетёного карбона с красной строчкой и красной световой полосой."),
        "tr": ("Karbon Kanatçık", "Kırmızı dikişli örgü karbondan, çektiğinizde kırmızı ışık şeridi yanan aerodinamik kanatçık."),
        "uk": ("Карбоновий плавник", "Аеродинамічний плавник із плетеного карбону з червоною строчкою та червоною світловою смугою."),
        "zh": ("碳纤维尾翼", "红色缝线的编织碳纤维导流翼，拉动时红色灯条亮起。"),
    },
    "handle-royal-scepter": {
        "en": ("Royal Scepter", "A gold rod with orb finials and a set diamond that blazes and sparkles when pulled."),
        "ar": ("صولجان ملكي", "قضيب ذهبي بأطراف كروية وماسة مرصّعة تتوهج وتتلألأ عند السحب."),
        "cs": ("Královské žezlo", "Zlatá tyč s kulovými koncovkami a zasazeným diamantem, který při tažení zazáří a zajiskří."),
        "de": ("Königszepter", "Ein goldener Stab mit Kugelenden und einem gefassten Diamanten, der beim Ziehen aufstrahlt und funkelt."),
        "es": ("Cetro real", "Una vara de oro con remates esféricos y un diamante engastado que resplandece y destella al tirar."),
        "fa": ("عصای سلطنتی", "میله‌ای طلایی با سرهای گوی‌شکل و الماسی نشانده که هنگام کشیدن می‌درخشد و برق می‌زند."),
        "fr": ("Sceptre royal", "Une tige dorée aux pommeaux ronds et un diamant serti qui flamboie et scintille quand on tire."),
        "hi": ("शाही राजदंड", "गोल सिरों वाली सुनहरी छड़ और जड़ा हुआ हीरा, जो खींचने पर दमकता और झिलमिलाता है।"),
        "id": ("Tongkat Kerajaan", "Batang emas berujung bola dengan berlian bertatah yang berkilau dan berkelip saat ditarik."),
        "it": ("Scettro reale", "Un'asta d'oro con pomoli sferici e un diamante incastonato che risplende e scintilla quando tiri."),
        "ja": ("ロイヤルセプター", "球形の飾りが付いた金の杖に、ダイヤをセット。引くと輝ききらめきます。"),
        "ko": ("로열 셉터", "구슬 장식이 달린 금 지팡이에 다이아몬드가 박혀 있어, 당기면 반짝이며 빛납니다."),
        "pl": ("Królewskie berło", "Złoty pręt z kulistymi zakończeniami i oprawionym diamentem, który rozbłyska i skrzy się po pociągnięciu."),
        "pt": ("Cetro real", "Uma haste de ouro com remates esféricos e um diamante cravejado que resplandece e cintila ao puxar."),
        "ru": ("Королевский скипетр", "Золотой жезл с шарами на концах и вставленным бриллиантом, который вспыхивает и искрится, когда тянешь."),
        "tr": ("Kraliyet Asası", "Uçları küre süslemeli, ortasında çektiğinizde parlayıp ışıldayan bir elmas bulunan altın asa."),
        "uk": ("Королівський скіпетр", "Золотий жезл із кулями на кінцях і вставленим діамантом, що спалахує та іскриться, коли тягнеш."),
        "zh": ("皇家权杖", "两端饰有金球的金色权杖，镶嵌的钻石在拉动时闪耀生辉。"),
    },
    "handle-crystal-shard": {
        "en": ("Crystal Shard", "A faceted ice crystal that lights up from within when you pull it."),
        "ar": ("شظية كريستال", "بلورة جليدية متعددة الأوجه تضيء من الداخل عند السحب."),
        "cs": ("Krystalový střep", "Fasetovaný ledový krystal, který se při tažení rozzáří zevnitř."),
        "de": ("Kristallsplitter", "Ein facettierter Eiskristall, der beim Ziehen von innen heraus leuchtet."),
        "es": ("Fragmento de cristal", "Un cristal de hielo facetado que se ilumina desde dentro al tirar."),
        "fa": ("تکه کریستال", "کریستال یخی چندوجهی که هنگام کشیدن از درون روشن می‌شود."),
        "fr": ("Éclat de cristal", "Un cristal de glace à facettes qui s'illumine de l'intérieur quand vous le tirez."),
        "hi": ("क्रिस्टल टुकड़ा", "कटावदार बर्फ़ीला क्रिस्टल, जो खींचने पर भीतर से जगमगा उठता है।"),
        "id": ("Serpihan Kristal", "Kristal es berfaset yang menyala dari dalam saat ditarik."),
        "it": ("Scheggia di cristallo", "Un cristallo di ghiaccio sfaccettato che si illumina dall'interno quando lo tiri."),
        "ja": ("クリスタルシャード", "カットされた氷の結晶。引くと内側から光ります。"),
        "ko": ("크리스털 조각", "깎아 낸 얼음 결정으로, 당기면 안쪽에서부터 빛납니다."),
        "pl": ("Odłamek kryształu", "Fasetowany lodowy kryształ, który po pociągnięciu rozświetla się od środka."),
        "pt": ("Fragmento de cristal", "Um cristal de gelo lapidado que se ilumina por dentro ao puxar."),
        "ru": ("Осколок кристалла", "Гранёный ледяной кристалл, который загорается изнутри, когда тянешь."),
        "tr": ("Kristal Parçası", "Çektiğinizde içten ışıldayan, kesme yüzeyli bir buz kristali."),
        "uk": ("Уламок кристала", "Гранований крижаний кристал, що засвічується зсередини, коли тягнеш."),
        "zh": ("水晶碎片", "多切面冰晶，拉动时由内而外亮起。"),
    },
    "handle-holo-ticket": {
        "en": ("Holo Ticket", "An iridescent holographic ticket stub that shifts colour and sparkles when pulled."),
        "ar": ("تذكرة هولوغرافية", "كعب تذكرة هولوغرافية قزحية تتبدل ألوانها وتتلألأ عند السحب."),
        "cs": ("Holografická vstupenka", "Duhově měňavý útržek holografické vstupenky, který při tažení mění barvy a třpytí se."),
        "de": ("Holo-Ticket", "Ein schillernder holografischer Ticketabschnitt, der beim Ziehen die Farbe wechselt und funkelt."),
        "es": ("Entrada holográfica", "Un resguardo de entrada holográfico e iridiscente que cambia de color y destella al tirar."),
        "fa": ("بلیت هولوگرافیک", "ته‌بلیت هولوگرافیک و رنگین‌کمانی که هنگام کشیدن رنگ عوض می‌کند و برق می‌زند."),
        "fr": ("Ticket holo", "Un talon de ticket holographique irisé qui change de couleur et scintille quand on tire."),
        "hi": ("होलो टिकट", "इंद्रधनुषी होलोग्राफ़िक टिकट का टुकड़ा, जो खींचने पर रंग बदलता और झिलमिलाता है।"),
        "id": ("Tiket Holo", "Sobekan tiket holografik berkilau pelangi yang berganti warna dan berkelip saat ditarik."),
        "it": ("Biglietto olografico", "Un tagliando olografico iridescente che cambia colore e scintilla quando tiri."),
        "ja": ("ホロチケット", "虹色に輝くホログラムのチケット半券。引くと色が移ろいきらめきます。"),
        "ko": ("홀로 티켓", "무지갯빛 홀로그램 티켓 조각으로, 당기면 색이 바뀌며 반짝입니다."),
        "pl": ("Holobilet", "Opalizujący holograficzny odcinek biletu, który po pociągnięciu zmienia barwy i skrzy się."),
        "pt": ("Ingresso holográfico", "Um canhoto de ingresso holográfico e iridescente que muda de cor e cintila ao puxar."),
        "ru": ("Голобилет", "Переливчатый голографический корешок билета, который меняет цвет и искрится, когда тянешь."),
        "tr": ("Holo Bilet", "Çektiğinizde renk değiştirip ışıldayan yanardöner holografik bilet koçanı."),
        "uk": ("Голоквиток", "Переливчастий голографічний корінець квитка, що змінює колір та іскриться, коли тягнеш."),
        "zh": ("全息票根", "彩虹般的全息票根，拉动时变幻色彩、闪闪发光。"),
    },
    "handle-cyber-blade": {
        "en": ("Cyber Blade", "An angular notched blade with magenta edges and circuit traces that extends and lights up cyan."),
        "ar": ("نصل سايبر", "نصل حاد الزوايا بحواف بلون الماجنتا ومسارات دوائر يمتد ويضيء بالأزرق السماوي."),
        "cs": ("Kyber čepel", "Hranatá zubatá čepel s purpurovými hranami a obvodovými spoji, která se vysune a rozsvítí azurově."),
        "de": ("Cyber-Klinge", "Eine kantige, gekerbte Klinge mit Magenta-Kanten und Leiterbahnen, die ausfährt und cyan aufleuchtet."),
        "es": ("Hoja cíber", "Una hoja angulosa y dentada con bordes magenta y pistas de circuito que se alarga y se ilumina en cian."),
        "fa": ("تیغه سایبری", "تیغه‌ای زاویه‌دار و دندانه‌دار با لبه‌های سرخابی و مسیرهای مدار که بیرون می‌آید و فیروزه‌ای روشن می‌شود."),
        "fr": ("Lame cyber", "Une lame anguleuse et crantée aux arêtes magenta, dont les pistes de circuit s'allongent et s'allument en cyan."),
        "hi": ("साइबर ब्लेड", "मैजेंटा किनारों और सर्किट पथों वाला कोणीय खाँचेदार ब्लेड, जो बाहर निकलकर सियान रंग में जलता है।"),
        "id": ("Bilah Siber", "Bilah bersudut dan bertakik bertepi magenta dengan jalur sirkuit yang memanjang dan menyala sian."),
        "it": ("Lama cyber", "Una lama spigolosa e dentellata con bordi magenta e piste di circuito che si allunga e si accende di ciano."),
        "ja": ("サイバーブレード", "マゼンタの縁と回路パターンを持つ切り欠き付きの角ばったブレード。伸びてシアンに光ります。"),
        "ko": ("사이버 블레이드", "마젠타 테두리와 회로 패턴이 있는 각진 홈 블레이드로, 늘어나며 청록색으로 빛납니다."),
        "pl": ("Cyberostrze", "Kanciaste, nacinane ostrze z magentowymi krawędziami i ścieżkami obwodów, które wysuwa się i świeci cyjanem."),
        "pt": ("Lâmina cyber", "Uma lâmina angulosa e entalhada com bordas magenta e trilhas de circuito que se estende e acende em ciano."),
        "ru": ("Кибер-клинок", "Угловатый клинок с вырезами, пурпурными гранями и дорожками схем; выдвигается и загорается бирюзовым."),
        "tr": ("Siber Bıçak", "Macenta kenarlı, devre yollu, çentikli köşeli bir bıçak; uzar ve camgöbeği renginde yanar."),
        "uk": ("Кібер-клинок", "Кутастий клинок із вирізами, пурпуровими гранями та доріжками схем; висувається й спалахує бірюзовим."),
        "zh": ("赛博刃", "洋红描边、带电路纹路的棱角缺口刃，拉动时伸出并亮起青色光。"),
    },
    "handle-neon-bracket": {
        "en": ("Neon Bracket", "A bent pink neon tube on a dark mount that blazes to full glow when pulled."),
        "ar": ("قوس نيون", "أنبوب نيون وردي منحنٍ على قاعدة داكنة يتوهج بكامل سطوعه عند السحب."),
        "cs": ("Neonová závorka", "Ohnutá růžová neonová trubice na tmavém držáku, která se při tažení naplno rozzáří."),
        "de": ("Neon-Klammer", "Eine gebogene pinke Neonröhre auf dunkler Halterung, die beim Ziehen voll aufglüht."),
        "es": ("Corchete de neón", "Un tubo de neón rosa curvado sobre un soporte oscuro que brilla al máximo al tirar."),
        "fa": ("براکت نئون", "لوله نئون صورتی خمیده روی پایه‌ای تیره که هنگام کشیدن با تمام قوا می‌درخشد."),
        "fr": ("Chevron néon", "Un tube néon rose courbé sur un support sombre, qui s'embrase pleinement quand on tire."),
        "hi": ("नियॉन ब्रैकेट", "गहरे आधार पर मुड़ी गुलाबी नियॉन ट्यूब, जो खींचने पर पूरी चमक से जल उठती है।"),
        "id": ("Kurung Neon", "Tabung neon merah muda yang tertekuk di dudukan gelap dan menyala penuh saat ditarik."),
        "it": ("Parentesi al neon", "Un tubo al neon rosa piegato su un supporto scuro che si accende al massimo quando tiri."),
        "ja": ("ネオンブラケット", "暗いマウントに付いた曲がったピンクのネオン管。引くと全開で輝きます。"),
        "ko": ("네온 브래킷", "어두운 받침 위의 휘어진 분홍 네온관으로, 당기면 최대 밝기로 빛납니다."),
        "pl": ("Neonowy nawias", "Wygięta różowa rurka neonowa na ciemnym uchwycie, która po pociągnięciu rozbłyska pełnym blaskiem."),
        "pt": ("Colchete neon", "Um tubo de neon rosa curvado sobre um suporte escuro que brilha ao máximo ao puxar."),
        "ru": ("Неоновая скобка", "Изогнутая розовая неоновая трубка на тёмном креплении, вспыхивающая в полную силу, когда тянешь."),
        "tr": ("Neon Ayraç", "Koyu bir taban üzerinde, çektiğinizde tam parlaklıkla yanan bükülmüş pembe neon tüp."),
        "uk": ("Неонова дужка", "Вигнута рожева неонова трубка на темному кріпленні, що спалахує на повну, коли тягнеш."),
        "zh": ("霓虹括号", "深色底座上的弯曲粉色霓虹灯管，拉动时全力亮起。"),
    },
    "handle-plasma-orb": {
        "en": ("Plasma Orb", "A glass orb on a slim rail, filled with swirling plasma that flares and arcs when pulled."),
        "ar": ("كرة البلازما", "كرة زجاجية على سكة نحيفة مملوءة ببلازما دوّارة تتوهج وتطلق شرارات عند السحب."),
        "cs": ("Plazmová koule", "Skleněná koule na tenké liště plná vířící plazmy, která při tažení vzplane výboji."),
        "de": ("Plasmakugel", "Eine Glaskugel an einer schmalen Schiene voller wirbelndem Plasma, das beim Ziehen auflodert und Blitze schlägt."),
        "es": ("Orbe de plasma", "Un orbe de cristal sobre un riel fino, lleno de plasma arremolinado que se aviva y lanza arcos al tirar."),
        "fa": ("گوی پلاسما", "گوی شیشه‌ای روی ریلی باریک، پر از پلاسمای چرخان که هنگام کشیدن شعله‌ور می‌شود و جرقه می‌زند."),
        "fr": ("Orbe de plasma", "Un orbe de verre sur un rail fin, rempli de plasma tourbillonnant qui s'embrase et crépite quand on tire."),
        "hi": ("प्लाज़्मा गोला", "पतली रेल पर काँच का गोला, घूमते प्लाज़्मा से भरा, जो खींचने पर भड़ककर चिंगारियाँ छोड़ता है।"),
        "id": ("Bola Plasma", "Bola kaca di rel ramping berisi plasma berpusar yang berkobar dan memercikkan busur listrik saat ditarik."),
        "it": ("Sfera al plasma", "Una sfera di vetro su una guida sottile, piena di plasma vorticoso che divampa e crepita quando tiri."),
        "ja": ("プラズマオーブ", "細いレールに付いたガラス球。中で渦巻くプラズマが、引くと燃え上がり放電します。"),
        "ko": ("플라스마 오브", "가는 레일에 달린 유리 구슬 속 소용돌이 플라스마가 당기면 타오르며 방전합니다."),
        "pl": ("Kula plazmowa", "Szklana kula na smukłej szynie, pełna wirującej plazmy, która po pociągnięciu rozbłyska wyładowaniami."),
        "pt": ("Orbe de plasma", "Um orbe de vidro sobre um trilho fino, cheio de plasma em espiral que se inflama e solta faíscas ao puxar."),
        "ru": ("Плазменный шар", "Стеклянный шар на тонкой направляющей с бурлящей плазмой, которая вспыхивает разрядами, когда тянешь."),
        "tr": ("Plazma Küresi", "İnce bir ray üzerinde, çektiğinizde alevlenip kıvılcım saçan girdaplı plazmayla dolu cam küre."),
        "uk": ("Плазмова куля", "Скляна куля на тонкій напрямній із вируючою плазмою, що спалахує розрядами, коли тягнеш."),
        "zh": ("等离子球", "细轨上的玻璃球内旋动着等离子体，拉动时骤然闪耀、放出电弧。"),
    },
    "handle-arcade-buttons": {
        "en": ("Arcade Buttons", "Three chrome-ringed arcade buttons on a slim black spine that light up when pulled."),
        "ar": ("أزرار الأركيد", "ثلاثة أزرار أركيد بحلقات كرومية على عمود أسود نحيف تضيء عند السحب."),
        "cs": ("Automatová tlačítka", "Tři tlačítka herního automatu s chromovanými kroužky na úzké černé liště, která se při tažení rozsvítí."),
        "de": ("Arcade-Tasten", "Drei Arcade-Tasten mit Chromringen auf einem schmalen schwarzen Steg, die beim Ziehen aufleuchten."),
        "es": ("Botones arcade", "Tres botones arcade con aro cromado sobre una fina columna negra que se iluminan al tirar."),
        "fa": ("دکمه‌های آرکید", "سه دکمه آرکید با حلقه کرومی روی ستونی باریک و مشکی که هنگام کشیدن روشن می‌شوند."),
        "fr": ("Boutons d'arcade", "Trois boutons d'arcade cerclés de chrome sur une fine colonne noire, qui s'allument quand on tire."),
        "hi": ("आर्केड बटन", "पतली काली पट्टी पर क्रोम छल्लों वाले तीन आर्केड बटन, जो खींचने पर जल उठते हैं।"),
        "id": ("Tombol Arkade", "Tiga tombol arkade bercincin krom pada batang hitam ramping yang menyala saat ditarik."),
        "it": ("Pulsanti arcade", "Tre pulsanti arcade con anello cromato su una sottile colonna nera, che si accendono quando tiri."),
        "ja": ("アーケードボタン", "細い黒の支柱に並ぶクロームリング付きの3つのボタン。引くと光ります。"),
        "ko": ("아케이드 버튼", "가는 검은 기둥에 크롬 링을 두른 아케이드 버튼 세 개가 있어 당기면 켜집니다."),
        "pl": ("Przyciski automatu", "Trzy przyciski automatu z chromowanymi pierścieniami na smukłej czarnej listwie, zapalające się po pociągnięciu."),
        "pt": ("Botões arcade", "Três botões de fliperama com aro cromado numa haste preta fina que acendem ao puxar."),
        "ru": ("Аркадные кнопки", "Три кнопки игрового автомата в хромированных ободках на тонкой чёрной планке; загораются, когда тянешь."),
        "tr": ("Atari Düğmeleri", "İnce siyah bir gövde üzerinde, çektiğinizde yanan krom halkalı üç atari düğmesi."),
        "uk": ("Аркадні кнопки", "Три кнопки ігрового автомата в хромованих обідках на тонкій чорній планці; спалахують, коли тягнеш."),
        "zh": ("街机按键", "细长黑色底座上三颗镀铬圈街机按键，拉动时亮起。"),
    },
}


# ----------------------------------------------------------------------------- rendering of the package images
def render(painter, active, res=1.0, ss=4):
    cv = Cv(res, ss)
    painter(cv, 1 if active else 0)
    return cv.image()


def tinted(im, accent):
    """What the app draws for a tint skin: the accent colour through the image alpha (SrcIn)."""
    out = Image.new("RGBA", im.size, accent)
    out.putalpha(im.getchannel("A"))
    return out


# ----------------------------------------------------------------------------- preview art
# Mock game screens: one construction per scene kind (landscape, 8-bit platformer, race track, synthwave grid,
# deep space, night city), each with a few palettes. All procedural, darkened so the foreground reads.
_scenes = {}


class _BlendDraw:
    """ImageDraw on an RGBA image replaces pixels; this blends each shape over the image instead."""

    def __init__(self, img):
        self.img = img

    def __getattr__(self, name):
        def call(*a, **k):
            ov = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
            getattr(ImageDraw.Draw(ov), name)(*a, **k)
            self.img.alpha_composite(ov)
        return call


def bdraw(img):
    return ImageDraw.Draw(img, "RGBA") if img.mode == "RGB" else _BlendDraw(img)


def _mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def _vgrad(w, h, stops):
    t = np.linspace(0, 1, h, dtype=F32)
    cols = np.stack([np.interp(t, [s for s, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1)
    return Image.fromarray(np.repeat(cols[:, None, :], w, 1).astype(np.uint8), "RGB")


def _scene_dusk(v, rnd):
    top, mid, sun = [((22, 18, 60), (255, 120, 90), (255, 220, 150)), ((14, 30, 40), (60, 150, 130), (230, 240, 190)),
                     ((16, 30, 62), (60, 160, 210), (250, 245, 220))][v % 3]
    Wd, Hd = 1280, 720
    im = _vgrad(Wd, Hd, [(0, top), (0.62, mid), (1, _mix(mid, (0, 0, 0), 0.5))])
    d = bdraw(im)
    sx, sy = int(Wd * (0.25 + 0.3 * rnd.random())), int(Hd * 0.42)
    for r, a in ((190, 30), (120, 55), (70, 255)):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=sun + (a,))
    for layer in range(3):
        base = Hd * (0.52 + 0.1 * layer)
        pts, y = [(0, Hd)], base
        for x in range(0, Wd + 41, 40):
            y = min(base + 40, max(base - 90, y + rnd.uniform(-34, 34)))
            pts.append((x, y))
        pts.append((Wd, Hd))
        d.polygon(pts, fill=_mix(top, (0, 0, 0), 0.25 + layer * 0.22) + (255,))
    return im.filter(ImageFilter.GaussianBlur(7))


def _scene_pixel(v, rnd):
    sky, hill, ground, brick = [((92, 148, 252), (60, 160, 90), (200, 120, 60), (150, 80, 40)),
                                ((40, 36, 90), (70, 60, 140), (90, 90, 110), (60, 60, 80)),
                                ((250, 170, 110), (180, 110, 70), (120, 160, 70), (90, 60, 40))][v % 3]
    lw, lh = 320, 180
    im = Image.new("RGB", (lw, lh), sky)
    d = ImageDraw.Draw(im)
    for i, k in enumerate((0.0, 0.12, 0.24)):
        d.rectangle([0, i * 22, lw, i * 22 + 21], fill=_mix(sky, (255, 255, 255), k))
    for cx in (40, 150, 250):
        cy = rnd.randrange(18, 50)
        for dx, dy, w in ((0, 4, 24), (6, 0, 12), (14, 2, 10)):
            d.rectangle([cx + dx, cy + dy, cx + dx + w, cy + dy + 6], fill=(255, 255, 255))
    x = 0
    while x < lw:
        w, h = rnd.choice([24, 32, 40]), rnd.choice([28, 36, 48, 56])
        for step in range(0, w // 2, 4):
            d.rectangle([x + step, 140 - h + step, x + w - step, 140], fill=_mix(hill, (0, 0, 0), 0.15 * (step % 8 == 0)))
        x += w - 4
    d.rectangle([0, 140, lw, lh], fill=ground)
    d.rectangle([0, 140, lw, 143], fill=_mix(hill, (255, 255, 255), 0.2))
    for y in range(148, lh, 8):
        off = 0 if (y // 8) % 2 else 8
        for bx in range(-off, lw, 16):
            d.rectangle([bx, y, bx + 14, y + 6], fill=brick)
    for px, py, n in ((70, 96, 5), (180, 80, 4), (250, 104, 3)):
        for k in range(n):
            d.rectangle([px + k * 8, py, px + k * 8 + 7, py + 7], fill=brick)
            d.rectangle([px + k * 8, py, px + k * 8 + 7, py + 1], fill=_mix(brick, (255, 255, 255), 0.3))
        for k in range(n - 1):
            d.rectangle([px + 3 + k * 8, py - 12, px + 6 + k * 8, py - 6], fill=(255, 215, 0))
    return im.resize((1280, 720), Image.NEAREST)


def _scene_road(v, rnd):
    sky, hills, grass, sun = [((20, 30, 70), (40, 50, 90), (20, 60, 40), (255, 190, 120)),
                              ((60, 20, 30), (80, 40, 50), (40, 50, 30), (255, 140, 90)),
                              ((10, 40, 60), (30, 70, 90), (30, 80, 60), (230, 240, 255))][v % 3]
    Wd, Hd, hz = 1280, 720, 330
    im = _vgrad(Wd, Hd, [(0, sky), (hz / Hd, _mix(sky, sun, 0.45)), (hz / Hd + 0.001, grass), (1, _mix(grass, (0, 0, 0), 0.4))])
    d = bdraw(im)
    d.ellipse([820, hz - 120, 980, hz + 40], fill=sun + (200,))
    pts, y = [(0, hz)], hz - 40
    for x in range(0, Wd + 41, 40):
        y = min(hz - 10, max(hz - 90, y + rnd.uniform(-20, 20)))
        pts.append((x, y))
    d.polygon(pts + [(Wd, hz)], fill=hills + (255,))
    vx = Wd * 0.5
    d.polygon([(vx - 14, hz), (vx + 14, hz), (Wd + 380, Hd), (-380, Hd)], fill=(34, 36, 42, 255))
    for k in range(14):
        t0, t1 = (k / 14) ** 2, ((k + 0.5) / 14) ** 2
        y0, y1 = hz + (Hd - hz) * t0, hz + (Hd - hz) * t1
        w0, w1 = 2 + 10 * t0, 2 + 10 * t1
        d.polygon([(vx - w0, y0), (vx + w0, y0), (vx + w1, y1), (vx - w1, y1)], fill=(235, 235, 220, 230))
        for side in (-1, 1):
            e0, e1 = vx + side * (14 + (Wd * 0.5 + 380 - 14) * t0), vx + side * (14 + (Wd * 0.5 + 380 - 14) * t1)
            col = (220, 40, 40, 255) if k % 2 else (240, 240, 240, 255)
            d.polygon([(e0, y0), (e0 + side * (3 + 40 * t0), y0), (e1 + side * (3 + 40 * t1), y1), (e1, y1)], fill=col)
    for k in range(1, 7):
        t = (k / 7) ** 2
        for side in (-1, 1):
            x = vx + side * (40 + (Wd * 0.75) * t)
            y = hz + (Hd - hz) * t
            hgt = 20 + 260 * t
            d.line([(x, y), (x, y - hgt)], fill=(60, 62, 70, 255), width=max(1, int(2 + 6 * t)))
            d.ellipse([x - 4 - 10 * t, y - hgt - 3 - 6 * t, x + 4 + 10 * t, y - hgt + 3 + 6 * t], fill=(255, 230, 160, 230))
    return im.filter(ImageFilter.GaussianBlur(2))


def _scene_synth(v, rnd):
    top, horizon, grid = [((10, 8, 40), (255, 80, 140), (60, 230, 255)), ((6, 14, 40), (255, 140, 60), (255, 70, 200)),
                          ((4, 20, 30), (60, 220, 200), (255, 220, 80))][v % 3]
    Wd, Hd, hz = 1280, 720, 400
    im = _vgrad(Wd, Hd, [(0, top), (hz / Hd, horizon), (hz / Hd + 0.001, (8, 6, 20)), (1, (14, 8, 30))])
    d = bdraw(im)
    cx, cy, r = 640, hz - 40, 170
    sun = Image.new("L", (Wd, Hd), 0)
    ImageDraw.Draw(sun).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    sd = ImageDraw.Draw(sun)
    for k in range(7):
        y = cy - 70 + k * 18
        sd.rectangle([0, y, Wd, y + 2 + k * 1.6], fill=0)
    sun_col = _vgrad(Wd, Hd, [(0, (255, 240, 140)), ((cy + r) / Hd, horizon), (1, horizon)])
    sd.rectangle([0, hz, Wd, Hd], fill=0)
    im.paste(sun_col, (0, 0), sun)
    pts, y = [(0, hz)], hz - 30
    for x in range(0, Wd + 41, 32):
        y = min(hz - 4, max(hz - 120, y + rnd.uniform(-30, 30)))
        pts.append((x, y))
    d.polygon(pts + [(Wd, hz)], fill=(12, 8, 30, 255))
    lines = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lines)
    for k in range(1, 16):
        y = hz + (Hd - hz) * (k / 15) ** 2
        ld.line([(0, y), (Wd, y)], fill=grid + (220,), width=2)
    for k in range(-14, 15):
        ld.line([(cx + k * 12, hz), (cx + k * 150, Hd)], fill=grid + (200,), width=2)
    glow = lines.filter(ImageFilter.GaussianBlur(6))
    im = im.convert("RGBA")
    im.alpha_composite(glow)
    im.alpha_composite(lines)
    return im.convert("RGB").filter(ImageFilter.GaussianBlur(1.2))


def _scene_space(v, rnd):
    top, neb, planet = [((6, 8, 24), (60, 120, 255), (230, 140, 90)), ((10, 6, 18), (255, 90, 140), (120, 200, 255)),
                        ((4, 14, 18), (40, 210, 170), (240, 210, 120))][v % 3]
    Wd, Hd = 1280, 720
    im = _vgrad(Wd, Hd, [(0, top), (1, (0, 0, 0))]).convert("RGBA")
    cloud = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cloud)
    for _ in range(7):
        x, y, rw, rh = rnd.randrange(0, Wd), rnd.randrange(0, Hd), rnd.randrange(160, 380), rnd.randrange(90, 220)
        c = _mix(neb, (255, 255, 255), rnd.random() * 0.3)
        cd.ellipse([x - rw, y - rh, x + rw, y + rh], fill=c + (70,))
    im.alpha_composite(cloud.filter(ImageFilter.GaussianBlur(70)))
    im = im.convert("RGB")
    d = bdraw(im)
    for _ in range(650):
        x, y = rnd.randrange(Wd), rnd.randrange(Hd)
        a = rnd.randrange(80, 255)
        s = 1 if rnd.random() < 0.9 else 2
        d.rectangle([x, y, x + s - 1, y + s - 1], fill=(255, 255, 255, a))
    pcx, pcy, R = 1000, 610, 230
    ys, xs = np.mgrid[0:Hd, 0:Wd].astype(F32)
    nx, ny = (xs - pcx) / R, (ys - pcy) / R
    rr = nx * nx + ny * ny
    inside = rr < 1
    nz = np.sqrt(np.clip(1 - rr, 0, 1))
    lit = np.clip(nx * 0.55 - ny * 0.6 + nz * 0.58, 0, 1)
    band = 0.85 + 0.15 * np.sin(ny * 18 + np.sin(nx * 5))
    pc = np.array(planet, F32)[None, None, :] * (0.15 + 0.85 * lit)[..., None] * band[..., None]
    rim = np.clip(1 - np.abs(np.sqrt(rr) - 1) * 40, 0, 1) * np.clip(nx * 0.7 - ny * 0.7, 0, 1)
    alpha = np.clip((1 - np.sqrt(rr)) * R, 0, 1)
    layer = np.dstack([np.clip(pc + 255 * rim[..., None] * 0.6, 0, 255), alpha[..., None] * 255]).astype(np.uint8)
    im = im.convert("RGBA")
    im.alpha_composite(Image.fromarray(layer, "RGBA"))
    d = bdraw(im)
    d.ellipse([pcx - 430, pcy - 70, pcx + 430, pcy + 70], outline=_mix(planet, (255, 255, 255), 0.4) + (150,), width=5)
    return im.convert("RGB").filter(ImageFilter.GaussianBlur(1.0))


def _scene_city(v, rnd):
    top, mid, win = [((8, 10, 30), (40, 50, 100), (255, 210, 120)), ((20, 8, 20), (90, 40, 70), (255, 170, 90)),
                     ((4, 18, 24), (30, 80, 90), (180, 240, 255))][v % 3]
    Wd, Hd = 1280, 720
    im = _vgrad(Wd, Hd, [(0, top), (0.75, mid), (1, _mix(mid, (0, 0, 0), 0.4))])
    d = bdraw(im)
    mx = rnd.randrange(800, 1100)
    for r, a in ((110, 25), (70, 45), (44, 255)):
        d.ellipse([mx - r, 140 - r, mx + r, 140 + r], fill=(235, 235, 220, a))
    for layer, (dark, hmin, hmax, wmin, wmax) in enumerate(((0.35, 200, 380, 50, 100), (0.62, 130, 320, 70, 150))):
        x = -20
        while x < Wd:
            w, h = rnd.randrange(wmin, wmax), rnd.randrange(hmin, hmax)
            col = _mix(top, (0, 0, 0), dark)
            d.rectangle([x, Hd - h - (60 if layer == 0 else 0), x + w, Hd], fill=col + (255,))
            if layer == 1:
                for wy in range(Hd - h + 14, Hd - 10, 22):
                    for wx in range(x + 8, x + w - 10, 16):
                        if rnd.random() < 0.38:
                            d.rectangle([wx, wy, wx + 7, wy + 10], fill=win + (210,))
            x += w + rnd.randrange(0, 12)
    return im.filter(ImageFilter.GaussianBlur(1.6))


SCENE_BUILDERS = {"dusk": _scene_dusk, "pixel": _scene_pixel, "road": _scene_road, "synth": _scene_synth,
                  "space": _scene_space, "city": _scene_city}


def game_scene(kind, variant):
    """A darkened mock game screen (1280 x 720), deterministic per kind and variant."""
    key = (kind, variant % 3)
    if key not in _scenes:
        im = SCENE_BUILDERS[kind](variant % 3, random.Random(sum(map(ord, kind)) * 31 + variant % 3))
        _scenes[key] = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, (0, 0, 0)), 0.3)
    return _scenes[key].copy()


def scene_crop(scene, w, h, side="right"):
    """The right (or left) part of a scene at the size of a w x h screen crop."""
    sc = game_scene(*scene)
    cw = int(round(720 * w / h))
    box = (1280 - cw, 0, 1280, 720) if side == "right" else (0, 0, cw, 720)
    return sc.crop(box).resize((w, h), Image.LANCZOS)


def backdrop(w, h, c0, c1):
    a = np.array([int(c0[i:i + 2], 16) for i in (1, 3, 5)], F32)
    b = np.array([int(c1[i:i + 2], 16) for i in (1, 3, 5)], F32)
    ys, xs = np.mgrid[0:h, 0:w].astype(F32)
    t = np.clip((xs / w) * 0.45 + (ys / h) * 0.55, 0, 1)[..., None]
    img = a + (b - a) * t
    g = np.exp(-(((xs - w * 0.5) / (w * 0.5)) ** 2 + ((ys - h * 0.45) / (h * 0.6)) ** 2))[..., None]
    img = img + 30 * g
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def rounded_mask(size, r):
    m = Image.new("L", (size[0] * 3, size[1] * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] * 3 - 1, size[1] * 3 - 1], r * 3, fill=255)
    return m.resize(size, Image.LANCZOS)


def drop_shadow(canvas, box, r, blur=14, alpha=150, dy=8):
    sh = Image.new("L", canvas.size, 0)
    x0, y0, x1, y1 = box
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + dy, x1, y1 + dy], r, fill=alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    black = Image.new("RGBA", canvas.size, (0, 0, 0, 255))
    black.putalpha(sh)
    canvas.alpha_composite(black)


def chevrons(img, x, cy, size, n=2, alpha=150, gap=None):
    d = bdraw(img)
    gap = gap or size * 0.9
    for i in range(n):
        cx = x - i * gap
        a = int(alpha * (1 - 0.4 * i))
        w = max(2, int(size * 0.22))
        d.line([(cx + size * 0.35, cy - size * 0.6), (cx - size * 0.35, cy), (cx + size * 0.35, cy + size * 0.6)], fill=(255, 255, 255, a), width=w, joint="curve")


def edge_crop(skin_img, scene, size, side="right", bezel=14, scale=1.0, hint=False):
    """A screen crop with the device edge (bezel) on one side and the handle hugging that edge."""
    w, h = size
    panel = Image.new("RGBA", size, (0, 0, 0, 255))
    sw = w - bezel
    scene = scene_crop(scene, sw, h, side).convert("RGBA")
    if side == "right":
        panel.paste(scene, (0, 0))
        bez_box = (sw, 0, w, h)
    else:
        panel.paste(scene, (bezel, 0))
        bez_box = (0, 0, bezel, h)
    d = bdraw(panel)
    d.rectangle(bez_box, fill=(8, 9, 12, 255))
    lx = sw if side == "right" else bezel - 1
    d.line([(lx, 0), (lx, h)], fill=(40, 44, 52, 255), width=1)
    hx = int(round(skin_img.width * scale))
    hy = int(round(skin_img.height * scale))
    him = skin_img.resize((hx, hy), Image.LANCZOS)
    if side == "right":
        pos = (sw - hx, (h - hy) // 2)
    else:
        pos = (bezel, (h - hy) // 2)
    panel.alpha_composite(him, pos)
    if hint:
        size_c = max(10, int(h * 0.05))
        if side == "right":
            chevrons(panel, pos[0] - size_c * 0.9, h // 2, size_c, alpha=170)
    return panel


def place_card(canvas, card, xy, r):
    x, y = xy
    drop_shadow(canvas, (x, y, x + card.width, y + card.height), r)
    m = rounded_mask(card.size, r)
    tile = card.copy()
    tile.putalpha(Image.fromarray(np.minimum(np.array(card.getchannel("A")), np.array(m))))
    canvas.alpha_composite(tile, (x, y))
    bdraw(canvas).rounded_rectangle([x, y, x + card.width - 1, y + card.height - 1], r, outline=(255, 255, 255, 26), width=1)


def make_cover(sk, idle2, act2):
    Wc, Hc = 640, 360
    bg = backdrop(Wc, Hc, sk["bg"][0], sk["bg"][1])
    pw, ph = 270, 300
    for i, (img, hint) in enumerate(((idle2, False), (act2, True))):
        card = edge_crop(img, sk["scene"], (pw, ph), "right", bezel=14, scale=0.42, hint=hint)
        place_card(bg, card, (36 + i * (pw + 28), 30), 20)
    return bg.convert("RGB")


def make_ingame(sk, idle1):
    Wd, Hd = 1280, 720
    bg = backdrop(Wd, Hd, sk["bg"][0], sk["bg"][1])
    dev = (24, 40, 1256, 680)
    drop_shadow(bg, dev, 56, blur=22, alpha=170, dy=12)
    d = bdraw(bg)
    d.rounded_rectangle(dev, 56, fill=(10, 11, 14, 255), outline=(52, 56, 64, 255), width=2)
    sx0, sy0, sx1, sy1 = 44, 58, 1236, 662
    sw, sh = sx1 - sx0, sy1 - sy0
    scene = game_scene(*sk["scene"]).resize((sw, sh), Image.LANCZOS)
    hud = bdraw(scene)
    hud.rounded_rectangle([36, 30, 276, 46], 8, fill=(0, 0, 0, 120))
    hud.rounded_rectangle([38, 32, 210, 44], 6, fill=(110, 220, 120, 230))
    hud.rounded_rectangle([36, 54, 196, 64], 5, fill=(0, 0, 0, 110))
    hud.rounded_rectangle([38, 56, 150, 62], 3, fill=(90, 170, 255, 230))
    hud.ellipse([sw - 132, 26, sw - 36, 122], fill=(0, 0, 0, 90), outline=(255, 255, 255, 70), width=2)
    hud.ellipse([sw - 88, 70, sw - 80, 78], fill=(255, 90, 90, 230))
    scene = scene.convert("RGBA")
    scale = 0.62
    him = idle1.resize((int(round(idle1.width * scale)), int(round(idle1.height * scale))), Image.LANCZOS)
    scene.alpha_composite(him, (sw - him.width, (sh - him.height) // 2))
    m = rounded_mask((sw, sh), 34)
    scene.putalpha(m)
    bg.alpha_composite(scene, (sx0, sy0))
    return bg.convert("RGB")


def make_closeup(sk, idle2, act2, mirror):
    Wd, Hd = 1280, 720
    bg = backdrop(Wd, Hd, sk["bg"][0], sk["bg"][1])
    cw, chh = 360, 600
    left_img = idle2.transpose(Image.FLIP_LEFT_RIGHT) if mirror else idle2
    crops = [edge_crop(idle2, sk["scene"], (cw, chh), "right", bezel=22, scale=0.9),
             edge_crop(act2, sk["scene"], (cw, chh), "right", bezel=22, scale=0.9, hint=True),
             edge_crop(left_img, sk["scene"], (cw, chh), "left", bezel=22, scale=0.9)]
    for i, c in enumerate(crops):
        place_card(bg, c, (50 + i * (cw + 50), 60), 28)
    return bg.convert("RGB")


# ----------------------------------------------------------------------------- packaging
def png_bytes(im):
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return b.getvalue()


def webp_bytes(im, q=86):
    b = io.BytesIO()
    im.save(b, "WEBP", quality=q, method=6)
    return b.getvalue()


def det_zip(files):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for name, data in files:
            zi = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zi.create_system = 3
            z.writestr(zi, data, compresslevel=9)
    return b.getvalue()


def ordered(mapping):
    return {loc: mapping[loc] for loc in LOCALES if loc in mapping}


def keep_locales(lst, path, retranslate):
    """Carry non-English name/description translations over from the existing listing.json."""
    if retranslate:
        return lst
    try:
        old = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return lst
    for key in ("name", "description"):
        for loc, txt in (old.get(key) or {}).items():
            if loc != "en" and loc in LOCALES and txt:
                lst[key][loc] = txt
    return lst


def keep_label_locales(cats, path, retranslate):
    """Carry non-English category labels over from the existing categories.json."""
    if retranslate:
        return cats
    try:
        old = {c["id"]: c.get("labels", {}) for c in json.loads(Path(path).read_text(encoding="utf-8"))}
    except (OSError, ValueError, KeyError, TypeError):
        return cats
    for c in cats:
        for loc, txt in old.get(c["id"], {}).items():
            if loc != "en" and loc in LOCALES and txt:
                c["labels"][loc] = txt
    return cats


def entries():
    out = []
    for sid, fn, pro, cat, tint, accent, bg, scene, swatch, feat in SKINS:
        out.append(dict(id=sid, fn=fn, pro=pro, cat=cat, tint=tint, accent=accent, bg=bg, scene=(SCENE_KIND[cat], scene), swatch=swatch, featured=feat))
    return out


def listing_of(sk):
    text = TEXT[sk["id"]]
    return {
        "version": PACKAGE_VERSION, "categories": [sk["cat"]], "tags": ["accent-color"] if sk["tint"] else [],
        "featured": sk["featured"], "publishedAt": PUBLISHED, "requiresPro": sk["pro"], "minAppVersionCode": 0,
        "swatch": sk["swatch"], "name": ordered({loc: text[loc][0] for loc in LOCALES}),
        "description": ordered({loc: text[loc][1] for loc in LOCALES}),
    }


def digest_of(listing_text):
    h = hashlib.sha256()
    h.update(b"listing.json\0" + listing_text.replace("\r\n", "\n").encode("utf-8") + b"\0")
    h.update(Path(__file__).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def build_one(sk, force, retranslate):
    sid = sk["id"]
    ldir, ddir = ROOT / "src" / sid, ROOT / "dist" / sid
    ldir.mkdir(parents=True, exist_ok=True)
    ddir.mkdir(parents=True, exist_ok=True)
    lst = keep_locales(listing_of(sk), ldir / "listing.json", retranslate)
    text = json.dumps(lst, indent=2, ensure_ascii=False) + "\n"
    lp = ldir / "listing.json"
    if not lp.is_file() or lp.read_bytes() != text.encode("utf-8"):
        lp.write_bytes(text.encode("utf-8"))
    sha = digest_of(text)
    bj = ddir / "build.json"
    outputs = ["item.ecxhandle", "cover.webp", "gallery-1.webp", "gallery-2.webp"]
    if not force and bj.is_file() and all((ddir / n).is_file() for n in outputs):
        try:
            if json.loads(bj.read_text())["sourceSha256"] == sha:
                return "skip", (ddir / "item.ecxhandle").stat().st_size
        except (ValueError, KeyError):
            pass
    idle1, act1 = render(sk["fn"], False), render(sk["fn"], True)
    for im in (idle1, act1):
        assert im.size == (W, H), im.size
    meta = {"formatVersion": 1, "id": sid, "version": PACKAGE_VERSION, "idle": "idle.png", "active": "active.png",
            "tint": sk["tint"], "mirror": True, "effect": EFFECTS[sid]}
    pkg = det_zip([("handle.json", (json.dumps(meta, indent=2) + "\n").encode("utf-8")),
                   ("idle.png", png_bytes(idle1)), ("active.png", png_bytes(act1))])
    if len(pkg) > MAX_PACKAGE:
        return "TOO-BIG", len(pkg)
    (ddir / "item.ecxhandle").write_bytes(pkg)
    idle2, act2 = render(sk["fn"], False, res=2, ss=3), render(sk["fn"], True, res=2, ss=3)
    if sk["tint"]:
        idle1, idle2, act2 = (tinted(im, sk["accent"]) for im in (idle1, idle2, act2))
    imgs = {"cover.webp": make_cover(sk, idle2, act2), "gallery-1.webp": make_ingame(sk, idle1),
            "gallery-2.webp": make_closeup(sk, idle2, act2, meta["mirror"])}
    for name, im in imgs.items():
        q = 86
        data = webp_bytes(im, q)
        while len(data) > 500_000 and q > 50:
            q -= 8
            data = webp_bytes(im, q)
        (ddir / name).write_bytes(data)
    bj.write_text(json.dumps({"sourceSha256": sha}, indent=2) + "\n", encoding="utf-8", newline="\n")
    return "built", len(pkg)


def contact_sheet(path, items, active=False):
    cols, cw, chh = 5, 320, 180
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * chh), (0, 0, 0))
    for i, sk in enumerate(items):
        im = Image.open(ROOT / "dist" / sk["id"] / "cover.webp").convert("RGB").resize((cw, chh), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 8 + 6 * len(sk["id"]), 15], fill=(0, 0, 0))
        d.text((4, 2), sk["id"] + (" PRO" if sk["pro"] else ""), fill=(255, 220, 60) if sk["pro"] else (140, 230, 160))
        sheet.paste(im, ((i % cols) * cw, (i // cols) * chh))
    sheet.save(path)


def check_data():
    ids = [s[0] for s in SKINS]
    assert len(set(ids)) == len(ids), "duplicate ids"
    for sid in ids:
        assert 3 <= len(sid) <= 48 and all(c.islower() or c.isdigit() or c == "-" for c in sid), sid
        assert set(TEXT[sid]) == set(LOCALES), (sid, set(LOCALES) ^ set(TEXT[sid]))
        for loc, (name, desc) in TEXT[sid].items():
            assert name.strip() and len(name) <= 40, (sid, loc, name)
            assert desc.strip() and len(desc) <= 160, (sid, loc, len(desc))
    for c in CATEGORIES:
        assert set(CAT_LABELS[c]) == set(LOCALES), c
        assert all(len(v) <= 32 for v in CAT_LABELS[c].values()), c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--sheet", default="")
    ap.add_argument("--retranslate", action="store_true")
    a = ap.parse_args()
    check_data()
    only = {x for x in a.only.split(",") if x}
    ROOT.mkdir(parents=True, exist_ok=True)
    cats = keep_label_locales([{"id": c, "labels": ordered(CAT_LABELS[c])} for c in CATEGORIES], ROOT / "categories.json", a.retranslate)
    (ROOT / "categories.json").write_text(json.dumps(cats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    pub = ROOT / "publish.json"
    if not pub.is_file():
        pub.write_text('{"ready": true}\n', encoding="utf-8", newline="\n")
    todo = [e for e in entries() if not only or e["id"] in only]
    bad = []
    for sk in todo:
        status, size = build_one(sk, a.force, a.retranslate)
        print(f"{status:8} {sk['id']} {size / 1024:.1f} KB", flush=True)
        if status not in ("built", "skip"):
            bad.append(sk["id"])
    if a.sheet:
        contact_sheet(a.sheet, [e for e in entries() if (ROOT / "dist" / e["id"] / "cover.webp").is_file()])
    if bad:
        print("PROBLEMS:", bad, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
