"""Renders an EmuCore theme AGSL shader offline on the PC GPU (moderngl), with the same uniforms the app
binds. Usage:
  render.py shader.agsl out.png --size 1080x2400 --time 7.3 [--image bg.webp] [--frames 3 --dt 0.5]
            [--colors primary,secondary,tertiary,ink,background] [--intensity 0.8] [--dim 0.4] [--density 2.75]
"""
import argparse, re, sys
import numpy as np
import moderngl
from PIL import Image

def hexc(s):
    s = s.lstrip('#')
    if len(s) == 6: s = 'FF' + s
    a, r, g, b = (int(s[i:i+2], 16) / 255 for i in (0, 2, 4, 6))
    return (r, g, b, a)

def translate(src):
    s = src
    s = re.sub(r'layout\s*\(\s*color\s*\)\s*', '', s)
    s = re.sub(r'\bhalf([234])\b', r'vec\1', s)
    s = re.sub(r'\bfloat([234])x([234])\b', r'mat\1x\2', s)
    s = re.sub(r'\bfloat([234])\b', r'vec\1', s)
    s = re.sub(r'\bint([234])\b', r'ivec\1', s)
    s = re.sub(r'\bhalf\b', 'float', s)
    s = re.sub(r'uniform\s+shader\s+image\s*;', 'uniform sampler2D image_tex;', s)
    s = s.replace('image.eval(', 'image_eval(')
    s = re.sub(r'\bvec4\s+main\s*\(\s*vec2\s+(\w+)\s*\)', r'vec4 agsl_main(vec2 \1)', s)
    head = """#version 330
#define saturate(x) clamp(x, 0.0, 1.0)
out vec4 fragColor;
uniform vec2 _res;
uniform vec2 _imgsize;
uniform float _stretch;
"""
    img_fn = ""
    if 'image_tex' in s:
        img_fn = """
vec4 image_eval(vec2 p) {
    vec2 sc = _stretch > 0.5 ? _res / _imgsize : vec2(max(_res.x / _imgsize.x, _res.y / _imgsize.y));
    vec2 off = (_res - _imgsize * sc) * 0.5;
    if (_stretch > 0.5) off = vec2(0.0);
    vec2 uv = (p - off) / sc / _imgsize;
    return texture(image_tex, clamp(uv, 0.0, 1.0));
}
"""
    # image_eval must come after the sampler declaration: put it right after the uniform line.
    if img_fn:
        s = s.replace('uniform sampler2D image_tex;', 'uniform sampler2D image_tex;' + img_fn, 1)
    tail = """
void main() {
    vec2 fc = vec2(gl_FragCoord.x, _res.y - gl_FragCoord.y);
    fragColor = agsl_main(fc);
}
"""
    return head + s + tail

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('shader'); ap.add_argument('out')
    ap.add_argument('--size', default='1080x2400')
    ap.add_argument('--time', type=float, default=7.3)
    ap.add_argument('--frames', type=int, default=1)
    ap.add_argument('--dt', type=float, default=0.5)
    ap.add_argument('--image')
    ap.add_argument('--stretch', action='store_true')
    ap.add_argument('--colors', default='#E53935,#1E88E5,#FDD835,#1A1C1E,#F4F8FF')
    ap.add_argument('--intensity', type=float, default=0.8)
    ap.add_argument('--dim', type=float, default=0.4)
    ap.add_argument('--density', type=float, default=2.75)
    a = ap.parse_args()
    W, H = map(int, a.size.lower().split('x'))
    src = translate(open(a.shader, encoding='utf-8').read())
    ctx = moderngl.create_standalone_context()
    try:
        prog = ctx.program(vertex_shader="#version 330\nin vec2 v; void main(){gl_Position=vec4(v,0,1);}", fragment_shader=src)
    except Exception as e:
        print('COMPILE ERROR\n', e); print('\n'.join(f'{i+1:4} {l}' for i, l in enumerate(src.split('\n')))[:6000]); sys.exit(1)
    vbo = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], dtype='f4'))
    vao = ctx.simple_vertex_array(prog, vbo, 'v')
    fbo = ctx.simple_framebuffer((W, H)); fbo.use()
    def setu(name, val):
        if name in prog: prog[name].value = val
    cols = [hexc(c) for c in a.colors.split(',')]
    for n, c in zip(['cPrimary', 'cSecondary', 'cTertiary', 'cInk', 'cBackground'], cols): setu(n, c)
    setu('_res', (W, H)); setu('iResolution', (W, H)); setu('iIntensity', a.intensity)
    setu('iDim', a.dim); setu('iDensity', a.density); setu('_stretch', 1.0 if a.stretch else 0.0)
    if a.image:
        im = Image.open(a.image).convert('RGBA')
        tex = ctx.texture(im.size, 4, im.tobytes()); tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        tex.use(0); setu('image_tex', 0); setu('_imgsize', im.size); setu('iImageSize', im.size)
    else:
        setu('_imgsize', (1, 1))
        if 'image_tex' in prog:
            bg = cols[4]
            tex = ctx.texture((1, 1), 4, bytes(int(x * 255) for x in bg)); tex.use(0); setu('image_tex', 0)
    outs = []
    for f in range(a.frames):
        setu('iTime', a.time + f * a.dt)
        fbo.clear(0, 0, 0, 1); vao.render(moderngl.TRIANGLE_STRIP)
        img = Image.frombytes('RGBA', (W, H), fbo.read(components=4)).transpose(Image.FLIP_TOP_BOTTOM).convert('RGB')
        outs.append(img)
    if len(outs) == 1:
        outs[0].save(a.out)
    else:
        sheet = Image.new('RGB', (W * len(outs), H))
        for i, o in enumerate(outs): sheet.paste(o, (W * i, 0))
        sheet.save(a.out)
    print('ok', a.out)

if __name__ == '__main__':
    main()
