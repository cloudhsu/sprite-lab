"""Still test: the one picture of R002 gets the arm angle of each drawn frame, and the plate of every rule is compared with the plate the Pose Lab drew.
Both are counted as change from the standing picture, so that two slightly different standing pictures do not matter.
usage: python exam.py      writes exam.json"""
import json
import math
import os
import sys

import numpy as np

RUN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(RUN, '..', '..', '..', 'tools')))
sys.path.insert(0, RUN)
import drawn as dr
import plate as pl
from rig import V, rot
from render import compact

RULES = {'P0 硬片繞手臂 35%': dict(kind='stiff', share=.35), 'P1a 硬片繞領口 35%': dict(kind='collar', share=.35), 'P1b 硬片繞領口 60%': dict(kind='collar', share=.6), 'P1c 硬片繞領口 100%': dict(kind='collar', share=1.0),
         'P2a 軟彎 75%': dict(kind='bend', share=.75), 'P2b 軟彎 100%': dict(kind='bend', share=1.0), 'P4a 照畫好的走，從領口算': dict(kind='drawn', at='collar'), 'P4b 照畫好的走，蓋在手臂根部': dict(kind='drawn', at='arm')}
LIMIT = dict(place=3.0, turn=20.0, size=(0.8, 1.25))
wrap = pl.wrap


def world(d, D, M):
    """the standing picture of R002 with its body still; only the arm turns"""
    m = {k: V(*v) if k in 'NBSEc' else v for k, v in M[d]['one'].items()}
    p = dr.plate(d, 'one', M[d]['one'])
    ys, xs = np.where(p)
    pts = np.stack([xs, ys], 1).astype(float)[::7]
    c, n, L, W = dr.shape(p, M[d]['one'])
    r = D[d]['one']
    return pts, dict(S=m['S'], S1=m['S'], body=lambda q: np.atleast_2d(q), lean=0.0, middle=c, opens=n, length=L, width=W, back=r['lean'], height=r['height_4x_px'])


def look(q, w, n):
    """middle, length and width of the placed plate, along its own turned axis"""
    a = math.radians(n)
    u, e = (V(math.cos(a), math.sin(a)), V(-math.sin(a), math.cos(a)))
    s = lambda v: float(np.percentile(q @ v, 99) - np.percentile(q @ v, 1))
    return q.mean(0), s(u), s(e)


def main():
    D = json.load(open(f'{RUN}/drawn.json', encoding='utf-8'))
    M = json.load(open(f'{RUN}/marks/marks.json', encoding='utf-8'))
    out, total = ({}, {k: dict(passed=0, cells=0, place=[], root=[], turn=[], length=[], width=[]) for k in RULES})
    for d in 'SE E NE S'.split():
        pts, w = world(d, D, M)
        rim = np.array(M[d]['one']['rim'], float)
        base = D[d]['F01']
        out[d] = {}
        for f, v in D[d].items():
            if f in ('one', 'F01', 'F08') or 'arm' not in v or 'hidden' in v:
                continue
            arm = wrap(v['arm'] - base['arm'])
            goal = dict(root=np.array(v['from_arm_root_percent']) - base['from_arm_root_percent'], shift=np.array(v['from_collar_percent']) - base['from_collar_percent'], turn=wrap(v['opens'] - base['opens']), length=v['length'] / base['length'], width=v['width'] / base['width'])
            row = {}
            for name, rule in RULES.items():
                w['arm'] = arm
                w['curve'] = pl.Curve(D[d], leave=(f,), at=rule.get('at', 'collar'))
                q, z = (pl.place(rule, pts, w), pl.place(rule, rim, w))
                e = z[1] - z[0]
                n = math.degrees(math.atan2(e[0], -e[1]))
                c, L, W = look(q, w, n)
                shift = rot(-math.radians(w['back'])) @ (c - pts.mean(0)) / w['height'] * 100
                r = dict(place=float(np.linalg.norm(shift - goal['shift'])), root=float(np.linalg.norm(shift - goal['root'])), turn=abs(wrap(n - w['opens'] - goal['turn'])), length=L / w['length'] / goal['length'], width=W / w['width'] / goal['width'])
                ok = r['place'] <= LIMIT['place'] and r['turn'] <= LIMIT['turn'] and all(LIMIT['size'][0] <= r[k] <= LIMIT['size'][1] for k in ('length', 'width'))
                row[name] = {**{k: round(x, 2) for k, x in r.items()}, 'fits': ok}
                t = total[name]
                t['cells'] += 1
                t['passed'] += ok
                t['near_root'] = t.get('near_root', 0) + (r['root'] <= LIMIT['place'] and r['turn'] <= LIMIT['turn'] and all(LIMIT['size'][0] <= r[k] <= LIMIT['size'][1] for k in ('length', 'width')))
                for k, x in r.items():
                    t[k].append(x)
            out[d][f] = dict(arm_turned=round(arm, 1), drawn=dict(shift=[round(float(x), 2) for x in goal['shift']], turn=round(goal['turn'], 1), length=round(goal['length'], 2), width=round(goal['width'], 2)), rules=row)
    T = {k: dict(fits=t['passed'], fits_from_arm_root=t['near_root'], of=t['cells'], place_mean=round(float(np.mean(t['place'])), 2), place_worst=round(max(t['place']), 2), from_arm_root_mean=round(float(np.mean(t['root'])), 2), from_arm_root_worst=round(max(t['root']), 2), turn_mean=round(float(np.mean(t['turn'])), 1), turn_worst=round(max(t['turn']), 1), length_mean=round(float(np.mean(t['length'])), 2), width_mean=round(float(np.mean(t['width'])), 2)) for k, t in total.items()}
    json_out = dict(limits=LIMIT, note='P4考某一格時，那一格不在它的曲線裡。from_arm_root是另外加的量法：畫好的圖裡肩頭自己會往上往領口移，R002的人偶不會，所以同一塊肩甲也從手臂根部量一次', totals=T, cells=out)
    with open(f'{RUN}/exam.json', 'w', encoding='utf-8', newline='\n') as h:
        h.write(compact(json_out))
    for k, v in T.items():
        print(k, v)
    for d, fs in out.items():
        for f, v in fs.items():
            print(d, f, v['arm_turned'], v['drawn'], {k[:3]: (x['place'], x['turn'], x['length'], x['width'], x['fits']) for k, x in v['rules'].items()})


if __name__ == '__main__':
    main()
