"""What the plate does in the finished motion: at every change of picture the same moment is computed from the picture before and the picture after, and the two plates are
compared (place, direction of the open edge, length); and how far the plate moves against the arm root from one 1/30 s to the next. R004 against R005.
usage: python measure.py      writes measurements.json"""
import json
import math
import os
import sys

import numpy as np

RUN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(RUN, '..', '..', '..', 'tools')))
sys.path.insert(0, RUN)
import drawn as dr
import figures as fg
import plate as pl
from rig import V, rot
from render import FPS, SMOOTH, compact

RULES = {'R004': dict(kind='stiff', share=.35), 'R005': fg.RULE}
NAMES = ('收招換準備', '準備換主斬', '主斬換收招')


def main():
    drawn = json.load(open(f'{RUN}/drawn.json', encoding='utf-8'))
    marks = json.load(open(f'{RUN}/marks/marks.json', encoding='utf-8'))
    plates = json.load(open(f'{RUN}/plates/plates.json', encoding='utf-8'))['pictures']
    out = {'unit': '占站姿身高的百分比；角度為度', 'changes': {}, 'steps': {}}
    for d in ('SE', 'E', 'NE', 'N', 'S'):
        rest = 'F01' if 'arm' in drawn[d]['F01'] else 'F06'
        s = fg.Slash(fg.R4, d)
        H = drawn[d]['F03' if d != 'E' else 'F05']['height_4x_px']
        P, F = ({}, {})
        for i in (1, 2, 3):
            k = plates.get(f'{d}-{i}')
            if k:
                f = k['frame']
                ys, xs = np.where(dr.plate(d, f, marks[d][f]))
                P[i] = (np.stack([xs, ys], 1).astype(float)[::9], np.array(marks[d][f]['rim'], float), dict(drawn[d][f], base=pl.wrap(drawn[d][f]['arm'] - drawn[d][rest]['arm'])))

        def look(t, seg, rule):
            i, pose = s.pose(t, seg)
            if i + 1 not in P:
                return None
            f = s.fig[i]
            f.pose(pose)
            pts, rim, m = P[i + 1]
            c = pl.Curve(drawn[d], rest=rest, at=rule.get('at', 'collar'))
            if rest != 'F01':
                c.y[:, :2] = 0
            w = pl.world(f, pose, m, c)
            q, z = (pl.place(rule, pts, w), pl.place(rule, rim, w))
            e = z[1] - z[0]
            n = math.degrees(math.atan2(e[0], -e[1]))
            u = V(math.cos(math.radians(n)), math.sin(math.radians(n)))
            L = float(np.percentile(q @ u, 99) - np.percentile(q @ u, 1))
            return (q.mean(0) + s.shift[i]) / H * 100, n, L / H * 100, (q.mean(0) - f.last['S']) / H * 100
        out['changes'][d] = {}
        for c, name in enumerate(NAMES):
            r = {}
            for k, rule in RULES.items():
                a, b = (look(s.change[c], c, rule), look(s.change[c], c + 1, rule))
                if a and b:
                    r[k] = dict(place=round(float(np.linalg.norm(a[0] - b[0])), 2), against_arm_root=round(float(np.linalg.norm(a[3] - b[3])), 2), turn=round(abs(pl.wrap(a[1] - b[1])), 1), length_percent=round(100 * abs(b[2] / a[2] - 1), 1))
            out['changes'][d][name] = r or '其中一張沒有整片肩甲'
        for k, rule in RULES.items():
            v, last = ([], None)
            for j in range(SMOOTH):
                x = look(j * 1000 / FPS, None, rule)
                g = s.segment(j * 1000 / FPS)
                if x and last and last[1] == g:
                    v.append((float(np.linalg.norm(x[3] - last[0][3])), abs(pl.wrap(x[1] - last[0][1]))))
                last = (x, g) if x else None
            out['steps'].setdefault(d, {})[k] = dict(largest_slide_on_the_shoulder=round(max(q[0] for q in v), 2), largest_turn=round(max(q[1] for q in v), 1))
    rows = [(d, n, r) for d, v in out['changes'].items() for n, r in v.items() if isinstance(r, dict)]
    out['mean_over_changes'] = {k: {q: round(float(np.mean([r[k][q] for _, _, r in rows])), 2) for q in ('place', 'against_arm_root', 'turn', 'length_percent')} for k in RULES}
    out['number_of_changes'] = len(rows)
    with open(f'{RUN}/measurements.json', 'w', encoding='utf-8', newline='\n') as h:
        h.write(compact(out))
    print(out['number_of_changes'], out['mean_over_changes'])
    for r in rows:
        print(*r)
    print(out['steps'])


if __name__ == '__main__':
    main()
