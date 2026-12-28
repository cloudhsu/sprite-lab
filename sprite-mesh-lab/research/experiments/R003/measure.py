"""How alike the three pictures of one direction are: size and turn of the head against the ready picture (best match of the hair and face), and the sole line.
usage: python measure.py <out.json>"""
import json
import os
import sys

import numpy as np
from PIL import Image

RUN3 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(RUN3, '..', '..', '..', 'tools')))
import pose_source as ps
from imgops import gauss

SEL = json.load(open(os.path.join(RUN3, 'selection.json'), encoding='utf-8'))


def grey(im):
    a = np.asarray(im).astype(np.float32)
    k = np.clip((a[..., 3:] - 60) / 140, 0, 1)
    return (a[..., :3] * k + 128 * (1 - k)).mean(2), k[..., 0]


def head(im):
    """centre of the hair and a box round the head"""
    a = np.asarray(im).astype(np.float32)
    p = a[..., :3]
    m = ((a[..., 3] > 200) & (p.min(2) > 150) & (p.max(2) - p.min(2) < 34)).astype(np.float32)
    b = gauss(m, 13)
    y, x = np.unravel_index(b.argmax(), b.shape)
    return int(x), int(y)


def match(a, ca, b, cb, r):
    """best size and turn of the head of a inside b: normalised correlation inside a round window"""
    best = (-2,)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disc = (np.hypot(xx, yy) <= r).astype(np.float32)
    A = Image.fromarray(a, 'F')
    q = 16
    B = np.pad(b, r + q + 2, 'edge')[cb[1] + 2:cb[1] + 2 * (r + q) + 3, cb[0] + 2:cb[0] + 2 * (r + q) + 3]
    n = B.shape[0]
    FB, FB2 = (np.fft.rfft2(B), np.fft.rfft2(B * B))
    c = lambda F, t: np.fft.irfft2(F * np.conj(np.fft.rfft2(t, (n, n))), (n, n))[:2 * q + 1, :2 * q + 1]
    for s in np.arange(.88, 1.121, .01):
        for w in range(-20, 21, 2):
            t = np.radians(w)
            ux, uy = ((xx * np.cos(t) + yy * np.sin(t)) / s + ca[0], (-xx * np.sin(t) + yy * np.cos(t)) / s + ca[1])
            i, j = (np.clip(ux, 0, a.shape[1] - 2).astype(int), np.clip(uy, 0, a.shape[0] - 2).astype(int))
            T = a[j, i]
            T = (T - (T * disc).sum() / disc.sum()) * disc
            m, m2 = (c(FB, disc) / disc.sum(), c(FB2, disc) / disc.sum())
            v = c(FB, T) / np.sqrt((T * T).sum() * np.maximum(m2 - m * m, 1) * disc.sum())
            k = np.unravel_index(v.argmax(), v.shape)
            if v[k] > best[0]:
                best = (float(v[k]), round(float(s), 2), w)
    return best


def one(d):
    p = SEL['directions'][d]['picks']
    ims = [ps.picture(d, f) for f in p]
    g = [grey(i)[0] for i in ims]
    h = [head(i) for i in ims]
    r = round(ps.tall(d) * .13)
    out = {'picks': p, 'sole_y': [ps.sole(i) for i in ims], 'head_centre': h, 'hair_to_sole_of_F01': ps.tall(d)}
    for k, name in ((1, '主斬'), (2, '收招')):
        c, s, w = match(g[0], h[0], g[k], h[k], r)
        out[name + '_head_against_準備'] = {'size': s, 'turn_degrees': w, 'likeness': round(c, 3)}
    return d, out


if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(4) as p:
        r = dict(p.map(one, SEL['directions']))
    with open(sys.argv[1], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
        f.write('\n')
    for d, v in r.items():
        print(d, v['sole_y'], [v[k] for k in v if 'against' in k])
