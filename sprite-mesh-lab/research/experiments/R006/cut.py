"""Cuts all the drawn pictures (F08 is F01 again) with tools/split.py: joints from marks/joints.json and R004, the plate as R005 found it, exceptions from marks/cuts.json.
Cloth that the arm covers is taken from the drawn pictures before and after, whose body is bent into this pose; only what the arm covers there too is coloured from beside it.
usage: python cut.py [SE-F01,E-F02,...] [--first]      --first: without the neighbours, needed once before they can lend anything. writes layers/<direction>-<frame>/ with rig.json, layers.json and a mask of what was filled in for every part"""
import json
import os
import shutil
import sys
import tempfile
from multiprocessing import Pool

RUN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RUN, '..', 'R005'))
sys.path.insert(0, os.path.abspath(os.path.join(RUN, '..', '..', '..', 'tools')))
import drawn as dr
import gaps
import numpy as np
import pose_source as ps
import split
from cut import ROOT, big

FRONT = ('body', 'upper', 'plate', 'sword', 'fore')      # drawn that way: a raised forearm and hand cover the plate
BEHIND = ('upper', 'sword', 'fore', 'body')
read = lambda p: json.load(open(p, encoding='utf-8'))
LIST = [f'{d}-F0{i}' for d in 'SE E NE N NW W SW S'.split() for i in range(1, 8)]


NEXT = dict(F01=('F02', 'F07'), F02=('F03', 'F01', 'F04'), F03=('F02', 'F04', 'F05'), F04=('F05', 'F03', 'F06'), F05=('F06', 'F04', 'F03'), F06=('F05', 'F04', 'F07'), F07=('F06', 'F01', 'F05'))


def lent(d, f, shape, layers):
    s = gaps.Direction(RUN, d, layers)
    out = []
    for g in NEXT[f]:
        if not s.has(g):
            continue
        fig, _, o = s.pose(g, f, 1.0)
        if 'body' not in fig.im:
            continue
        size = (shape[1], shape[0])
        im = fig.draw(o, size, 1.0, np.zeros(2), ['body'])
        keep = fig.im['body']
        m = np.asarray(split.Image.open(s.mask(g))).astype(np.float32)
        fig.im['body'] = np.dstack([np.zeros_like(keep[..., :3]), m])
        un = fig.draw(o, size, 1.0, np.zeros(2), ['body'])[..., 3] / 255
        fig.im['body'] = keep
        out.append((im, un))
    return out


def job(a):
    k, first, layers = a
    d, f = k.split('-')
    J = gaps.joints(RUN, d)[f]
    o = read(f'{RUN}/marks/cuts.json').get(k, {})
    m = read(f'{RUN}/../R005/marks/marks.json').get(d, {}).get(f, {})
    x4 = big(os.path.join(ROOT, ps.path(d, f)))
    p = dr.plate(d, f, m) if 'c' in m and not o.get('no_plate') else None
    if 'plate' in o:      # only a piece of the plate shows beside the forearm, which has the same grey: outlined by hand
        im = split.Image.new('L', x4.shape[1::-1], 0)
        split.ImageDraw.Draw(im).polygon([tuple(q) for q in o['plate']], fill=1)
        p = (np.asarray(im) > 0) & (x4[..., 3] > 200)
    order = tuple(o.get('order', BEHIND if d in ('NW', 'W', 'SW') else FRONT))
    _, got, meta = split.build(x4, J, f'{RUN}/layers/{k}', p, order, o, ps.path(d, f), () if first or order[-1] == 'body' else lent(d, f, x4.shape[:2], layers))
    order = [('over_plate' if q == 'plate' else q) for q in order if q != 'plate' or p is not None]
    order = [q for q in order if q in got]
    near = read(f'{RUN}/../R004/rigs/{d}-1.json')
    rig = dict(direction=d, frame=f, source=ps.path(d, f), order=order, hem=near['hem'], free=J.get('free', []), joints={a: b for a, b in J.items() if a != 'free'},
               layers={q: {'with': 'plate'} if q == 'over_plate' else {} for q in order})
    if near.get('leg_depth'):
        rig['leg_depth'] = 1
    json.dump(rig, open(f'{RUN}/layers/{k}/rig.json', 'w', encoding='utf-8', newline='\n'), indent=1)
    return k, meta['rest_recompose']['share']


if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if q != '--first']
    ks = a[0].split(',') if a else LIST
    with tempfile.TemporaryDirectory() as t:      # the neighbours lend from the state before this run
        if os.path.exists(f'{RUN}/layers'):
            shutil.copytree(f'{RUN}/layers', f'{t}/layers')
        with Pool(min(4, len(ks))) as pool:
            for r in pool.imap_unordered(job, [(k, '--first' in sys.argv, f'{t}/layers') for k in ks]):
                print(*r, flush=True)
