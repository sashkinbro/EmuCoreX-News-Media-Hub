"""Xbox packages of the controller skins.

Every skin of the Store exists for PlayStation buttons (item.ecxcontrols) and without any labels (neutral.ecxcontrols).
This script adds the third one, for EmuCoreB: the same skin painted by the same painters with the buttons of the Xbox
and Xbox 360 pads on it - A, B, X, Y in their own colours, LB/RB, LT/RT, LS/RS, BACK, START, the small white and black
buttons of the first pad and the Guide button with its ring of light. No logos.

  store/controls/dist/<id>/xbox.ecxcontrols     the package
  store/controls/dist/<id>/xbox-cover.webp      its cover
  store/controls/dist/<id>/xbox-ingame.webp     its in-game picture
  store/controls/dist/<id>/xbox-build.json      digest of what it was made from

  python scripts/build-xbox-controls.py [ids...] [--force] [--jobs N] [--sheet out.png]

The d-pad and the stick carry no labels, so they are taken from item.ecxcontrols as they are.
"""
import colorsys
import copy
import hashlib
import importlib.util
import io
import itertools
import json
import math
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
DIST = HERE.parent / "store" / "controls" / "dist"

FACES = ("a", "b", "x", "y")
# Where a button stands on the pad, for skins whose face buttons do not differ in colour.
SPOT = {"a": "cross", "b": "circle", "x": "square", "y": "triangle", "lb": "l1", "rb": "r1", "lt": "l2", "rt": "r2",
        "ls": "l3", "rs": "r3", "back": "select", "start": "start", "white": "l3", "black": "r3", "guide": "l3"}
TEXT = {k: k.upper() for k in FACES + ("lb", "rb", "lt", "rt", "ls", "rs", "back", "start")}
SHARED = ["dpad_up", "dpad_down", "dpad_left", "dpad_right", "analog_base", "analog_stick", "left_input_toggle"]
# The hue of each face button, and the range that already reads as that colour.
HUE = {"a": (126, 95, 150), "b": (356, 340, 372), "x": (212, 198, 226), "y": (48, 42, 58)}
LIT = (116, 212, 84)  # the lit quarter of the ring of light

BITS = {"A": [".XXX.", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"],
        "B": ["XXXX.", "X...X", "X...X", "XXXX.", "X...X", "X...X", "XXXX."],
        "X": ["X...X", "X...X", ".X.X.", "..X..", ".X.X.", "X...X", "X...X"],
        "Y": ["X...X", "X...X", ".X.X.", "..X..", "..X..", "..X..", "..X.."],
        "L": ["X....", "X....", "X....", "X....", "X....", "X....", "XXXXX"],
        "R": ["XXXX.", "X...X", "X...X", "XXXX.", "X.X..", "X..X.", "X...X"],
        "S": [".XXXX", "X....", "X....", ".XXX.", "....X", "....X", "XXXX."],
        "T": ["XXXXX", "..X..", "..X..", "..X..", "..X..", "..X..", "..X.."]}
SMALL_BITS = {"A": ["XXX", "X.X", "XXX", "X.X", "X.X"], "B": ["XX.", "X.X", "XX.", "X.X", "XX."],
              "C": ["XXX", "X..", "X..", "X..", "XXX"], "K": ["X.X", "X.X", "XX.", "X.X", "X.X"],
              "R": ["XX.", "X.X", "XX.", "X.X", "X.X"], "S": ["XXX", "X..", "XXX", "..X", "XXX"],
              "T": ["XXX", ".X.", ".X.", ".X.", ".X."]}


# ---------------------------------------------------------------------------------------------- painters of the Store


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Brush:
    """What is painted now: read by the patched label painters below."""
    button = None
    quarter = False  # only the lit quarter of the ring of light
    mask = None      # the last label mask


def letters(lib):
    arc = lib.arc_pts
    lib.GLYPHS.update({
        "A": [[(0.02, 1), (0.32, 0), (0.62, 1)], [(0.13, 0.66), (0.51, 0.66)]],
        "B": [[(0.06, 0.48), (0.06, 0), (0.32, 0)] + arc(0.32, 0.24, 0.24, 0.24, -90, 90, 10) + [(0.06, 0.48)],
              [(0.06, 0.48), (0.06, 1), (0.34, 1)] + arc(0.34, 0.74, 0.26, 0.26, 90, -90, 10) + [(0.06, 0.48)]],
        "C": [arc(0.34, 0.5, 0.29, 0.5, -48, -312, 22)],
        "K": [[(0.06, 0), (0.06, 1)], [(0.58, 0), (0.06, 0.6)], [(0.25, 0.4), (0.6, 1)]],
        "S": [arc(0.32, 0.25, 0.26, 0.25, -25, -270, 16) + arc(0.32, 0.75, 0.27, 0.25, -90, 155, 16)[1:]],
        "T": [[(0.02, 0), (0.62, 0)], [(0.32, 0), (0.32, 1)]],
        "X": [[(0.04, 0), (0.6, 1)], [(0.6, 0), (0.04, 1)]],
        "Y": [[(0.03, 0), (0.32, 0.5), (0.61, 0)], [(0.32, 0.5), (0.32, 1)]],
    })


def patch(lib):
    """Makes the painters of [lib] print the buttons of the Xbox pads instead of the PlayStation ones."""
    letters(lib)
    S = lib.S
    label, mark = lib.label_mask, lib.Ctx.mark_mask

    def symbol_mask(sym, size, cx, cy, R, t, filled):
        return label(TEXT[Brush.button], size, cx, cy, R * 1.9, t * (1.45 if filled else 1.12))

    def label_mask(text, size, cx, cy, height, thick):
        return label(TEXT[Brush.button], size, cx, cy, height, thick)

    def ring_mask(c):
        m = c.new()
        d = ImageDraw.Draw(m)
        r, t = 62 * S, 17 * S
        for quarter in range(4):
            if (quarter == 2) == Brush.quarter:
                lib.stroke(d, lib.arc_pts(c.cx, c.cy, r, r, quarter * 90 + 14, quarter * 90 + 76, 20), t)
        if not Brush.quarter:
            d.ellipse([c.cx - 33 * S, c.cy - 33 * S, c.cx + 33 * S, c.cy + 33 * S], fill=255)
        return m

    def word_mask(c, thick):
        # As large as the shape of this very skin allows; both words have the same size.
        M = np.asarray(c.skin.shape(c) if hasattr(c.skin, "shape") else c.geom(0)) > 128
        mid = int((c.rect_box()[1] + c.rect_box()[3]) / 2 * S)
        rows = M[mid - 16 * S:mid + 16 * S].all(0)
        room = rows.sum() / S - 34
        h = max(15.0, min(37.0, room / 4.0)) * min(1.0, c.skin.sym_scale ** 0.5)
        cols = np.where(rows)[0]
        cx = (cols[0] + cols[-1]) / 2.0 if cols.size else c.cx
        return label(TEXT[Brush.button], (c.w, c.h), cx, mid, h * S, min(h * 0.2, 7.4 * (thick * c.skin.sym_thick) ** 0.5) * S)

    def mark_mask(self, thick=1.0, scale=1.0, filled=False):
        if lib.BLANK or Brush.button in ("white", "black"):
            m = self.new()
        elif Brush.button == "guide":
            m = ring_mask(self)
        elif Brush.button in ("back", "start"):
            m = word_mask(self, thick)
        else:
            m = mark(self, thick, scale, filled)
        Brush.mask = m
        return m

    def no_count_dots(sk, c, m, col):
        # The dyslexia-friendly labels count L1/L2 with dots; letters need none.
        keep, lib.BLANK = lib.BLANK, True
        try:
            return dyslexic(sk, c, m, col)
        finally:
            lib.BLANK = keep

    lib.symbol_mask, lib.label_mask, lib.Ctx.mark_mask = symbol_mask, label_mask, mark_mask
    dyslexic = lib.GLYPHS_STYLE.get("dyslexic")
    if dyslexic:
        lib.GLYPHS_STYLE["dyslexic"] = no_count_dots
    return lib


_libs = None


def skins():
    """Every skin of the Store with the painters that made it."""
    global _libs
    if _libs is None:
        concept, heroes, wave = (_load(n, f) for n, f in (("xb_concept", "build-concept-skins.py"), ("xb_heroes", "build-heroes-controls.py"),
                                                          ("xb_wave", "build-kits-wave4.py")))
        found = {}
        for lib, ids in ((concept.CL, concept.IDS), (heroes.CL, heroes.IDS), (wave.load_controls(), wave.CONTROL_IDS),
                         (_load("xb_store", "build-store-controls.py"), None)):
            patch(lib)
            for s in lib.SKINS:
                if s.id not in found and (ids is None or s.id in ids):
                    found[s.id] = (lib, s)
        _libs = found
    return _libs


# ------------------------------------------------------------------------------------------------------------ colours


def hsv(c):
    h, s, v = colorsys.rgb_to_hsv(*(x / 255.0 for x in c[:3]))
    return h * 360, s, v


def rgb(h, s, v):
    return tuple(int(round(x * 255)) for x in colorsys.hsv_to_rgb((h % 360) / 360.0, s, v))


def colours_in(v):
    if isinstance(v, (tuple, list)):
        if len(v) >= 3 and all(isinstance(x, (int, float)) for x in v):
            return [v]
        return [c for x in v for c in colours_in(x)]
    return []


def hue_gap(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def off_hue(button, h):
    lo, hi = HUE[button][1:]
    return 0 if lo <= h <= hi or lo <= h + 360 <= hi else hue_gap(h, HUE[button][0])


def face_tables(skin, lib):
    """The tables of [skin] that give each face button a colour of its own."""
    out = []
    for name in dir(skin):
        v = getattr(skin, name) if not name.startswith("__") else None
        if not isinstance(v, dict) or not any(f in v for f in lib.FACE):
            continue
        hues = []
        for f in lib.FACE:
            cols = colours_in(v.get(f, v.get("main", ())))
            strong = [hsv(c)[0] for c in cols if hsv(c)[1] > 0.12]
            hues.append(strong[0] if strong else None)
        known = [h for h in hues if h is not None]
        apart = []
        for h in known:
            if all(hue_gap(h, o) > 18 for o in apart):
                apart.append(h)
        if len(apart) >= 3:
            out.append((name, dict(zip(lib.FACE, hues))))
    return out


def retint(button, v):
    if isinstance(v, (tuple, list)):
        if len(v) >= 3 and all(isinstance(x, (int, float)) for x in v):
            h, s, val = hsv(v)
            if s <= 0.12 or off_hue(button, h) == 0:
                return v
            target = HUE[button][0] - (8 if button == "y" and val < 0.6 else 0)
            return rgb(target, s, val) + tuple(v[3:])
        return type(v)(retint(button, x) for x in v)
    return v


def face_plan(skin, lib):
    """Which PlayStation button of the skin each of A, B, X, Y is painted from, and whether it takes the Xbox colour."""
    tables = face_tables(skin, lib)
    if skin.id == "pad-hero-d":  # its four colours are in the painter itself
        return {"a": "triangle", "b": "circle", "x": "cross", "y": "square"}, []
    if not tables:
        return {f: SPOT[f] for f in FACES}, []

    def cost(order):
        return sum(off_hue(f, hues[p]) if hues[p] is not None else 60 for _, hues in tables for f, p in zip(FACES, order))
    best = min(itertools.permutations(("triangle", "circle", "cross", "square")), key=cost)
    return dict(zip(FACES, best)), [name for name, _ in tables]


def lum(c):
    def lin(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2])


# ---------------------------------------------------------------------------------------------------------- rendering


def render(lib, skin, part, pressed, blank=False):
    keep, lib.BLANK = lib.BLANK, blank
    try:
        return skin.render(part, pressed)
    finally:
        lib.BLANK = keep


def grid_of(skin):
    return 8 if skin.id == "pixel-8bit" else getattr(skin, "pgrid", 0)


def on_grid(lib, skin, button, part, pressed):
    """Pixel-art skins: the label is set pixel by pixel on the label-free art."""
    g = grid_of(skin)
    tile = render(lib, skin, part, pressed, blank=True)
    c = lib.Ctx(skin, part, pressed)
    small = tile.resize((c.tw // g, c.th // g), Image.NEAREST)
    d = ImageDraw.Draw(small)
    if skin.id == "pixel-8bit":
        ink = (252, 252, 255) if c.kind == "face" else (40, 36, 70)
    else:
        ink = skin.ink_p if pressed and skin.ink_p else skin.sym_color(c)
    unit = max(1, 8 // g)
    cx, cy = small.width // 2, small.height // 2
    if c.kind in ("sh1", "sh2", "small"):
        box = c.rect_box()
        cy = int((box[1] + box[3]) / 2 / g) - (unit if c.kind == "small" else 0)
    cy += unit if pressed else 0
    if button == "guide":
        for lit in (False, True):
            Brush.quarter = lit
            m = c.mark_mask().resize(small.size, Image.BOX).point(lambda v: 255 if v > 110 else 0)
            Brush.quarter = False
            small.paste(Image.new("RGBA", small.size, (LIT if lit else tuple(ink[:3])) + (255,)), (0, unit if pressed else 0), m)
    else:
        bits, fs = (SMALL_BITS, unit) if c.kind == "small" else (BITS, {"face": unit * 2, "l3": unit * 3 // 2}.get(c.kind, unit))
        bw, bh = (3, 5) if bits is SMALL_BITS else (5, 7)
        text = TEXT[button]
        x0 = cx - (len(text) * (bw + 1) * fs - fs) // 2
        for i, ch in enumerate(text):
            for ry, row in enumerate(bits[ch]):
                for rx, v in enumerate(row):
                    if v == "X":
                        px, py = x0 + i * (bw + 1) * fs + rx * fs, cy - bh * fs // 2 + ry * fs
                        d.rectangle([px, py, px + fs - 1, py + fs - 1], fill=tuple(ink[:3]) + (255,))
    return small.resize(tile.size, Image.NEAREST)


def cap(lib, skin, button, pressed):
    """The white and the black button: the round button of the skin in that colour, its texture and light kept."""
    part = SPOT[button]
    tile = render(lib, skin, part, pressed, blank=True)
    c = lib.Ctx(skin, part, pressed)
    M = lib.finish(lib.paint(skin.shape(c) if hasattr(skin, "shape") else c.geom(0), (255, 255, 255)), c).resize(tile.size).getchannel("A")
    a = np.asarray(tile, np.float32)
    grey = a[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
    body = (np.asarray(M) > 200) & (a[..., 3] > 30)
    mean = float(np.median(grey[body])) if body.any() else 128.0
    white = button == "white"
    level, gain, lo, hi = (232, 0.5, 128, 255) if white else (30, 0.42, 4, 150)
    if pressed:
        level += -26 if white else 26
    grey = np.clip(level + (grey - mean) * gain, lo, hi)
    alpha = a[..., 3]
    outside = np.asarray(M) < 30  # shadows and glows around the button stay dark or faint
    grey = np.where(outside, np.clip(a[..., :3].mean(-1), 0, 255), grey)
    toned = Image.fromarray(np.dstack([grey, grey, grey, alpha]).astype(np.uint8), "RGBA")
    ground = lib.paint(M, (level,) * 3, 0.92)
    out = Image.alpha_composite(ground, toned)
    if not grid_of(skin):
        rim = lib.ring_of(M, 0.8)
        out = Image.alpha_composite(out, lib.paint(rim, (96, 98, 104) if white else (172, 176, 184), 0.7))
    return out


def contrast(tile, bare, mask):
    m = np.asarray(mask.resize(tile.size, Image.BOX)) > 200
    if not m.any():
        return 21.0
    back = Image.new("RGBA", tile.size, (70, 84, 100, 255))
    one, two = (np.asarray(Image.alpha_composite(back, t).convert("RGB"), np.float32)[m].mean(0) for t in (tile, bare))
    x, y = sorted((lum(one), lum(two)))
    return (y + 0.05) / (x + 0.05)


def xbox_face(lib, skin, button, part, tables):
    sk = copy.copy(skin)
    sk._cache = {}
    for name in tables:
        table = dict(getattr(sk, name))
        table[part] = retint(button, table.get(part, table.get("main")))
        setattr(sk, name, table)
    if grid_of(sk):
        return [on_grid(lib, sk, button, part, p) for p in (False, True)]
    first = render(lib, sk, part, False)
    if tables:
        bare = render(lib, sk, part, False, blank=True)
        ratio = contrast(first, bare, label_of(lib, sk, part))
        if ratio < 2.0:
            own = sk.sym_color(lib.Ctx(sk, part, False))
            h, s, v = hsv(own)
            tries = [rgb(h - (8 if button == "y" else 0), min(1, max(s, 0.75)), v * k) for k in (0.8, 0.64, 0.5)] if s > 0.12 else []
            tries += [lib.darkc(rgb(HUE[button][0] - (8 if button == "y" else 0), 0.9, 0.42), 0.1), (255, 255, 255)]
            best = (ratio, None, first)
            plain = sk
            for ink in tries:
                sk = inked(plain, ink)
                tile = render(lib, sk, part, False)
                r = contrast(tile, bare, label_of(lib, sk, part))
                if r > best[0]:
                    best = (r, ink, tile)
                if r >= 2.4:
                    break
            sk, first = inked(plain, best[1]) if best[1] else plain, best[2]
            if best[0] < 1.8:  # the painter prints in white whatever it is told: a deeper button then
                sk = copy.copy(plain)
                sk._cache = {}
                for name in tables:
                    setattr(sk, name, {**getattr(plain, name), part: deeper(getattr(plain, name)[part])})
                first = render(lib, sk, part, False)
    return [first, render(lib, sk, part, True)]


def deeper(v):
    if len(v) >= 3 and all(isinstance(x, (int, float)) for x in v):
        h, s, val = hsv(v)
        return rgb(h - 9 if 30 < h < 70 else h, min(1, s * 1.6 + 0.1), val * 0.84) + tuple(v[3:]) if s > 0.12 else v
    return type(v)(deeper(x) for x in v)


def inked(skin, ink):
    """[skin] with every label in [ink], whichever way its painter asks for the colour."""
    sk = copy.copy(skin)
    sk._cache = {}
    sk.sym_color = lambda c: ink
    sk.mark_col = ink
    return sk


def label_of(lib, sk, part):
    return lib.Ctx(sk, part, False).mark_mask()


def guide(lib, skin, pressed):
    part = SPOT["guide"]
    if grid_of(skin):
        return on_grid(lib, skin, "guide", part, pressed)
    rest = render(lib, skin, part, pressed)
    sk = copy.copy(skin)
    sk._cache = {}
    sk.sym_color = lambda c: LIT
    Brush.quarter = True
    try:
        lit = render(lib, sk, part, pressed)
    finally:
        Brush.quarter = False
    w, h = rest.size
    region = Image.new("L", rest.size, 0)
    ImageDraw.Draw(region).pieslice([w / 2 - 88, h / 2 - 88, w / 2 + 88, h / 2 + 88], 180, 270, fill=255)
    ImageDraw.Draw(region).ellipse([w / 2 - 43, h / 2 - 43, w / 2 + 43, h / 2 + 43], fill=0)
    return Image.composite(lit, rest, region)


def render_xbox(lib, skin):
    T = {}
    spots, tables = face_plan(skin, lib)
    for button, spot in SPOT.items():
        Brush.button = button
        if button in FACES:
            pair = xbox_face(lib, skin, button, spots[button], tables)
        elif button in ("white", "black"):
            pair = [cap(lib, skin, button, p) for p in (False, True)]
        elif button == "guide":
            pair = [guide(lib, skin, p) for p in (False, True)]
        elif grid_of(skin):
            pair = [on_grid(lib, skin, button, spot, p) for p in (False, True)]
        else:
            pair = [render(lib, skin, spot, p) for p in (False, True)]
        T[button], T[button + "_pressed"] = pair
    return T


# ----------------------------------------------------------------------------------------------------------- pictures

FACE_SPOTS = (("y", 0, -1), ("x", -1, 0), ("b", 1, 0), ("a", 0, 1))


def make_cover(lib, skin, T):
    W, H = 640, 360
    bg = lib.grad(W, H, [(0, skin.backdrop[0]), (1, skin.backdrop[1])]).convert("RGBA")
    bg = lib.over(bg, lib.rgrad(W, H, W / 2, H * 0.45, W * 0.55, [(0, (255, 255, 255, 34)), (1, (255, 255, 255, 0))]))
    px = skin.pixel
    for part in ("analog_base", "analog_stick"):
        lib.put(bg, T[part], 132, 150, 0.56, 1.0, px)
    lib.dpad_put(bg, T, 298, 222, 0.33, 1.0, px)
    for name, dx, dy in FACE_SPOTS:
        lib.put(bg, T[name], 502 + dx * 64, 176 + dy * 64, 0.42, 1.0, px)
    return bg.convert("RGB")


def make_ingame(lib, skin, T):
    im = lib.scene_for(skin.scene).convert("RGBA")
    op, px = skin.opacity, skin.pixel

    def put(name, x, y, k):
        lib.put(im, T[name], x, y, k, op, px)
    put("lt", 130, 78, 0.74)
    put("lb", 130, 180, 0.74)
    put("rt", 1150, 78, 0.74)
    put("rb", 1150, 180, 0.74)
    for name, x, y in (("analog", 170, 372), ("analog", 900, 560)):
        put(name + "_base", x, y, 0.76)
        put(name + "_stick", x, y, 0.76)
    lib.dpad_put(im, T, 384, 548, 0.46, op, px)
    for name, dx, dy in FACE_SPOTS:
        put(name + ("_pressed" if name == "a" else ""), 1104 + dx * 82, 372 + dy * 82, 0.52)
    put("back", 556, 650, 0.44)
    put("guide", 640, 650, 0.3)
    put("start", 724, 650, 0.44)
    return im.convert("RGB")


# ------------------------------------------------------------------------------------------------------------- output


def digest_of(skin_id):
    made = json.loads((DIST / skin_id / "build.json").read_text(encoding="utf-8"))["sourceSha256"]
    return hashlib.sha256(made.encode() + Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def image_bytes(tile, pixel):
    """WebP, as the package format allows: a third of the size of PNG, which 191 more packages feel."""
    b = io.BytesIO()
    if pixel:
        tile.save(b, "WEBP", lossless=True, quality=100, method=6)
    else:
        tile.save(b, "WEBP", quality=93, alpha_quality=100, method=6)
    return b.getvalue()


def package(lib, skin, images):
    spec = {"images": {k: k + ".webp" for k in sorted(images)}, "tint": None, "opacity": skin.opacity, "pressEffect": skin.press}
    manifest = {"formatVersion": 1, "id": skin.id, "version": lib.PACKAGE_VERSION, "skin": spec}
    files = [("controls.json", json.dumps(manifest, indent=2).encode() + b"\n")] + [(k + ".webp", images[k]) for k in sorted(images)]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, data in files:
            info = zipfile.ZipInfo(name, lib.ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data, compresslevel=9)
    return buf.getvalue()


def build(skin_id, force=False):
    out = DIST / skin_id
    stamp, digest = out / "xbox-build.json", digest_of(skin_id)
    names = ("xbox.ecxcontrols", "xbox-cover.webp", "xbox-ingame.webp", "xbox-build.json")
    if not force and all((out / n).is_file() for n in names) and json.loads(stamp.read_text(encoding="utf-8"))["sourceSha256"] == digest:
        return "skipped " + skin_id
    lib, skin = skins()[skin_id]
    with zipfile.ZipFile(out / "item.ecxcontrols") as z:
        shared = {n[:-4]: z.read(n) for n in z.namelist() if n.endswith(".png") and n[:-4].removesuffix("_pressed") in SHARED}
    T = render_xbox(lib, skin)
    T.update({k: Image.open(io.BytesIO(v)).convert("RGBA") for k, v in shared.items()})
    (out / "xbox.ecxcontrols").write_bytes(package(lib, skin, {k: image_bytes(v, skin.pixel or grid_of(skin) > 0) for k, v in T.items()}))
    (out / "xbox-cover.webp").write_bytes(lib.webp_bytes(make_cover(lib, skin, T)))
    (out / "xbox-ingame.webp").write_bytes(lib.webp_bytes(make_ingame(lib, skin, T)))
    stamp.write_text(json.dumps({"sourceSha256": digest}, indent=2) + "\n", encoding="utf-8", newline="\n")
    return "built   " + skin_id


def sheet(ids, path):
    """Every button of every skin in a row, to look at."""
    order = list(SPOT)
    k, rows = 80, len(ids)
    im = Image.new("RGB", (len(order) * k + 130, rows * k), (58, 72, 88))
    d = ImageDraw.Draw(im)
    for r, skin_id in enumerate(ids):
        d.text((4, r * k + 30), skin_id, fill=(255, 255, 255))
        with zipfile.ZipFile(DIST / skin_id / "xbox.ecxcontrols") as z:
            for i, name in enumerate(order):
                t = Image.open(io.BytesIO(z.read(name + ".webp"))).convert("RGBA")
                t.thumbnail((k - 4, k - 4), Image.LANCZOS)
                im.paste(t, (130 + i * k + (k - t.width) // 2, r * k + (k - t.height) // 2), t)
    im.save(path)


def main(argv):
    force, jobs, out, ids = "--force" in argv, 1, None, []
    it = iter(argv)
    for a in it:
        if a == "--jobs":
            jobs = int(next(it))
        elif a == "--sheet":
            out = next(it)
        elif not a.startswith("--"):
            ids.append(a)
    ids = ids or sorted(p.name for p in DIST.iterdir() if (p / "item.ecxcontrols").is_file())
    missing = [i for i in ids if i not in skins()]
    if missing:
        raise SystemExit("No painter for: " + ", ".join(missing))
    if jobs > 1:
        with ProcessPoolExecutor(jobs) as pool:
            for line in pool.map(build, ids, itertools.repeat(force)):
                print(line, flush=True)
    else:
        for i in ids:
            print(build(i, force), flush=True)
    if out:
        sheet(ids, out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
