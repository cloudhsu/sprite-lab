"""How much of the face the sword arm hides round the change to the main slash, for several settings of the motion. Added after the contract: no limit of its own.
Face: skin-coloured pixels near the hair, drawn without the arm; hidden: those that look different once the arm is drawn.
usage: python measure_face.py <out.json> SE,E <motion file> [<motion file> ...]"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

RUN4 = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [RUN4, os.path.abspath(os.path.join(RUN4, '..', '..', '..', 'tools'))]
from measure import Slash, centre, height, without_arm

TIMES = [333, 350, 367, 383, 397, 399, 416, 433, 450]


def one(a):
    d, motion = a
    s = Slash(RUN4, d, motion).place()
    out = []
    for t in TIMES:
        b, _ = without_arm(s, t, s.segment(t))
        f = s.draw(t)[0].astype(int)
        q = b.astype(int)
        x, y = centre(b)
        yy, xx = np.mgrid[0:q.shape[0], 0:q.shape[1]]
        skin = (q[..., 3] > 200) & (q[..., 0] > 190) & (q[..., 0] - q[..., 2] > 40) & (np.hypot(xx - x, yy - y) < .13 * height(d) * s.scale)
        out.append(round(float((skin & (np.abs(f - q)[..., :3].max(2) > 40)).sum() / max(1, skin.sum())) * 100))
    return d, motion, out


if __name__ == '__main__':
    jobs = [(d, m) for d in sys.argv[2].split(',') for m in sys.argv[3:]]
    with Pool(4) as p:
        r = p.map(one, jobs)
    with open(sys.argv[1], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(schema_version=1, unit='percent of the face hidden by the sword arm', at_ms=TIMES, rows=[dict(direction=d, motion=m, hidden=v) for d, m, v in r]), f, ensure_ascii=False, indent=1)
        f.write('\n')
    for q in r:
        print(*q)
