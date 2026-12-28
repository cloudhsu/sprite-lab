"""How much of the shoulder plate can be seen, every 1/30 s, against the drawn frame with the most similar arm; and how much of the plate lies on top of the
forearm, the hand or the sword, which happens in none of the drawn frames.
usage: python measure.py [O0,O1,O2]      writes measurements.json"""
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

RUN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RUN)
import figures as fg
from render import FPS, N, SMOOTH, compact
import drawn as dr
import gaps
import plate as pl
from cut import ROOT, big

R5, R6 = (os.path.join(RUN, '..', k) for k in ('R005', 'R006'))
read = lambda p: json.load(open(p, encoding='utf-8'))
wrap = lambda a: (a + 180) % 360 - 180


def drawn_share(d):
    """frame -> (upper arm, forearm on the screen, visible plate as a share of the standing one)"""
    D, J = (read(f'{R5}/drawn.json')[d], gaps.joints(R6, d))
    ang = lambda a, b: math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    full = D['F01'].get('pixels') or max(v.get('pixels') or 0 for v in D.values())
    out = {}
    for f in gaps.FRAMES[:7]:
        n = D[f].get('pixels') or 0
        cuts = read(f'{R6}/marks/cuts.json').get(f'{d}-{f}', {})
        if 'plate' in cuts:      # the piece outlined by hand, without its dark line
            im = fg.Image.new('L', (1254, 1254) if False else big(os.path.join(ROOT, gaps.ps.path(d, f))).shape[1::-1], 0)
            from PIL import ImageDraw
            ImageDraw.Draw(im).polygon([tuple(q) for q in cuts['plate']], fill=1)
            a = big(os.path.join(ROOT, gaps.ps.path(d, f)))
            n = int(((np.asarray(im) > 0) & (a[..., :3].max(2) > 92)).sum())
        out[f] = (ang(J[f]['S'], J[f]['E']), ang(J[f]['E'], J[f]['W']), n / full)
    return out


def look(a):
    d, rule = a
    s = fg.Ordered(fg.R4, d, order=rule).place()
    D = read(f'{R5}/drawn.json')[d]
    ref = drawn_share(d)
    base = 'F01' if D['F01'].get('pixels') else 'F03'
    rows, last = ([], None)
    for k in range(SMOOTH):
        t = k * 1000 / FPS
        i, P = s.pose(t)
        f = s.fig[i]
        order = s.stack(t) or s.K.get('order', {}).get(str(i + 1), f.spec['order'] if rule == 'O0' else f.order)
        if 'over_plate' not in f.im or f.im['over_plate'].shape[0] < 2:
            continue
        o = f.pose(P)
        org = s.origin + s.shift[i] * s.scale
        keep = dict(f.im)
        z = lambda ks: f.draw(o, (N, N), s.scale, org, ks)
        try:      # white plate, everything else black: what stays white is what can be seen
            for q in keep:
                c = np.zeros_like(keep[q])
                c[..., 3] = keep[q][..., 3]
                if q == 'over_plate':
                    lit = keep[q][..., :3].max(2) > 92 * .9
                    c[..., :3] = (lit * keep[q][..., 3])[..., None]
                f.im[q] = c
            both, alone = (z(order), z(['over_plate']))
            above = [q for q in ('sword', 'fore') if q in order and order.index(q) < order.index('over_plate')]
            wrong = float((z(['over_plate'])[..., 3] / 255 * z(above)[..., 3] / 255).sum()) if above else 0.0
        finally:
            f.im.clear()
            f.im.update(keep)
        see = lambda im: float((im[..., 0] / 255 * im[..., 3] / 255).sum())
        v, w = (see(both), see(alone))
        U = math.degrees(f.rest['U']) + P['U']
        F = math.degrees(f.rest['F']) + P['F']
        rows.append(dict(tick=k, picture=i + 1, seen=v, whole=w, wrong=wrong, U=round(wrap(U), 1), F=round(wrap(F), 1), order=order))
    # standing plate of the drawing, brought to this scale
    full = (D[base]['pixels'] / (D[base]['height_4x_px'] ** 2)) * (gaps.ps.tall(d) * 4 * s.scale) ** 2
    for r in rows:
        r['share'] = round(r.pop('seen') / full, 3)
        r['uncovered_would_be'] = round(r.pop('whole') / full, 3)
        r['plate_over_forearm'] = round(r.pop('wrong') / full, 3)
        g = min(ref, key=lambda f: abs(wrap(r['U'] - ref[f][0])) + abs(wrap(r['F'] - ref[f][1])))
        off = abs(wrap(r['U'] - ref[g][0])) + abs(wrap(r['F'] - ref[g][1]))
        if off <= 60:
            r.update(like=g, drawn_share=round(ref[g][2], 3), arm_off_deg=round(off))
        r['order'] = '<'.join(q.replace('over_plate', 'plate') for q in r['order'])
    m = [r['share'] - r['drawn_share'] for r in rows if 'like' in r]
    st = [(abs(b['share'] - a['share']), a['tick']) for a, b in zip(rows, rows[1:]) if b['tick'] == a['tick'] + 1]
    flips = [(abs(b['share'] - a['share']), a['tick']) for a, b in zip(rows, rows[1:]) if b['tick'] == a['tick'] + 1 and a['picture'] == b['picture'] and a['order'] != b['order']]
    bad = [(r['plate_over_forearm'], r['tick']) for r in rows if r['plate_over_forearm'] > .02]
    return d, rule, dict(plate_over_forearm=dict(ticks=[k for _, k in bad], most=max(bad)[0] if bad else 0.0), compared=len(m), off_from_the_drawing=round(float(np.mean(np.abs(m))), 3) if m else None, largest_step=[round(max(st)[0], 3), max(st)[1]] if st else None,
                         step_where_the_order_changes=[[round(a, 3), b] for a, b in flips], ticks=rows)


if __name__ == '__main__':
    rules = sys.argv[1].split(',') if len(sys.argv) > 1 else ['O0', 'O1', 'O2', 'O3', 'O4']
    ds = sys.argv[2].split(',') if len(sys.argv) > 2 else ['SE', 'E', 'NE', 'N', 'S']
    out = {'unit': '看得到的肩甲面積除以原圖站姿整片肩甲', 'drawn': {d: {f: [round(a), round(b), round(c, 3)] for f, (a, b, c) in drawn_share(d).items()} for d in ds}, 'rules': {}}
    with Pool(4) as pool:
        for d, r, v in pool.imap(look, [(d, r) for d in ds for r in rules]):
            out['rules'].setdefault(d, {})[r] = v
            print(d, r, v['plate_over_forearm'], v['compared'], v['off_from_the_drawing'], v['largest_step'], v['step_where_the_order_changes'], flush=True)
    with open(f'{RUN}/measurements.json', 'w', encoding='utf-8', newline='\n') as h:
        h.write(compact(out))
