"""How much of the whole figure changes at a change of picture, against an ordinary step of 1/30 s inside one picture.
Share of the pixels of both figures together whose colour differs by more than 40 of 255. Added after the contract was frozen: it has no limit of its own.
usage: python measure_picture.py <out.json> [motion file]"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

RUN4 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(RUN4, '..', '..', '..', 'tools')))
from multi import DIRECTIONS, FPS, SMOOTH, Slash

NAMES = ('收招換準備', '準備換主斬', '主斬換收招')


def share(a, b):
    f = lambda q: q[..., :3].astype(float) * (q[..., 3:] / 255) + 200 * (1 - q[..., 3:] / 255)
    d = np.abs(f(a) - f(b)).max(2) > 40
    return round(float((d.sum()) / ((a[..., 3] > 60) | (b[..., 3] > 60)).sum()) * 100, 1)


def one(a):
    d, motion = a
    s = Slash(RUN4, d, motion).place()
    v = [s.draw(k * 1000 / FPS)[::2] for k in range(SMOOTH)]
    steps = {}
    for k in range(SMOOTH - 1):
        if v[k][1] == v[k + 1][1]:
            steps.setdefault('inside_one_picture', []).append(share(v[k][0], v[k + 1][0]))
        else:
            steps.setdefault('over_a_change', []).append(share(v[k][0], v[k + 1][0]))
    same = {n: share(s.draw(c, g)[0], s.draw(c, g + 1)[0]) for g, (c, n) in enumerate(zip(s.change, NAMES))}
    return d, dict(both_pictures_at_the_same_moment=same, step_of_33_ms_inside_one_picture=dict(largest=max(steps['inside_one_picture']), all=steps['inside_one_picture']), step_of_33_ms_over_a_change=steps['over_a_change'])


if __name__ == '__main__':
    motion = sys.argv[2] if len(sys.argv) > 2 else 'motion.json'
    with Pool(4) as p:
        r = dict(p.map(one, [(d, motion) for d in DIRECTIONS], chunksize=1))
    with open(sys.argv[1], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(schema_version=1, unit='percent of the pixels of both figures', motion=motion, directions=r), f, ensure_ascii=False, indent=1)
        f.write('\n')
    for d, v in r.items():
        print(d, v['both_pictures_at_the_same_moment'], 'inside', v['step_of_33_ms_inside_one_picture']['largest'], 'over', v['step_of_33_ms_over_a_change'])
