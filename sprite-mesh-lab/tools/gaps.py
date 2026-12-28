"""The Pose Lab's own eight pictures of a slash, untouched, with pictures made in between (R006). Every made picture comes from one drawn picture, the nearer one, cut into parts whose
joints go a third of the way (half in a gap of one) towards the joints of the next drawn picture. Nothing is posed by hand and no two pictures are mixed.
usage: python gaps.py <run folder> <out folder> [SE,E,...]      writes <out>/<direction>/00.png ... 22.png (1254 canvas) and ticks.json
       --every also makes the pictures of gaps that plan.json holds; --keep puts the made pictures, previews and ticks.json into the run as well"""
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
from four import ORDER, picture, pose_place
from plate import net
from render import FPS, N, SS, V, compact, half
from rig import rot

RUNS = os.path.join(os.path.dirname(HERE), 'research', 'experiments')
SHOWN = {'F01': (0, 1), 'F02': (4,), 'F03': (7, 8), 'F04': (10,), 'F05': (12,), 'F06': (15,), 'F07': (18,), 'F08': (21, 22)}      # ticks of 1/30 s
FRAMES = list(SHOWN)
GAPS = [(a, b, tuple(range(SHOWN[a][-1] + 1, SHOWN[b][0]))) for a, b in zip(FRAMES, FRAMES[1:])]
deg, rad = math.degrees, math.radians
wrap = lambda a: (a + 180) % 360 - 180
ang = lambda v: deg(math.atan2(v[1], v[0]))
CUT = {d: {'F03': 1, 'F05': 2, 'F07': 3} for d in ORDER}      # pictures that R004 cut by hand
CUT['E'] = {'F04': 1, 'F05': 2, 'F07': 3}
CUT['N'] = {'F03': 1, 'F06': 2, 'F07': 3}


def read(p):
    return json.load(open(p, encoding='utf-8'))


def joints(run, d):
    """joints of all eight pictures of one direction; F08 is the same picture as F01"""
    own = read(f'{run}/marks/joints.json')[d]
    J = {f: read(f'{RUNS}/R004/rigs/{d}-{i}.json')['joints'] for f, i in CUT[d].items()}
    J.update(own)
    J['F08'] = J['F01']
    return J


class Direction:

    def __init__(s, run, d, layers=None):
        s.run, s.d, s.J = (run, d, joints(run, d))
        s.layers = layers or f'{run}/layers'
        s.plan = read(f'{run}/plan.json').get(d, {}) if os.path.exists(f'{run}/plan.json') else {}
        s.plates = read(f'{RUNS}/R005/drawn.json').get(d, {})
        s.fig = {}

    def has(s, f):
        return f in CUT[s.d] or os.path.exists(f"{s.layers}/{s.d}-{'F01' if f == 'F08' else f}/layers.json")

    def figure(s, f):
        f = 'F01' if f == 'F08' else f
        if f not in s.fig:
            own = f'{s.layers}/{s.d}-{f}'
            if os.path.exists(own + '/layers.json'):
                spec = read(own + '/rig.json')
                folder = own
            else:      # cut by hand in R004, with the plate of R005
                i = CUT[s.d][f]
                spec, folder = (read(f'{RUNS}/R004/rigs/{s.d}-{i}.json'), f'{RUNS}/R004/layers/{s.d}-{i}')
            k = 'over_plate'
            if s.J[f] is not spec['joints']:
                spec['joints'] = {q: v for q, v in s.J[f].items() if q != 'free'}
            g = s.fig[f] = Figure(spec, folder)
            if not folder.startswith(own):
                q = read(f'{RUNS}/R005/plates/plates.json')['pictures'].get(f'{s.d}-{i}')
                for name in ('body', 'upper', 'plate') if q else ():
                    a = np.asarray(Image.open(f'{RUNS}/R005/plates/{s.d}-{i}/{name}.png')).astype(np.float32).copy()
                    a[..., :3] *= a[..., 3:] / 255
                    z = k if name == 'plate' else name
                    g.im[z], g.at[z] = (a, V(*q['layers'][name]['at']))
                if q and k not in g.order:
                    g.order = [*g.order, k]
            g.plate = k if k in g.im else None
            if g.plate:
                g.net[k] = net(g.im[k])
        return s.fig[f]

    def mask(s, f):
        """where the body of a cut picture is filled in, not drawn"""
        f = 'F01' if f == 'F08' else f
        own = f'{s.layers}/{s.d}-{f}/body.filled.png'
        if os.path.exists(own):
            return own
        i = CUT[s.d][f]
        five = f'{RUNS}/R005/plates/{s.d}-{i}/body.filled.png'
        return five if os.path.exists(five) else f'{RUNS}/R004/layers/{s.d}-{i}/body.filled.png'

    def back(s, f):
        J = s.J[f]
        return ang(V(*J['NECK']) - V(*J['HIP'])) + 90

    def nod(s, f):
        J = s.J[f]
        return ang(V(*J['HEAD']) - V(*J['NECK'])) + 90

    def pose(s, a, b, u, legs=1.0):
        """picture a, moved by the share u towards picture b"""
        A, B, f = (s.J[a], s.J[b], s.figure(a))
        dif = lambda k: (V(*B[k]) - V(*A[k])) * u
        h = dif('HIP')
        lean = wrap(s.back(b) - s.back(a)) * u
        P = dict(hx=h[0], hy=h[1], lean=lean, head=wrap(s.nod(b) - s.nod(a)) * u - lean)
        for n in '12':
            q = (V(*B['leg' + n]['ankle']) - V(*A['leg' + n]['ankle'])) * u * legs
            P['x' + n], P['y' + n] = q
            P['r' + n] = wrap(ang(V(*B['leg' + n]['toe']) - V(*B['leg' + n]['ankle'])) - ang(V(*A['leg' + n]['toe']) - V(*A['leg' + n]['ankle']))) * u * legs
        way = s.plan.get(f'{min(a, b)}-{max(a, b)}', {}).get('way', {})
        for k, (p, q) in dict(U='SE', F='EW', W=('G', 'TIP')).items():
            t = wrap(ang(V(*B[q]) - V(*B[p])) - ang(V(*A[q]) - V(*A[p])))
            if k in way:      # the long way round, said from the earlier picture to the later one
                w = way[k] * (1 if a < b else -1)
                t += 360 * ((w > 0) - (w < 0)) * (t * w < 0)
            P[k] = t * u
        body = f.skin(P)
        at = V(*A['S']) + dif('S')
        S1 = body(V(*A['S']))[0]
        P['ax'], P['ay'] = at - S1
        # the neck goes where the drawn necks say, the head with it
        o = f.pose(P)
        if f.plate:
            pa, pb = (s.plates.get(x, {}) for x in (a, b))
            c = f.at[f.plate] + np.array(f.im[f.plate].shape[1::-1]) / 2
            p = f.net[f.plate][0] + f.at[f.plate]
            if 'middle' in pa and 'middle' in pb and 'opens' in pa and 'opens' in pb and 'foreshortened' not in pb and 'hidden' not in pa and 'hidden' not in pb:      # half a plate cannot be measured
                m = V(*pa['middle'])
                m1 = m + (V(*pb['middle']) - m) * u
                turn = wrap(pb['opens'] + pb['lean'] - pa['opens'] - pa['lean']) * u
                n = V(math.cos(rad(pa['opens'] + pa['lean'])), math.sin(rad(pa['opens'] + pa['lean'])))
                e = V(-n[1], n[0])
                L, W = (1 + (pb[k] / pa[k] - 1) * u for k in ('length', 'width'))
                q = p - m
                q = (q @ n)[:, None] * n * L + (q @ e)[:, None] * e * W
                o[f.plate] = q @ rot(rad(turn)).T + m1
            else:
                o[f.plate] = (p - V(*A['S'])) @ rot(rad(P['U']) * .35 + rad(lean) * .65).T + f.last['S']
        return f, P, o

    def made(s, a, b, u, legs=1.0, order=None):
        f, P, o = s.pose(a, b, u, legs)
        k, dx, dy = pose_place(s.d)
        k4 = k / 4
        im = f.draw(o, (N * SS, N * SS), k4 * SS, V(dx, dy) * SS, order)
        al = im[..., 3:] / 255
        p = np.concatenate([im[..., :3] * al, im[..., 3:]], -1).reshape(N, SS, N, SS, 4).mean((1, 3))
        p[..., :3] /= np.maximum(p[..., 3:] / 255, .0001)
        s.last = {q: [round(float(z), 1) for z in np.asarray(v) * k4 + V(dx, dy)] for q, v in f.last.items()}
        return Image.fromarray(p.round().clip(0, 255).astype(np.uint8))

    def source(s, a, b, i, n):
        """which drawn picture tick i of n in this gap is made from, and how far it goes"""
        g = s.plan.get(f'{a}-{b}', {})
        t = (i + 1) / (n + 1)
        use = g.get('use') or (a if s.has(a) else b)      # only in the middle of a gap of one is there a choice
        first = t < .5 or t == .5 and use == a
        return (a, b, t) if first else (b, a, 1 - t)

    def tick(s, k, every=False):
        """picture shown at tick k: (image, where it comes from)"""
        for f, ts in SHOWN.items():
            if k in ts:
                return picture('pose', s.d, int(f[2])), dict(tick=k, drawn=f)
        for a, b, ts in GAPS:
            if k in ts:
                g = s.plan.get(f'{a}-{b}', {})
                if g.get('hold') and not every:
                    f = a if g['hold'] == 'before' or ts.index(k) < len(ts) / 2 else b
                    return picture('pose', s.d, int(f[2])), dict(tick=k, held=f)
                p, q, u = s.source(a, b, ts.index(k), len(ts))
                return s.made(p, q, u, g.get('legs', 1.0), g.get('order', {}).get(p)), dict(tick=k, made_from=p, towards=q, share=round(u, 3), joints=s.last)


def job(a):
    run, out, d, every, keep = a
    s = Direction(run, d)
    os.makedirs(f'{out}/{d}', exist_ok=True)
    rec = []
    for k in range(23):
        im, r = s.tick(k, every)
        im.save(f'{out}/{d}/{k:02d}.png')
        rec.append(r)
    json.dump(rec, open(f'{out}/{d}/ticks.json', 'w'), indent=1)
    if keep:
        os.makedirs(f'{run}/made/{d}', exist_ok=True)
        os.makedirs(f'{run}/previews', exist_ok=True)
        small = []
        for r in rec:
            im = Image.open(f"{out}/{d}/{r['tick']:02d}.png").convert('RGBA')
            small.append(half(np.asarray(im)))
            if 'made_from' in r:
                q = f"{run}/made/{d}/{r['tick']:02d}.png"
                im.save(q, optimize=True)
                r['sha256'] = hashlib.sha256(open(q, 'rb').read()).hexdigest()
        ms = [round((i + 1) * 1000 / FPS) - round(i * 1000 / FPS) for i in range(23)]
        small.append(small[0])
        small[0].save(f'{run}/previews/{d}.png', save_all=True, append_images=small[1:], duration=ms + [420], loop=0, disposal=1, blend=0, optimize=True)
        with open(f'{run}/made/{d}/ticks.json', 'w', encoding='utf-8', newline='\n') as h:
            h.write(compact(dict(direction=d, canvas=[N, N], pictures_per_second=FPS, ticks=rec)))
    return d


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('run')
    p.add_argument('out')
    p.add_argument('directions', nargs='?')
    p.add_argument('--every', action='store_true', help='also make the pictures of gaps that the plan holds')
    p.add_argument('--keep', action='store_true')
    a = p.parse_args()
    ds = a.directions.split(',') if a.directions else ORDER
    with Pool(min(4, len(ds))) as pool:
        for d in pool.imap_unordered(job, [(a.run, a.out, d, a.every, a.keep) for d in ds]):
            print(d, 'done', flush=True)


if __name__ == '__main__':
    main()
