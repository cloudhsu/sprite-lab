"""Makes the two pictures at every change meet: head on the same spot and turned alike, both hands on one point.
Each picture gives way by half (or by `meet`), on its way to the change and back to its drawn pose afterwards; sizes are never touched.
An arm turns no further than arm_limit from the angle set by hand, so where the pictures differ too much a rest of the jump stays.
usage: python join.py <run folder> [SE,E,...]      motion-set.json (set by hand) -> motion.json"""
import importlib.util
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from multi import Slash, V, deg
from render import DIRECTIONS

wrap = lambda a: (a + 180) % 360 - 180


def solve(a):
    run, d = a
    q = importlib.util.spec_from_file_location('m4', f'{run}/measure.py')
    M = importlib.util.module_from_spec(q)
    q.loader.exec_module(M)
    s = Slash(run, d, 'motion-set.json').place()
    H = M.height(d) * s.scale
    J = s.K['join'] = [dict(hx=0.0, hy=0.0, lean=0.0, head=0.0) for _ in range(3)]

    def see(c, g):
        (a, ja), (b, jb) = (M.without_arm(s, c, g), M.without_arm(s, c, g + 1))
        return a, b, M.centre(a), M.centre(b), ja, jb
    for g, c in enumerate(s.change):
        a, b, ca, cb, *_ = see(c, g)
        turn = M.match(M.grey(a)[0], [round(v) for v in ca], M.grey(b)[0], [round(v) for v in cb], round(H * .13))[2]
        for _ in range(4):
            J[g]['head'] = turn - J[g]['lean']      # leaning turns the head too
            f = lambda: (lambda w: w[3] - w[2])(see(c, g))
            e = f()
            if np.hypot(*e) < .0015 * H:
                break
            D = []
            for k, h in (('lean', 2.0), ('hy', 12.0)):
                J[g][k] += h
                J[g]['head'] = turn - J[g]['lean']
                D.append((f() - e) / h)
                J[g][k] -= h
            x = np.linalg.solve(np.array(D).T, -e)
            J[g]['lean'] = float(np.clip(J[g]['lean'] + x[0], -14, 14))
            J[g]['hy'] = float(np.clip(J[g]['hy'] + x[1], -70, 70))
            J[g]['head'] = turn - J[g]['lean']
    hands = []
    for g, c in enumerate(s.change):
        i, k = (s.ORDER[g], s.ORDER[g + 1])
        *_, ja, jb = see(c, g)
        L = [(s.fig[q].len['upper'] * s.scale, s.fig[q].len['fore'] * s.scale) for q in (i, k)]
        share = s.K.get('meet', [.5, .5, .5])[g]      # where the hands meet: 0 the hand of the picture before, 1 of the picture after
        T = ja['W'] * (1 - share) + jb['W'] * share
        for _ in range(40):
            for (u, f), j in zip(L, (ja, jb)):
                v = T - j['S']
                n = np.hypot(*v) + 1e-9
                T = j['S'] + v / n * min(max(n, abs(u - f) * 1.05), (u + f) * .985)
        for q, j, (u, f), seg, end in ((i, ja, L[0], g, -1), (k, jb, L[1], g + 1, 0)):
            v = T - j['S']
            n = min(max(np.hypot(*v), abs(u - f) * 1.001), (u + f) * .9995)
            base = math.atan2(v[1], v[0])
            bend = math.acos(np.clip((u * u + n * n - f * f) / (2 * u * n), -1, 1))
            e0, w0 = (j['E'] - j['S'], j['W'] - j['E'])
            side = 1 if e0[0] * w0[1] - e0[1] * w0[0] < 0 else -1
            U = base + side * bend
            E = j['S'] + V(math.cos(U), math.sin(U)) * u
            F = math.atan2(*(T - E)[::-1])
            for name, val in (('U', deg(U)), ('F', deg(F))):
                key = s.K['arm'][seg][name][end]
                assert key[0] == c, (d, seg, name, key)
                lim = s.K.get('arm_limit', {}).get(f'{q + 1}@{g + 1}', s.K.get('arm_limit', {}).get(str(q + 1), [40, 50]))['UF'.index(name)]
                key[1] = round(key[1] + min(lim, max(-lim, wrap(val - key[1]))), 1)
        hands.append([round(float(np.hypot(*(jb['W'] - ja['W']))) / H * 100, 1)])
    s.K['join'] = [{k: round(v, 2) for k, v in q.items()} for q in J]
    return d, s.K, hands


if __name__ == '__main__':
    run = os.path.abspath(sys.argv[1])
    ds = sys.argv[2].split(',') if len(sys.argv) > 2 else DIRECTIONS
    p = f'{run}/motion.json'
    m = json.load(open(p if os.path.exists(p) else f'{run}/motion-set.json', encoding='utf-8'))
    with Pool(4) as pool:
        for d, K, h in pool.imap_unordered(solve, [(run, d) for d in ds]):
            m[d] = K
            print(d, K['join'], [(v['U'][0], v['U'][-1], v['F'][0], v['F'][-1]) for v in K['arm']], h, flush=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(m, f, ensure_ascii=False)
