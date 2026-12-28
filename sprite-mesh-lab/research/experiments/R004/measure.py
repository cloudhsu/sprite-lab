"""What happens at the change of picture, and how the eight exposures compare with the other three versions.
At every change the picture before and the picture after are both drawn for the same moment; what differs then is the jump that the eye gets.
usage: python measure.py <out.json>"""
import importlib.util
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

RUN4 = os.path.dirname(os.path.abspath(__file__))
LAB_ = os.path.abspath(os.path.join(RUN4, '..', '..', '..'))
sys.path.insert(0, os.path.join(LAB_, 'tools'))
import pose_source as ps
from check import rims, slits
from multi import Slash, height
from render import COMPOSITES, DIRECTIONS, N, SS

q_ = importlib.util.spec_from_file_location('head_of_R003', os.path.join(RUN4, '..', 'R003', 'measure.py'))      # the same measure of the head as in R003
R3 = importlib.util.module_from_spec(q_)
q_.loader.exec_module(R3)
grey, head, match = R3.grey, R3.head, R3.match

NAMES = ('收招換準備', '準備換主斬', '主斬換收招')
LIMIT = dict(head_move_percent_of_height=2.0, head_size_percent=4.0)


def centre(im):
    """middle of the hair as a mean place, finer than one pixel"""
    a = np.asarray(im).astype(np.float32)
    x, y = head(im)
    r = 90 * a.shape[0] / 1254
    p = a[..., :3]
    m = (a[..., 3] > 200) & (p.min(2) > 150) & (p.max(2) - p.min(2) < 34)
    yy, xx = np.where(m)
    k = np.hypot(xx - x, yy - y) < r
    return np.array([xx[k].mean(), yy[k].mean()])


def without_arm(s, t, seg):
    i, P = s.pose(t, seg)
    f = s.fig[i]
    o = f.pose(P)
    org = s.origin + s.shift[i] * s.scale
    im = f.draw(o, (N * SS, N * SS), s.scale * SS, org * SS, [k for k in f.spec['order'] if k in ('body', 'leg2')])
    a = im[..., 3:] / 255
    p = np.concatenate([im[..., :3] * a, im[..., 3:]], -1).reshape(N, SS, N, SS, 4).mean((1, 3))
    p[..., :3] /= np.maximum(p[..., 3:] / 255, .0001)
    return p.round().clip(0, 255).astype(np.uint8), {k: np.asarray(v) * s.scale + org for k, v in f.last.items()}


def versions(d):
    """the eight exposures of each version, each with its own body height in its own pixels"""
    rd = lambda p: Image.open(p).convert('RGBA')
    q = [f'F{i:02d}' for i in range(1, 9)]
    lay = [rd(f'{COMPOSITES}/{d}/{k}.png') for k in q]
    one = [rd(f'{LAB_}/research/experiments/R002/frames/{d}/{k}.png') for k in q]
    mine = [rd(f'{RUN4}/frames/{d}/{k}.png') for k in q]
    pose = [ps.picture(d, k).convert('RGBA') for k in q]
    return dict(layer_R051=lay, mesh_R002=one, pose_8_pictures=pose, mesh_R004=mine)


def one(d):
    s = Slash(RUN4, d).place()
    H = height(d) * s.scale
    pc = lambda v: round(float(np.hypot(*v)) / H * 100, 2)
    out = dict(body_height_px=round(H, 1), changes={})
    for g, (c, n) in enumerate(zip(s.change, NAMES)):
        (a, ja), (b, jb) = (without_arm(s, c, g), without_arm(s, c, g + 1))
        ca, cb = (centre(a), centre(b))
        k = [round(v) for v in ca], [round(v) for v in cb]
        like, size, turn = match(grey(a)[0], k[0], grey(b)[0], k[1], round(H * .13))
        r = dict(at_ms=c, blade_speed_peak_ms=s.peak(c), head_move=pc(cb - ca), head_size_percent=round((size - 1) * 100, 1), head_turn_degrees=turn, head_likeness=round(like, 3))
        for name, q in (('shoulder', 'S'), ('hand', 'W'), ('blade_tip', 'TIP'), ('foot1', 'FOOT1'), ('foot2', 'FOOT2')):
            r[name + '_move'] = pc(jb[q] - ja[q])
        r['jumps'] = bool(r['head_move'] > LIMIT['head_move_percent_of_height'] or abs(r['head_size_percent']) > LIMIT['head_size_percent'])
        out['changes'][n] = r
    out['neighbours'] = {}
    for name, v in versions(d).items():
        h = H if name != 'pose_8_pictures' else ps.tall(d)
        c = [centre(i) for i in v]
        m = [float(np.hypot(*(q - p))) / h * 100 for p, q in zip(c[:-1], c[1:])]
        a = [np.asarray(i) for i in v]
        out['neighbours'][name] = dict(largest_head_move=round(max(m), 2), between=f'F{m.index(max(m)) + 1:02d}-F{m.index(max(m)) + 2:02d}', head_moves=[round(q, 2) for q in m])
        if name != 'pose_8_pictures':      # another size of picture, so pixel counts would not compare
            sl = [slits(i) for i in a]
            out['neighbours'][name].update(slits=sum(map(len, sl)), slit_pixels=sum(map(sum, sl)), purple_rim_pixels=sum(map(rims, a)))
    m = [json.load(open(f'{RUN4}/layers/{d}-{i}/layers.json'))for i in (1, 2, 3)]
    out['filled_share_of_each_picture'] = [round(sum(v['filled_pixels'] for v in q['layers'].values()) / sum(v['pixels'] for v in q['layers'].values()), 4) for q in m]
    out['rest_recompose_share_off'] = [q['rest_recompose']['share'] for q in m]
    out['parts_of_each_picture'] = [len(q['layers']) for q in m]
    seq = json.load(open(f'{RUN4}/frames/{d}/sequence.json'))
    G = lambda j, p, q: float(np.hypot(*np.array(j[p]) - np.array(j[q])))
    out['lengths_px'] = {str(i): {k: [round(f([G(x['joints'], *q) for x in seq['smooth'] + seq['exposures'] if x['picture'] == i]), 2) for f in (min, max)] for k, q in dict(upper_arm=('S', 'E'), forearm=('E', 'W'), sword=('G', 'TIP')).items()} for i in (1, 2, 3)}
    out['first_is_last'] = seq['exposures'][0]['sha256'] == seq['exposures'][-1]['sha256']
    return d, out


if __name__ == '__main__':
    with Pool(4) as p:
        r = dict(p.map(one, DIRECTIONS, chunksize=1))
    J = [(d, n) for d in DIRECTIONS for n in NAMES if r[d]['changes'][n]['jumps']]
    r = dict(schema_version=1, limits=LIMIT, unit='percent of body height unless named otherwise', jumping=[f'{d} {n}' for d, n in J], directions=r)
    with open(sys.argv[1], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
        f.write('\n')
    for d in DIRECTIONS:
        v = r['directions'][d]
        for n in NAMES:
            c = v['changes'][n]
            print(d, n, *(c[k] for k in ('head_move', 'head_size_percent', 'head_turn_degrees', 'head_likeness', 'shoulder_move', 'hand_move', 'blade_tip_move', 'foot1_move', 'foot2_move')), 'JUMP' if c['jumps'] else '')
        print(d, {k: (q['largest_head_move'], q['between'], q.get('slits'), q.get('purple_rim_pixels')) for k, q in v['neighbours'].items()}, v['filled_share_of_each_picture'], v['parts_of_each_picture'], v['first_is_last'])
