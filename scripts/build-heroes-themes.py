#!/usr/bin/env python3
"""EmuCore Heroes: one interface theme per hero of the EmuCore anime trailer (kit:emucore-heroes).

Writes themes/src/<id>/{theme.json,listing.json,background.webp}; build the packages afterwards with
    python scripts/build-themes.py hero-x hero-r hero-a hero-v hero-c hero-d hero-h
(build-themes.py itself is not touched: its bytes are part of every theme's build digest).

Usage: python scripts/build-heroes-themes.py [--art DIR] [--only id,id] [--check]
--art DIR holds the masters <id>.png (portrait, at least 1080x1920). Without a master an existing background.webp is kept;
a theme with neither is written without an image.
Names and descriptions (18 locales): scripts/heroes_kit_text.json
"""
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HUB = HERE.parent
KIT = "emucore-heroes"
PUBLISHED = "2026-12-23T17:45:00Z"
LOCALES = "en ar cs de es fa fr hi id it ja ko pl pt ru tr uk zh".split()
KEYS = "primary onPrimary secondary tertiary background surface surfaceVariant onBackground onSurface onSurfaceVariant outline error".split()
PAIRS = [("onPrimary", "primary", 4.5), ("onBackground", "background", 7), ("onSurface", "surface", 7), ("onSurfaceVariant", "surfaceVariant", 4.5),
         ("onSurfaceVariant", "surface", 4.5), ("onSurfaceVariant", "background", 4.5), ("onSurface", "surfaceVariant", 4.5),
         ("primary", "surface", 3), ("primary", "background", 3), ("error", "surface", 4.5)]


def theme(id, pro, dark, colors, accents, shape, typo, fx, comp, borders, icons, dim, motion, featured=False):
    return dict(id=id, pro=pro, dark=dark, colors=dict(zip(KEYS, colors.split())), accents=accents.split(), shape=shape, typo=typo, fx=fx,
                comp=dict(zip(("card", "button", "chip", "switch", "header"), comp.split())), borders=borders, icons=icons, dim=dim,
                motion=dict(zip(("type", "speed", "density", "intensity"), motion)), featured=featured)


THEMES = [
    theme("hero-x", False, True, "#28E2FF #00171E #FF8A3D #8FB4FF #080C16 #111827 #1C2740 #EAF6FF #E4F1FB #A9C0D8 #33506E #FF8A8A",
          "#28E2FF #FF8A3D #8FB4FF", {"style": "cutDiagonal", "scale": 1.0}, {"font": "exo2", "titleCase": "upper", "letterSpacing": 1}, "neon",
          "holo glow tag led underline", {"width": 1.5, "accentEdge": "left"}, "squircle", 0.45, ("rain", 0.9, 0.35, 0.4), True),
    theme("hero-r", True, True, "#D5DCE8 #14161B #C9A45C #8FA3BF #121317 #1B1D23 #292C35 #F2F3F6 #ECEEF2 #B4BAC6 #4C515E #FF9E94",
          "#D5DCE8 #C9A45C #B0524A", {"style": "square", "scale": 0.6}, {"font": "lora", "letterSpacing": 0.5}, "standard",
          "flat outline tag track underline", {"width": 1, "accentEdge": "left"}, "none", 0.45, ("snow", 0.5, 0.3, 0.45)),
    theme("hero-a", True, False, "#B84300 #FFFFFF #0B6FA8 #8A5A00 #EAF5FC #FFFFFF #FFE9D6 #1D2A36 #1D2A36 #4C4640 #D9B596 #B3151B",
          "#FF7A1A #2E9BD6 #FFB428", {"style": "rounded", "scale": 1.5}, {"font": "rubik"}, "standard",
          "elevated raised3d pill track large-title", {"width": 0}, "circle", 0.3, ("bokeh", 0.6, 0.3, 0.35)),
    theme("hero-v", False, True, "#C28BFF #1C0638 #7A8CFF #FF8FD0 #0A0712 #140F20 #221A36 #F1EAFB #EBE3F8 #B9A9D6 #4A3A6C #FF9AA8",
          "#C28BFF #7A8CFF #FF8FD0", {"style": "rounded", "scale": 1.1}, {"font": "oswald", "letterSpacing": 1}, "standard",
          "glass soft pill track gradient", {"width": 1}, "circle", 0.45, ("fireflies", 0.5, 0.35, 0.6)),
    theme("hero-c", True, True, "#FF6A48 #240400 #FFB74A #E0E2EA #100A0A #1C1213 #321B1B #FBEDEA #F8E8E4 #DDB5AC #7A3630 #FFC0B4",
          "#FF6A48 #FFB74A #D8303A", {"style": "cut", "scale": 1.2}, {"font": "oswald", "titleCase": "upper", "letterSpacing": 1}, "standard",
          "inset gel square led solid", {"width": 2, "accentEdge": "top"}, "square", 0.45, ("embers", 0.8, 0.5, 0.7)),
    theme("hero-d", False, False, "#C2186B #FFFFFF #00735C #7A4FC0 #E4FBF4 #FFFFFF #FFE3F0 #4A1038 #4A1038 #7A3560 #F2A3C8 #B3151B",
          "#FF60A8 #5CECC8 #FFC93C", {"style": "rounded", "scale": 2.0}, {"font": "rubik"}, "bubble",
          "elevated raised3d pill track large-title", {"width": 2}, "circle", 0.3, ("bokeh", 0.7, 0.4, 0.45), True),
    theme("hero-h", False, True, "#FFD218 #1A1400 #FFFFFF #9FB6FF #0C0C0E #17171A #29282A #FBF8EC #F7F3E4 #CFC8AC #5E5630 #FF9A86",
          "#FFD218 #FFFFFF #F09A00", {"style": "cutDiagonal", "scale": 0.8}, {"font": "oswald", "titleCase": "upper", "letterSpacing": 1.5}, "standard",
          "ticket filled tag led solid", {"width": 2, "accentEdge": "left"}, "square", 0.45, ("rain", 2.2, 0.35, 0.45)),
]


def lum(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def ratio(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def contrast():
    bad = []
    for t in THEMES:
        for fg, bg, need in PAIRS:
            r = ratio(t["colors"][fg], t["colors"][bg])
            if r < need:
                bad.append(f"{t['id']}: {fg} on {bg} is {r:.2f}, needs {need}")
    return bad


def background(master, max_bytes=1900 * 1024):
    from PIL import Image
    im = Image.open(master).convert("RGB")
    s = max(1080 / im.width, 1920 / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - 1080) // 2, (im.height - 1920) // 2
    im = im.crop((x, y, x + 1080, y + 1920))
    for q in (92, 88, 84, 78, 70):
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=q, method=6)
        if buf.tell() <= max_bytes:
            break
    return buf.getvalue()


def main(argv):
    arg = lambda k: argv[argv.index(k) + 1] if k in argv else None
    bad = contrast()
    print("\n".join(bad) or f"contrast ok: {len(THEMES)} themes, {len(PAIRS)} pairs each")
    if bad:
        return 1
    if "--check" in argv:
        return 0
    art, only = arg("--art"), set((arg("--only") or "").split(",")) - {""}
    texts = json.loads((HERE / "heroes_kit_text.json").read_text(encoding="utf-8"))["themes"]
    dump = lambda p, o: p.write_text(json.dumps(o, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for t in THEMES:
        if only and t["id"] not in only:
            continue
        tx = texts[t["id"]]
        for loc in LOCALES:
            assert 0 < len(tx["name"][loc]) <= 40 and 0 < len(tx["description"][loc]) <= 160, (t["id"], loc)
        d = HUB / "themes" / "src" / t["id"]
        d.mkdir(parents=True, exist_ok=True)
        dump(d / "theme.json", {
            "formatVersion": 1, "id": t["id"], "version": 1, "minAppVersionCode": 257, "requiresPro": t["pro"], "author": "EmuCore",
            "name": tx["name"], "dark": t["dark"], "colors": t["colors"], "accents": t["accents"], "shape": t["shape"], "typography": t["typo"],
            "effects": {"style": t["fx"]}, "components": t["comp"], "borders": t["borders"], "icons": {"container": t["icons"]},
            "background": {"dim": t["dim"], "motion": t["motion"]}})
        dump(d / "listing.json", {"categories": ["anime", "game-kits"], "tags": ["kit:" + KIT], "featured": t["featured"], "publishedAt": PUBLISHED,
                                  "description": tx["description"]})
        master = Path(art) / f"{t['id']}.png" if art else None
        if master and master.is_file():
            (d / "background.webp").write_bytes(background(master))
        print(t["id"], "image" if (d / "background.webp").is_file() else "NO IMAGE YET")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
