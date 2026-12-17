#!/usr/bin/env python3
"""Embeds live AGSL backgrounds into theme packages.

Input:  themes/shaders/<id>.agsl                  (shader source, the uniform contract is in the app's THEME_FORMAT.md)
        <root>/<id>/theme.json                     (root defaults to themes/src)
Output: <root>/<id>/theme.json                     background.shader = {code, speed, intensity, fps, resolution}
        <root>/<id>/background.webp                a still of the shader (1080x1920, t = 7.3 s, the frame the app shows
                                                   with animations off); apps without shader support show it instead

The shader lives inside theme.json, so apps that predate it keep installing the package (unknown keys are ignored)
and fall back to background.motion or the still image. Rendering needs moderngl and a GPU.

Run:  python scripts/embed-theme-shaders.py [--root DIR] [--no-render] id [id ...]
Then rebuild the packages:  python scripts/build-themes.py <ids>
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SHADERS = ROOT / "themes" / "shaders"
RENDER = Path(__file__).resolve().parent / "render-theme-shader.py"
MAX_CODE = 24_000  # the app refuses longer code (LiveShader.MAX_CODE_LENGTH)
STILL_TIME = 7.3


def minify(src):
    out = []
    for line in src.splitlines():
        line = re.sub(r"//.*$", "", line).strip()
        if line:
            out.append(re.sub(r"\s+", " ", line))
    return "\n".join(out) + "\n"


def embed(theme_dir, shader_id, render=True, speed=1.0, intensity=0.8, fps=30, resolution=0.5):
    theme_path = theme_dir / "theme.json"
    theme = json.loads(theme_path.read_text(encoding="utf-8"))
    code = minify((SHADERS / f"{shader_id}.agsl").read_text(encoding="utf-8"))
    if len(code) > MAX_CODE:
        sys.exit(f"{shader_id}: shader is {len(code)} chars, the app takes at most {MAX_CODE}")
    bg = theme.setdefault("background", {})
    bg["shader"] = {"code": code, "speed": speed, "intensity": intensity, "fps": fps, "resolution": resolution}
    theme_path.write_text(json.dumps(theme, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    if render:
        c = theme["colors"]
        colors = ",".join([c["primary"], c["secondary"], c["tertiary"], c["onBackground"], c["background"]])
        with tempfile.TemporaryDirectory() as tmp:
            png = Path(tmp) / "still.png"
            subprocess.run([sys.executable, str(RENDER), str(SHADERS / f"{shader_id}.agsl"), str(png), "--size", "1080x1920",
                            "--time", str(STILL_TIME), "--colors", colors, "--intensity", str(intensity),
                            "--dim", str(bg.get("dim", 0.0)), "--density", "2.75"], check=True, stdout=subprocess.DEVNULL)
            Image.open(png).convert("RGB").save(theme_dir / "background.webp", "WEBP", quality=88, method=6)
    print(f"{shader_id}: {len(code)} chars" + (", still rendered" if render else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--root", default=str(ROOT / "themes" / "src"))
    ap.add_argument("--no-render", action="store_true")
    a = ap.parse_args()
    root = Path(a.root)
    for theme_id in a.ids:
        embed(root / theme_id, theme_id, render=not a.no_render)


if __name__ == "__main__":
    main()
