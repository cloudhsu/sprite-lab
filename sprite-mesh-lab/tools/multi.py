"""One slash from three whole pictures of the same direction. Each picture is cut on its own (figure.py); exactly one is shown at any moment, and the
change of picture is a plain change: no blending. Pelvis, back, feet and blade follow one track through all three pictures, so that what is left of a
jump at the change comes from the pictures themselves.
usage: python multi.py <run folder with rigs/ layers/ motion.json> <out-dir> [SE,E,...] [--smooth <dir>]
       python multi.py <run folder> - --smooth <dir> --motion attempts/A07-first-measure/motion.json      only the pictures in between, of another setting"""
import argparse
import hashlib
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import pose_source as ps
from figure import Figure
from render import COMPOSITES, DIRECTIONS, EXPO, FPS, N, SMOOTH, SS, TOTAL, V, body_box, compact, half

deg = math.degrees


def pchip(keys):
    """smooth curve through [(t, v)] that never swings past a key"""
    x, y = (np.array([k[0] for k in keys], float), np.array([k[1] for k in keys], float))
    if len(x) == 1:
        return lambda t: float(y[0])
    h, d = (np.diff(x), np.diff(y) / np.diff(x))
    m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = (2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1])
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])

    def f(t):
        t = min(max(t, x[0]), x[-1])
        i = min(int(np.searchsorted(x, t, 'right')) - 1, len(x) - 2)
        u = (t - x[i]) / h[i]
        return float(y[i] * (1 + 2 * u) * (1 - u) ** 2 + h[i] * m[i] * u * (1 - u) ** 2 + y[i + 1] * u * u * (3 - 2 * u) + h[i] * m[i + 1] * u * u * (u - 1))
    return f


def height(d):
    """top of the hair to the sole in the standing frame of the Pose Lab, enlarged pixels"""
    a = np.asarray(ps.picture(d, 'F01'))[..., 3] > 127
    y = np.where(a.any(1))[0]
    return float(y[-1] - y[0] + 1) * 4


class Slash:
    """motion.json, one direction: plant (which foot stays), hold {picture: [from, to]} when a picture stands as drawn, W blade direction on the screen over the whole
    time, arm: U, F for each stretch, and its own W where the blade swings towards or away from the viewer, extra {name: keys} added to the body (lean, head, hx, hy, y1, y2, sx, sy), change [ms, ms, ms],
    join: per change what the two pictures differ in {hx, hy, lean, head}; each takes over half of it while it approaches or leaves the change (join.py)"""
    ORDER = (2, 0, 1, 2)      # recovery picture, ready, slash, recovery

    def __init__(s, run, d, motion='motion.json'):
        s.d, s.K = (d, json.load(open(f'{run}/{motion}', encoding='utf-8'))[d])
        s.fig = [Figure(json.load(open(f'{run}/rigs/{d}-{i}.json', encoding='utf-8')), f'{run}/layers/{d}-{i}') for i in (1, 2, 3)]
        p = 'leg%d' % s.K['plant']
        toe = lambda i: s.fig[i].J[p]['toe']
        more = s.K.get('shift', {})
        s.shift = [toe(2) - toe(i) + V(*more.get(str(i + 1), (0, 0))) for i in range(3)]
        s.change = s.K['change']
        J = [f.J for f in s.fig]
        own = []
        for i in range(3):
            up = J[i]['NECK'] - J[i]['HIP']
            v = [*(J[i]['HIP'] + s.shift[i]), deg(math.atan2(up[0], -up[1]))]
            for l in ('leg1', 'leg2'):
                v += [*(J[i][l]['ankle'] + s.shift[i])]
            own.append(v)
        s.own = own
        t = s.K['hold']      # moments when a picture stands as it was drawn
        when = [(t[0][0], 2), (t[0][1], 2), (t[1][0], 0), (t[1][1], 0), (t[2][0], 1), (t[2][1], 1), (t[3][0], 2), (t[3][1], 2)]
        s.body = [pchip([(a, own[i][k]) for a, i in when]) for k in range(7)]
        s.arm = [{k: pchip(v[k] if k in v else s.K['W']) for k in 'UFW'} for v in s.K['arm']]
        s.W = lambda t: s.arm[s.segment(t)]['W'](t)
        s.extra = {k: pchip(v) for k, v in s.K.get('extra', {}).items()}
        s.rest = [{k: deg(v) for k, v in f.rest.items()} for f in s.fig]

    def segment(s, t):
        return sum(t >= c for c in s.change)

    def pose(s, t, seg=None):
        g = s.segment(t) if seg is None else seg
        i = s.ORDER[g]
        own, b = (s.own[i], [f(t) for f in s.body])
        P = dict(hx=b[0] - own[0], hy=b[1] - own[1], lean=b[2] - own[2], x1=b[3] - own[3], y1=b[4] - own[4], x2=b[5] - own[5], y2=b[6] - own[6])
        for n in s.K.get('loose', []):      # a foot that stands somewhere else in every picture and is not led across
            P[f'x{n}'] = P[f'y{n}'] = 0.0
        for k, f in s.extra.items():
            P[k] = P.get(k, 0) + f(t)
        h = s.K['hold']
        for c, side in ((g - 1, -1), (g, 1)):      # after the change behind us, before the change ahead
            if 0 <= c < 3 and 'join' in s.K:
                t0, t1 = ((s.change[c], h[c + 1][0]) if side < 0 else (h[c][1], s.change[c]))
                u = min(1, max(0, (t - t0) / (t1 - t0)))
                u = u * u * (3 - 2 * u)
                u = (1 - u if side < 0 else u) * side / 2
                for k, v in s.K['join'][c].items():
                    P[k] = P.get(k, 0) + v * u
        b0 = [f(max(0, t - 55)) for f in s.body]
        P['sx'] = P.get('sx', 0) + max(-26, min(26, (b0[0] - b[0]) * .5 - (b0[2] - b[2]) * 1.5))
        wrap = lambda a: (a + 180) % 360 - 180
        P['U'], P['F'], P['W'] = (wrap(s.arm[g]['U'](t) - s.rest[i]['U']), wrap(s.arm[g]['F'](t) - s.rest[i]['F']), wrap(s.arm[g]['W'](t) - s.rest[i]['W']))
        return i, P

    def speed(s, t, e=4):
        return abs(s.W(t + e) - s.W(t - e)) / (2 * e)

    def peak(s, c):
        """moment of the nearest local maximum of the blade's turning speed, looking 60 ms either way"""
        ts = np.arange(max(5, c - 60), min(TOTAL - 5, c + 60) + 1)
        return float(ts[int(np.argmax([s.speed(x) for x in ts]))])

    def place(s):
        """one scale for the direction, the standing figure as tall as in the Layer Lab, the feet of the first picture on the same spot"""
        f1, f2 = (np.asarray(Image.open(f'{COMPOSITES}/{s.d}/{q}.png').convert('RGBA'))[..., 3] for q in ('F01', 'F02'))
        top, sole = (np.where((f1 > 127).any(1))[0][0], np.where((f2 > 127).any(1))[0][-1])
        H = sole - top
        xs = np.where((f2[sole - int(H * .1):sole + 1] > 127).any(0))[0]
        k = float(H / height(s.d))
        fig = s.fig[2]
        im = fig.draw({'body': fig.net['body'][0] + fig.at['body']}, (1700, 1700), 1.0, V(0, 0), ['body'])[..., 3]
        x0, y0, x1, y1 = body_box(im)
        fx = np.where((im[y1 - int(height(s.d) * .1):y1 + 1] > 127).any(0))[0]
        s.scale, s.origin = (k, V((xs[0] + xs[-1]) / 2 - (fx[0] + fx[-1]) / 2 * k, sole - y1 * k))
        return s

    def draw(s, t, seg=None):
        i, P = s.pose(t, seg)
        f = s.fig[i]
        o = f.pose(P)
        org = s.origin + s.shift[i] * s.scale
        order = s.K.get('order', {}).get(str(i + 1), f.spec['order'])
        im = f.draw(o, (N * SS, N * SS), s.scale * SS, org * SS, order)
        a = im[..., 3:] / 255
        p = np.concatenate([im[..., :3] * a, im[..., 3:]], -1).reshape(N, SS, N, SS, 4).mean((1, 3))
        p[..., :3] /= np.maximum(p[..., 3:] / 255, .0001)
        j = {k: [round(float(q), 2) for q in np.asarray(v) * s.scale + org] for k, v in f.last.items()}
        return p.round().clip(0, 255).astype(np.uint8), j, i + 1


def between(a):
    run_dir, d, motion, smooth_dir = a
    s = Slash(run_dir, d, motion).place()
    os.makedirs(f'{smooth_dir}/{d}', exist_ok=True)
    for k in range(SMOOTH):
        Image.fromarray(s.draw(k * 1000 / FPS)[0]).save(f'{smooth_dir}/{d}/{k:02d}.png')
    return d, motion


def run(a):
    run_dir, out, d, smooth_dir = a
    s = Slash(run_dir, d).place()
    os.makedirs(f'{out}/frames/{d}', exist_ok=True)
    os.makedirs(f'{out}/previews', exist_ok=True)
    peaks = [s.peak(c) for c in s.change]
    rec = dict(direction=d, canvas=[N, N], total_ms=TOTAL, scale=round(s.scale, 5), pictures=[f.spec['source'] for f in s.fig], shift_of_each_picture_4x_px=[[round(float(v), 1) for v in q] for q in s.shift],
               change_ms=s.change, blade_speed_peak_ms=peaks, exposures=[], smooth=[])
    first = None
    for q, ms, t in EXPO:
        im, j, i = first if q == 'F08' else s.draw(t)
        first = first or (im, j, i)
        p = f'{out}/frames/{d}/{q}.png'
        Image.fromarray(im).save(p, optimize=True)
        rec['exposures'].append(dict(id=q, duration_ms=ms, at_ms=t, picture=i, file=f'{q}.png', sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), joints=j))
    small = []
    for k in range(SMOOTH):
        t = k * 1000 / FPS
        im, j, i = s.draw(t)
        rec['smooth'].append(dict(i=k, at_ms=round(t, 2), picture=i, joints=j))
        small.append(half(im))
        if smooth_dir:
            os.makedirs(f'{smooth_dir}/{d}', exist_ok=True)
            Image.fromarray(im).save(f'{smooth_dir}/{d}/{k:02d}.png')
    small.append(half(first[0]))
    ms = [round((i + 1) * 1000 / FPS) - round(i * 1000 / FPS) for i in range(SMOOTH)] + [420]
    small[0].save(f'{out}/previews/{d}.png', save_all=True, append_images=small[1:], duration=ms, loop=0, disposal=1, blend=0, optimize=True)
    with open(f'{out}/frames/{d}/sequence.json', 'w', encoding='utf-8', newline='\n') as f:
        f.write(compact(rec))
    return d, round(s.scale, 4), s.change, peaks


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('run')
    p.add_argument('out')
    p.add_argument('directions', nargs='?')
    p.add_argument('--smooth')
    p.add_argument('--motion', default='motion.json')
    a = p.parse_args()
    ds = a.directions.split(',') if a.directions else [d for d in DIRECTIONS if os.path.exists(f'{a.run}/rigs/{d}-1.json')]
    job, args = (run, [(a.run, a.out, d, a.smooth) for d in ds]) if a.out != '-' else (between, [(a.run, d, a.motion, a.smooth) for d in ds])
    with Pool(min(4, len(ds))) as pool:
        for r in pool.imap_unordered(job, args):
            print(*r, flush=True)


if __name__ == '__main__':
    main()
