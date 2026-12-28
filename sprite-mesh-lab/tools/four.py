"""The same slash in four versions on one canvas and at one body height: Layer Lab R051, one picture cut (R002), the Pose Lab's own eight whole pictures,
three pictures cut (R004). Everything is a saved picture; the Pose pictures get one size and one place per direction and are otherwise played as they are.
usage: python four.py <run folder>      writes comparison.png and comparison/<direction>.png into the run"""
import functools
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pose_source as ps
from render import COMPOSITES

LAB = os.path.dirname(HERE)
KINDS = ('layer', 'one', 'pose', 'three')
LABEL = dict(layer='Layer R051', one='一張圖剪開 R002', pose='Pose 原本 8 格', three='三張圖剪開 R004')
ORDER = 'SE E NE N NW W SW S'.split()
N = 1254
BG = (203, 207, 202, 255)


def saved(kind, d, i):
    p = {'layer': f'{COMPOSITES}/{d}', 'one': f'{LAB}/research/experiments/R002/frames/{d}', 'three': f'{LAB}/research/experiments/R004/frames/{d}'}[kind]
    return Image.open(f'{p}/F{i:02d}.png').convert('RGBA')


def standing(im):
    """height of the figure without the sword: top of the hair to the sole, and the middle of the feet"""
    a = np.asarray(im)[..., 3] > 127
    ys = np.where(a.any(1))[0]
    h = ys[-1] - ys[0]
    xs = np.where(a[ys[-1] - int(h * .1):ys[-1] + 1].any(0))[0]
    return ys[0], ys[-1], (xs[0] + xs[-1]) / 2


@functools.lru_cache(None)
def pose_place(d):
    """one scale and one shift for all eight Pose pictures, from the standing figure F01 of both labs"""
    t0, s0, x0 = standing(ps.picture(d, 'F01'))
    t1, s1, x1 = standing(saved('layer', d, 1))
    k = (s1 - t1) / (s0 - t0)
    return k, x1 - x0 * k, s1 - s0 * k


@functools.lru_cache(64)
def picture(kind, d, i):
    """exposure i (1 to 8) as a 1254 canvas"""
    if kind != 'pose':
        return saved(kind, d, i)
    k, dx, dy = pose_place(d)
    im = ps.picture(d, f'F{i:02d}').convert('RGBa')
    return im.transform((N, N), Image.AFFINE, (1 / k, 0, -dx / k, 0, 1 / k, -dy / k), Image.BICUBIC).convert('RGBA')


def cell(kind, d, i, w, h, box=(97, 130, 1157, 1137)):
    c = Image.new('RGBA', (N, N), BG)
    c.alpha_composite(picture(kind, d, i))
    return c.crop(box).resize((w, h), Image.LANCZOS).convert('RGB')


def rows(d, w, h):
    out = Image.new('RGB', (8 * w, 4 * h + 3), (150, 156, 152))
    for r, k in enumerate(KINDS):
        for f in range(8):
            out.paste(cell(k, d, f + 1, w, h), (f * w, r * (h + 1)))
    return out


def main():
    run = sys.argv[1]
    os.makedirs(f'{run}/comparison', exist_ok=True)
    out = Image.new('RGB', (1600, 767 * 8), (90, 96, 92))
    for i, d in enumerate(ORDER):
        rows(d, 320, 304).save(f'{run}/comparison/{d}.png', optimize=True)
        out.paste(rows(d, 200, 190), (0, i * 767))
    out.save(f'{run}/comparison.png', optimize=True)


if __name__ == '__main__':
    main()
