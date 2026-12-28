"""Where the elbow points at the viewer: on the drawn frames the upper arm looks shorter than six tenths of its longest there.
And, seen on the drawings, in which frames the upper arm lies over the plate instead of coming out from under it (set by hand below).
usage: python arm.py      writes arm.json"""
import json
import math
import os
import sys

import numpy as np

RUN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(RUN, '..', '..', '..', 'tools')))
import gaps
from render import compact

R6 = os.path.join(RUN, '..', 'R006')
out = {'upper_arm_on_screen': {}, 'elbow_at_the_viewer_deg': {}}
for d in ('SE', 'E', 'NE', 'N', 'S'):
    J = gaps.joints(R6, d)
    v = {f: np.array(J[f]['E'], float) - J[f]['S'] for f in gaps.FRAMES[:7]}
    top = max(np.hypot(*q) for q in v.values())
    t = {f: [round(math.degrees(math.atan2(q[1], q[0])), 1), round(float(np.hypot(*q) / top), 2)] for f, q in v.items()}
    out['upper_arm_on_screen'][d] = t
    near = [a for a, r in t.values() if r < .6]
    far = [a for a, r in t.values() if r >= .6]
    if near:      # half way to the nearest frame where the arm looks long enough
        a = near[0] if len(near) == 1 else float(np.degrees(np.angle(np.exp(1j * np.radians(near)).mean())))
        w = min(abs((a - b + 180) % 360 - 180) for b in far) / 2
        out['elbow_at_the_viewer_deg'][d] = [round(a, 1), round(max(w, max(abs((a - b + 180) % 360 - 180) for b in near)), 1)]
ON_TOP = {'SE': [], 'E': ['F03', 'F04'], 'NE': [], 'N': [], 'S': []}      # looked at frame by frame
rng = {}
for d, fs in ON_TOP.items():
    if fs:
        t = {f: a % 360 for f, (a, _) in out['upper_arm_on_screen'][d].items()}
        lo, hi = (min(t[f] for f in fs), max(t[f] for f in fs))
        rng[d] = [round((lo + max(v for v in t.values() if v < lo)) / 2, 1), round((hi + min([v for v in t.values() if v > hi] or [min(t.values()) + 360])) / 2, 1)]      # half way to the next frame on either side
out['upper_arm_on_top'] = {'frames': ON_TOP, 'range_deg': rng}
J = gaps.joints(R6, 'E')
fa = lambda f: math.degrees(math.atan2(J[f]['W'][1] - J[f]['E'][1], J[f]['W'][0] - J[f]['E'][0]))
out['forearm_up_deg'] = {'E': round((fa('F02') + fa('F04')) / 2, 1)}      # half way between the frame that shows most of the plate and the one that shows a piece
out['note'] = '[畫面上的角度, 跟最長那格的比]；0度朝右，90度朝下。手肘朝鏡頭的範圍是[中心, 半寬]，到隔壁那格的一半'
open(f'{RUN}/arm.json', 'w', encoding='utf-8', newline='\n').write(compact(out))
print(compact(out))
