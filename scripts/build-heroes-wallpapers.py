#!/usr/bin/env python3
"""EmuCore Heroes: wallpapers with the heroes of the EmuCore anime trailer (kit:emucore-heroes).

Usage: python scripts/build-heroes-wallpapers.py --art DIR [--only id,id] [--force]
DIR holds the finished masters <id>.png (portrait, at least 1440x2560). They stay outside this repository; only the packages are committed.
Titles, categories, dim, Pro flags and texts in 18 locales: "wallpapers" in scripts/heroes_kit_text.json
    {"<id>": {"category": "anime", "pro": false, "featured": false, "dim": 0.3, "publishedAt": "optional", "name": {..}, "description": {..}}}
"""
import hashlib
import importlib.util
import json
import sys
import zipfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
KIT = "emucore-heroes"
PUBLISHED = "2026-12-23T12:00:00Z"
LOCALES = "en ar cs de es fa fr hi id it ja ko pl pt ru tr uk zh".split()

_spec = importlib.util.spec_from_file_location("ecx_wallpapers_lib", HERE / "build-store-wallpapers.py")
WL = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(WL)


def load_master(path):
    im = Image.open(path).convert("RGB")
    if im.width < WL.W or im.height < WL.H:
        raise SystemExit(f"{path}: {im.width}x{im.height} is smaller than {WL.W}x{WL.H}; upscale the master first")
    s = max(WL.W / im.width, WL.H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - WL.W) // 2, (im.height - WL.H) // 2
    return im.crop((x, y, x + WL.W, y + WL.H))


def fit_webp(im, limit, q):
    data = WL.webp_bytes(im, q)
    while len(data) > limit and q > 50:
        q -= 5
        data = WL.webp_bytes(im, q)
    if len(data) > limit:
        raise SystemExit("image does not fit the size cap")
    return data


def build(wid, w, art, force):
    for loc in LOCALES:
        assert 0 < len(w["name"][loc]) <= 40 and 0 < len(w["description"][loc]) <= 160, (wid, loc)
    master = Path(art) / f"{wid}.png"
    if not master.is_file():
        return "NO MASTER"
    ldir, ddir = WL.ROOT / "src" / wid, WL.ROOT / "dist" / wid
    h = hashlib.sha256(master.read_bytes())
    for part in (json.dumps(w, sort_keys=True, ensure_ascii=False).encode(), Path(__file__).read_bytes().replace(b"\r\n", b"\n")):
        h.update(hashlib.sha256(part).digest())
    sha, stamp = h.hexdigest(), ddir / "build.json"
    if not force and stamp.is_file() and json.loads(stamp.read_text())["sourceSha256"] == sha:
        return "skip"
    im = load_master(master)
    listing = {"version": 1, "categories": ["kits", w["category"]], "tags": ["kit:" + KIT], "featured": w.get("featured", False), "publishedAt": w.get("publishedAt", PUBLISHED),
               "requiresPro": w["pro"], "minAppVersionCode": 0, "swatch": WL.auto_swatch(im), "name": w["name"], "description": w["description"]}
    ldir.mkdir(parents=True, exist_ok=True)
    ddir.mkdir(parents=True, exist_ok=True)
    (ldir / "listing.json").write_text(json.dumps(listing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    meta = (json.dumps(WL.wall_json({"id": wid, "dim": w["dim"]}), indent=2) + "\n").encode()
    (ddir / "item.ecxwall").write_bytes(WL.det_zip([("wallpaper.json", meta, zipfile.ZIP_DEFLATED), ("wallpaper.webp", fit_webp(im, 3_800_000, 92), zipfile.ZIP_STORED)]))
    cover = im.resize((540, 960), Image.LANCZOS)
    (ddir / "cover.webp").write_bytes(fit_webp(cover, 580_000, 86))
    (ddir / "phone.webp").write_bytes(fit_webp(WL.phone_mock(cover), 580_000, 84))
    stamp.write_text(json.dumps({"sourceSha256": sha}, indent=2) + "\n", encoding="utf-8", newline="\n")
    return "built"


def main(argv):
    arg = lambda k: argv[argv.index(k) + 1] if k in argv else None
    if not arg("--art"):
        raise SystemExit(__doc__)
    walls = json.loads((HERE / "heroes_kit_text.json").read_text(encoding="utf-8")).get("wallpapers", {})
    only, bad = set((arg("--only") or "").split(",")) - {""}, 0
    for wid, w in walls.items():
        if only and wid not in only:
            continue
        st = build(wid, w, arg("--art"), "--force" in argv)
        bad += st == "NO MASTER"
        print(f"{st:9} {wid}", flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
