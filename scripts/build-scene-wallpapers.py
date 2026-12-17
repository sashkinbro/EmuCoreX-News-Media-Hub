#!/usr/bin/env python3
"""Builds store wallpapers from the live theme scenes in themes/shaders/ (rendered on the GPU, see
render-theme-shader.py), so a wallpaper and its theme share one picture.

Run:  python scripts/build-scene-wallpapers.py [--root store/wallpaper] wallpaper-id ...
Each id maps to a shader and the palette of its theme in SCENES below. The listing (names, descriptions)
must already exist in <root>/src/<id>/listing.json; this script replaces the picture and the package.
"""
import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
HUB = HERE.parent
SHADERS = HUB / "themes" / "shaders"

# wallpaper id -> (shader, primary, secondary, tertiary, ink, background, time)
SCENES = {
    "codec-ops-call": ("codec-ops", "#3DFF7A", "#B6FF3D", "#FF4A3D", "#D8FFE0", "#010603", 7.3),
    "command-window-crystal": ("command-window-pro", "#F2C14E", "#7FD8FF", "#C59BFF", "#FFFFFF", "#060C22", 7.3),
    "voxel-world-ore-cave": ("voxel-world-pro", "#5CDBD5", "#FF8A1A", "#D02828", "#FFFFFF", "#121214", 7.3),
    "voxel-world-sunrise": ("voxel-world", "#6BB03E", "#5CDBD5", "#FCEE4B", "#FFFFFF", "#3A2A1C", 7.3),
    "kart-cup-star-ribbon": ("kart-cup-pro", "#FFD21A", "#FF4A8A", "#3AB8FF", "#FFFFFF", "#07051C", 7.3),
}


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def render(shader, colors, t, size):
    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "w.png"
        subprocess.run([sys.executable, str(HERE / "render-theme-shader.py"), str(SHADERS / f"{shader}.agsl"), str(png),
                        "--size", f"{size[0]}x{size[1]}", "--time", str(t), "--colors", ",".join(colors),
                        "--intensity", "0.8", "--dim", "0", "--density", "3.5"], check=True, stdout=subprocess.DEVNULL)
        return Image.open(png).convert("RGB")


def build(WL, root, wid):
    shader, *colors, t = SCENES[wid]
    ldir, ddir = root / "src" / wid, root / "dist" / wid
    listing = json.loads((ldir / "listing.json").read_text(encoding="utf-8"))
    im = render(shader, colors[:5], t, (WL.W, WL.H))
    listing["swatch"] = WL.auto_swatch(im)
    listing["version"] = listing.get("version", 1) + 1
    (ldir / "listing.json").write_text(json.dumps(listing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    q, wp = 90, WL.webp_bytes(im, 90)
    while len(wp) > 3_800_000 and q > 60:
        q -= 6
        wp = WL.webp_bytes(im, q)
    entry = {"id": wid, "dim": 0.15}
    pkg = WL.det_zip([("wallpaper.json", (json.dumps(WL.wall_json(entry), indent=2) + "\n").encode(), zipfile.ZIP_DEFLATED),
                      ("wallpaper.webp", wp, zipfile.ZIP_STORED)])
    ddir.mkdir(parents=True, exist_ok=True)
    (ddir / "item.ecxwall").write_bytes(pkg)
    cover = im.resize((540, 960), Image.LANCZOS)
    for name, pic in (("cover.webp", cover), ("phone.webp", WL.phone_mock(cover))):
        cq, cb = 84, WL.webp_bytes(pic, 84)
        while len(cb) > 580_000 and cq > 50:
            cq -= 6
            cb = WL.webp_bytes(pic, cq)
        (ddir / name).write_bytes(cb)
    sha = hashlib.sha256((SHADERS / f"{shader}.agsl").read_bytes() + json.dumps(listing, sort_keys=True).encode()).hexdigest()
    (ddir / "build.json").write_text(json.dumps({"sourceSha256": sha}, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("built", wid, im.size, f"{len(wp) // 1024} KiB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--root", default=str(HUB / "store" / "wallpaper"))
    a = ap.parse_args()
    WL = _load("ecx_walls_lib", "build-store-wallpapers.py")
    for wid in a.ids or list(SCENES):
        build(WL, Path(a.root), wid)


if __name__ == "__main__":
    main()
