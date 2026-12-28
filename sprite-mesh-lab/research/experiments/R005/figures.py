"""The slash of R004 (three whole pictures, its own motion.json unchanged) with the shoulder plate as a piece of its own that follows a rule. Directions and pictures without
a whole plate are left as they were in R004.
usage: python figures.py <out-dir> [SE,E,...] [--smooth <dir>]      frames/, previews/ like tools/multi.py"""
import json
import os
import sys

import numpy as np
from PIL import Image

RUN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(RUN, '..', '..', '..', 'tools')))
import multi
import plate as pl
from rig import V

R4 = os.path.abspath(os.path.join(RUN, '..', 'R004'))
RULE = dict(kind='drawn', at='arm')
Slash = multi.Slash


class Plated(Slash):

    def __init__(s, run, d, motion='motion.json', rule=RULE):
        super().__init__(run, d, motion)
        P = json.load(open(f'{RUN}/plates/plates.json', encoding='utf-8'))['pictures']
        drawn = json.load(open(f'{RUN}/drawn.json', encoding='utf-8')).get(d)
        for i, f in enumerate(s.fig, 1):
            q = P.get(f'{d}-{i}')
            if not q:
                continue
            rest = 'F01' if 'arm' in drawn['F01'] else 'F06'      # from behind the hanging arm hides the plate: north counts from its lowest drawn arm
            curve = pl.Curve(drawn, at=rule.get('at', 'collar'), rest=rest)
            if rest != 'F01':
                curve.y[:, :2] = 0      # north: the arm root lies under the plate in every frame and could not be marked well, so the plate only turns and narrows
            for name, layer in (('body', 'body'), ('upper', 'upper'), ('plate', 'over_plate')):
                a = np.asarray(Image.open(f'{RUN}/plates/{d}-{i}/{name}.png')).astype(np.float32).copy()
                a[..., :3] *= a[..., 3:] / 255
                f.im[layer], f.at[layer] = (a, V(*q['layers'][name]['at']))
            if 'over_plate' not in f.order:
                f.spec['order'] = f.order = [*f.order, 'over_plate']
            m = dict(drawn[q['frame']], base=pl.wrap(drawn[q['frame']]['arm'] - drawn[rest]['arm']))
            pl.give(f, rule, m, curve, 'over_plate')


def main():
    multi.Slash = Plated
    sys.argv = [sys.argv[0], R4, *sys.argv[1:]]
    multi.main()


if __name__ == '__main__':
    main()
