"""How evenly the slash runs, from the marked and computed joints: the Pose Lab's 8 pictures simply played, R005 (three pictures, parts turning) and this run.
Every 1/30 s: how far the blade turns, how far the fist and the head go (percent of the standing height). Also how much of the parts is filled in, not drawn.
usage: python measure.py <folder that tools/gaps.py wrote>      writes measurements.json"""
import json
import math
import os
import sys

import numpy as np

RUN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(RUN, '..', '..', '..', 'tools')))
import gaps
import pose_source as ps
from four import ORDER, pose_place
from render import compact

read = lambda p: json.load(open(p, encoding='utf-8'))
MS = [90, 90, 140, 65, 65, 95, 110, 90]


def held(d, J):
    """the 8 pictures with their own times, looked at every 1/30 s"""
    end = np.cumsum(MS)
    return [J[f'F{int(np.searchsorted(end, k * 1000 / 30, "right")) + 1:02d}'] for k in range(23)]


def look(js, H):
    """js: 23 dicts with G, TIP, HEAD on one canvas"""
    V = lambda q: np.array(q, float)
    a = [math.degrees(math.atan2(*(V(q['TIP']) - V(q['G']))[::-1])) for q in js]
    turn = [abs((b - c + 180) % 360 - 180) for b, c in zip(a[1:], a)]
    fist, head = ([float(np.hypot(*(V(b[k]) - V(c[k]))) / H * 100) for b, c in zip(js[1:], js)] for k in ('G', 'HEAD'))
    return dict(blade_largest_step_deg=round(max(turn), 1), blade_standing_still=sum(t < .5 for t in turn), fist_largest_step=round(max(fist), 1), head_largest_step=round(max(head), 1))


def main():
    made = sys.argv[1]
    out = {'unit': '度；占站姿身高的百分比', 'how': '每1/30秒看一次，共23格、22步。Pose的8張和中間格用同一份關節標記，R005用它自己算出來的關節', 'directions': {}, 'gaps': {}}
    rows = []
    for d in ORDER:
        s = gaps.Direction(RUN, d)
        k, dx, dy = pose_place(d)
        put = lambda J: {q: [J[q][0] * k / 4 + dx, J[q][1] * k / 4 + dy] for q in ('G', 'TIP', 'HEAD')}
        H = ps.tall(d) * k
        J = {f: put(v) for f, v in s.J.items()}
        T = read(f'{made}/{d}/ticks.json')
        mine = [J[t['drawn']] if 'drawn' in t else J[t['held']] if 'held' in t else t['joints'] for t in T]
        five = [q['joints'] for q in read(f'{RUN}/../R005/frames/{d}/sequence.json')['smooth']]
        r = dict(pose_8_pictures=look(held(d, J), H), R005_three_pictures=look(five, H), R006=look(mine, H))
        out['directions'][d] = r
        out['gaps'][d] = {f'{a}-{b}': ('停著原圖：' + s.plan[f'{a}-{b}']['why'] if s.plan.get(f'{a}-{b}', {}).get('hold') else '補' + str(len(t)) + '格') for a, b, t in gaps.GAPS}
        rows.append((d, r))
    n = sum(v.startswith('停') for g in out['gaps'].values() for v in g.values())
    made_ = sum('made_from' in t for d in ORDER for t in read(f'{made}/{d}/ticks.json'))
    out['count'] = dict(gaps=56, held=n, filled=56 - n, pictures_drawn_a_direction=11, pictures_made=made_, pictures_made_if_no_gap_were_held=96)
    share = []
    for q in sorted(k for k in os.listdir(f'{RUN}/layers') if '-' in k):
        L = read(f'{RUN}/layers/{q}/layers.json')['layers']
        share.append((sum(v['filled_pixels'] for v in L.values()) / sum(v['pixels'] for v in L.values()), q))
    out['filled_in_share_of_the_parts'] = dict(mean=round(float(np.mean([a for a, _ in share])), 3), most=[round(max(share)[0], 3), max(share)[1]], note='多半一直被手和劍蓋著，手移開才露出來')
    m = lambda k, q: round(float(np.mean([r[k][q] for _, r in rows])), 1)
    out['mean'] = {k: {q: m(k, q) for q in rows[0][1][k]} for k in rows[0][1]}
    with open(f'{RUN}/measurements.json', 'w', encoding='utf-8', newline='\n') as h:
        h.write(compact(out))
    print(compact(out))


main()
