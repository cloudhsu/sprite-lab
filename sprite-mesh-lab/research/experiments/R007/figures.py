"""Who covers whom at the shoulder: the slash of R005 (three pictures, its motion and its plate rule unchanged) with another order of the layers.
  O0  as in R005: the plate lies on top of everything
  O1  body, upper arm, plate, sword, forearm: a raised forearm, hand and sword cover the plate, the plate covers the root of the upper arm
  O2  like O1, but where the elbow points at the viewer the upper arm covers the plate as well (arm.json: from which angle, taken from the drawn frames)
  O3  like O1, but the upper arm covers the plate at the arm angles where the drawn frames show it that way (arm.json: upper_arm_on_top)
  O4  like O1; in the ready picture of the east the small piece that is drawn there shows while the forearm is up, the lent whole plate while it is not.
      The change falls where the forearm covers most of the plate
East, ready picture: only a small piece of the plate shows there, so a whole one is lent by the recovery picture of the same direction and lies under the forearm.
usage: python figures.py <out-dir> [SE,E,...] [--smooth <dir>] [--rule O4]      frames/, previews/ like tools/multi.py"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

RUN = os.path.dirname(os.path.abspath(__file__))
R5 = os.path.abspath(os.path.join(RUN, '..', 'R005'))
sys.path[:0] = [os.path.abspath(os.path.join(RUN, '..', '..', '..', 'tools')), R5]
import importlib.util

import multi
import plate as pl
from rig import V

_s = importlib.util.spec_from_file_location('r5_figures', f'{R5}/figures.py')
r5 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(r5)
R4 = r5.R4
read = lambda p: json.load(open(p, encoding='utf-8'))
LENT = {'E': (1, 3, 'F04', 'F07')}      # direction: picture that lacks a plate, picture that lends its own, and their frames
ORDER = {'plate': ['body', 'upper', 'over_plate', 'sword', 'fore'], 'upper': ['body', 'over_plate', 'upper', 'sword', 'fore']}      # who is on top of whom at the arm root


def layer(p):
    a = np.asarray(Image.open(p)).astype(np.float32).copy()
    a[..., :3] *= a[..., 3:] / 255
    return a


class Ordered(r5.Plated):
    rule_name = 'O4'

    def __init__(s, run, d, motion='motion.json', order=None):
        super().__init__(run, d, motion)
        s.name = order or s.rule_name
        a = read(f'{RUN}/arm.json')
        e = a['elbow_at_the_viewer_deg'].get(d)
        s.range = {'O2': e and [e[0] - e[1], e[0] + e[1]], 'O3': a['upper_arm_on_top']['range_deg'].get(d)}.get(s.name)
        if d in LENT and s.name != 'O0':
            i, j, fi, fj = LENT[d]
            f, g = (s.fig[i - 1], s.fig[j - 1])
            drawn = read(f'{R5}/drawn.json')[d]
            mv = f.J['S'] - g.J['S']      # both arm roots on one point
            f.im['over_plate'], f.at['over_plate'] = (g.im['over_plate'], g.at['over_plate'] + mv)
            marks = dict(drawn[fj])
            marks['middle'] = [marks['middle'][0] + mv[0], marks['middle'][1] + mv[1]]
            curve = pl.Curve(drawn, at='arm')
            arm = lambda q: pl.wrap(math.degrees(math.atan2(*(q.J['E'] - q.J['S'])[::-1])) - drawn['F01']['arm'])
            then, now = (arm(g), arm(f))
            f.net['over_plate'] = pl.net(f.im['over_plate'])
            first = multi.Figure.pose      # without the rule that R005 put on this figure

            def pose(P, lag=None, f=f):
                o = first(f, P, lag)
                w = pl.world(f, P, marks, curve)
                w['base'] = then
                w['arm'] = P.get('U', 0.0) + now - then
                o['over_plate'] = pl.place(dict(kind='drawn', at='arm'), f.net['over_plate'][0] + f.at['over_plate'], w)
                return o
            own = (layer(f'{R4}/layers/{d}-{i}/over_plate.png'), V(*read(f'{R4}/layers/{d}-{i}/layers.json')['layers']['over_plate']['at']))
            whole = (f.im['over_plate'], f.at['over_plate'], f.net['over_plate'])
            piece = (*own, pl.net(own[0]))
            up = read(f'{RUN}/arm.json')['forearm_up_deg'][d]

            def either(P, lag=None, f=f):
                a = pl.wrap(math.degrees(f.rest['F']) + P.get('F', 0.0))
                mine = s.name == 'O4' and a < up
                f.im['over_plate'], f.at['over_plate'], f.net['over_plate'] = piece if mine else whole
                if not mine:
                    return pose(P, lag)
                o = first(f, P, lag)
                o['over_plate'] = pl.place(dict(kind='stiff', share=.35), piece[2][0] + piece[1], pl.world(f, P, marks, curve))      # as this picture had it in R005
                return o
            f.pose = either
            if 'over_plate' not in f.order:
                f.order = [*f.order, 'over_plate']

    def stack(s, t, seg=None):
        """order of the layers at one moment"""
        i, P = s.pose(t, seg)
        f = s.fig[i]
        if s.name == 'O0' or 'over_plate' not in f.im:
            return None
        a = pl.wrap(math.degrees(f.rest['U']) + P['U'])
        k = 'upper' if s.range and (a - s.range[0]) % 360 < s.range[1] - s.range[0] else 'plate'
        return [q for q in ORDER[k] if q in f.im]

    def draw(s, t, seg=None):
        i, _ = s.pose(t, seg)
        o = s.stack(t, seg)
        if o:
            s.K.setdefault('order', {})[str(i + 1)] = o
        return super().draw(t, seg)


def main():
    if '--rule' in sys.argv:
        k = sys.argv.index('--rule')
        Ordered.rule_name = sys.argv[k + 1]
        del sys.argv[k:k + 2]
    multi.Slash = Ordered
    sys.argv = [sys.argv[0], R4, *sys.argv[1:]]
    multi.main()


if __name__ == '__main__':
    main()
