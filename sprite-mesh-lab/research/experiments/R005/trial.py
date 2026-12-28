"""The slash of R002, one direction, with every rule for the plate: same motion, same picture, only the plate changes.
usage: python trial.py <direction> <out-dir> [rule names, comma separated]      writes <out-dir>/<rule>/<00..22>.png and sheet.png"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

RUN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(RUN, '..', '..', '..', 'tools')))
sys.path.insert(0, RUN)
import plate as pl
import render
import rig

R2 = os.path.join(RUN, '..', 'R002')
RULES = {'P0': dict(kind='stiff', share=.35), 'P1': dict(kind='collar', share=.6), 'P2': dict(kind='bend', share=1.0), 'P3': dict(kind='bend', share=1.0, over=1), 'P4a': dict(kind='drawn', at='collar'), 'P4b': dict(kind='drawn', at='arm')}


def figure(d, rule):
    keys = json.load(open(f'{R2}/motion.json', encoding='utf-8'))
    R = rig.load(R2, d, keys)
    drawn = json.load(open(f'{RUN}/drawn.json', encoding='utf-8'))[d]
    place = render.place(R, keys[d], d, render.COMPOSITES)
    return pl.give(R, rule, drawn['one'], pl.Curve(drawn, at=rule.get('at', 'collar'))), keys[d], place


def one(a):
    d, name, out = a
    R, K, place = figure(d, RULES[name])
    os.makedirs(f'{out}/{name}', exist_ok=True)
    order = rig.order_at
    if RULES[name].get('over'):      # arm over the head: the upper arm lies on the plate
        def order(K, spec, t):
            o = list(rig_order(K, spec, t))
            u = abs(rig.track(K['keys'], t).get('U', 0) - np.degrees(R.rest['U'])) % 360
            if min(u, 360 - u) > 110:
                o.remove('plate')
                o.insert(o.index('upper'), 'plate')
            return o
        rig_order = rig.order_at
    render.rig.order_at, keep = (order, rig.order_at)
    for i in range(render.SMOOTH):
        Image.fromarray(render.frame(R, K, i * 1000 / render.FPS, place)[0]).save(f'{out}/{name}/{i:02d}.png')
    render.rig.order_at = keep
    return name


def main():
    d, out = sys.argv[1:3]
    names = sys.argv[3].split(',') if len(sys.argv) > 3 else list(RULES)
    with Pool(4) as p:
        for n in p.imap_unordered(one, [(d, n, out) for n in names]):
            print(n, flush=True)


if __name__ == '__main__':
    main()
