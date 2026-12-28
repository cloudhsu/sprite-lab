"""The shoulder plate as the Pose Lab drew it: 8 whole pictures for each direction, read only. marks/marks.json holds what was set by hand on enlarged views
(ends of the edge under which the sleeve comes out, a point of the collar and of the belt, arm root and elbow); the plate itself is found by its colour.
usage: python drawn.py      writes drawn.json and drawn/<direction>.png"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

RUN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(RUN, '..', '..', '..', 'tools')))
import pose_source as ps
from cut import ROOT, big
from imgops import dilate, erode, label

R2 = os.path.join(RUN, '..', 'R002', 'rigs')
V = lambda *a: np.array(a, float)
deg = math.degrees
wrap = lambda a: (a + 180) % 360 - 180


def source(d, f):
    return json.load(open(f'{R2}/{d}.json', encoding='utf-8'))['source'] if f == 'one' else ps.path(d, f)


def tall(d, f):
    """hair top to sole of the standing figure this picture belongs to, enlarged pixels"""
    if f != 'one':
        return ps.tall(d) * 4
    a = np.asarray(Image.open(os.path.join(ROOT, source(d, f))).convert('RGBA')).astype(int)
    p = a[..., :3]
    hair = (a[..., 3] > 200) & (p.min(2) > 150) & (p.max(2) - p.min(2) < 34)
    return 4 * (int(np.where((a[..., 3] > 127).any(1))[0][-1]) - int(np.where(hair.sum(1) > 6)[0][0]))


def plate(d, f, m):
    """mask of the plate: light, slightly purple pixels joined to the middle, with their dark lines inside"""
    a = big(os.path.join(ROOT, source(d, f)))
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lit = (a[..., 3] > 200) & (a[..., :3].max(2) > 92) & (r >= g - 2) & (b - g > -2) & (np.abs(r - b) < 34)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    c = m['c']
    near = np.hypot(xx - c[0], yy - c[1]) < m.get('r', 92)
    lit = lit & near
    if 'cut' in m:      # the collar trim runs into the plate here: a hand-set outline keeps it out
        z = Image.new('L', (a.shape[1], a.shape[0]), 0)
        ImageDraw.Draw(z).polygon([tuple(q) for q in m['cut']], fill=1)
        lit &= np.asarray(z) == 0
    lit = erode(dilate(lit, 5), 5)      # the lines inside the plate are thinner than its outline
    core = erode(lit, m.get('neck', 8))      # collar, guard and hair touch it by narrow bridges only
    lb, _ = label(core)
    k = np.bincount(lb[(np.hypot(xx - c[0], yy - c[1]) < 25) & (lb > 0)])
    p = lb == int(k.argmax())
    for _ in range(m.get('grow', m.get('neck', 8) + 3)):
        p = dilate(p, 1) & lit
    q = dilate(p, 2)
    # fill what is closed in
    out, _ = label(~q)
    return ~(out == out[0, 0]) & near


def shape(p, m):
    """middle, direction the open edge looks (degrees, y down), length that way and across"""
    A, C = (V(*q) for q in m['rim'])
    e = (C - A) / np.linalg.norm(C - A)
    n = V(-e[1], e[0])
    ys, xs = np.where(p)
    q = np.stack([xs, ys], 1).astype(float)
    c = q.mean(0)
    spread = lambda v: float(np.percentile(q @ v, 99) - np.percentile(q @ v, 1))
    return c, deg(math.atan2(n[1], n[0])), spread(n), spread(e)


def main():
    M = json.load(open(f'{RUN}/marks/marks.json', encoding='utf-8'))
    os.makedirs(f'{RUN}/drawn', exist_ok=True)
    out = {}
    for d, fs in M.items():
        T, row = ([], {})
        for f in ['one'] + ps.FRAMES:
            m = fs.get(f)
            if not m or 'rim' not in m:
                if m:
                    row[f] = {'hidden': m['hidden']}
                continue
            p = plate(d, f, m)
            c, n, L, W = shape(p, m)
            N, B, S, E = (V(*m[k]) for k in 'NBSE')
            back = deg(math.atan2((B - N)[1], (B - N)[0])) - 90      # lean of the body, 0 upright
            h = tall(d, f)
            t = -math.radians(back)
            q = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]) @ (c - N) / h * 100
            z = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]) @ (c - S) / h * 100
            row[f] = {'middle': [round(float(v), 1) for v in c], 'from_collar_percent': [round(float(v), 2) for v in q], 'from_arm_root_percent': [round(float(v), 2) for v in z], 'opens': round(wrap(n - back), 1), 'length': round(L / h * 100, 2), 'width': round(W / h * 100, 2),
                      'arm': round(wrap(deg(math.atan2(*(E - S)[::-1])) - back), 1), 'lean': round(back, 1), 'height_4x_px': h, 'pixels': int(p.sum()), **{k: m[k] for k in ('hidden', 'foreshortened') if k in m}}
            a = big(os.path.join(ROOT, source(d, f)))
            k = a[..., 3:] / 255
            v = 205 * (1 - k) + a[..., :3] * k
            ring = dilate(p, 2) & ~erode(p, 1)
            v[ring] = (230, 60, 40)
            x, y = int(c[0]), int(c[1])
            g = Image.fromarray(v.clip(0, 255).astype(np.uint8)).crop((x - 130, y - 130, x + 130, y + 130))
            w = ImageDraw.Draw(g)
            o = V(x - 130, y - 130)
            for u, col in ((n, (230, 60, 40)), (deg(math.atan2(*(E - S)[::-1])), (30, 90, 220))):
                a_ = c - o if col[0] > 200 else S - o
                w.line([tuple(a_), tuple(a_ + 70 * V(math.cos(math.radians(u)), math.sin(math.radians(u))))], fill=col, width=4)
            for z in m['rim']:
                z = V(*z) - o
                w.ellipse([z[0] - 5, z[1] - 5, z[0] + 5, z[1] + 5], fill=(250, 200, 40))
            w.text((6, 4), f, fill=(160, 20, 20))
            T.append(g)
        s = Image.new('RGB', (260 * 5, 260 * 2), (205, 205, 205))
        for i, g in enumerate(T):
            s.paste(g, (i % 5 * 260, i // 5 * 260))
        s.save(f'{RUN}/drawn/{d}.png', optimize=True)
        out[d] = row
        print(d, *(f"{f}: arm {v['arm']} opens {v['opens']} at {v['from_collar_percent']} L {v['length']} W {v['width']}" for f, v in row.items() if 'arm' in v), sep='\n  ')
    from render import compact
    with open(f'{RUN}/drawn.json', 'w', encoding='utf-8', newline='\n') as h:
        h.write(compact(out))


if __name__ == '__main__':
    main()
