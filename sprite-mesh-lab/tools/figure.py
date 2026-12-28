"""One whole picture as a figure that moves in few parts: the body with head, legs and the free arm is one sheet that bends on a net;
only the sword arm is cut (upper arm, forearm, hand with sword). A small copy of the shoulder plate or the head may lie over the arm.
Lengths inside one picture never change. Used by R004, where every direction has three such figures and shows one at a time."""
import json
import math

import numpy as np
from PIL import Image

import rig
from rig import V, about, ang, ik, rot, sm

rad = math.radians


class Figure(rig.Rig):

    def __init__(s, spec, folder, step=24):
        s.spec, s.order = (spec, spec['order'])
        meta = json.load(open(f'{folder}/layers.json'))
        s.J = {k: V(*v) if not isinstance(v, dict) else {q: V(*w) for q, w in v.items()} for k, v in spec['joints'].items()}
        s.im, s.at, s.net = ({}, {}, {})
        for k in spec['layers']:
            a = np.asarray(Image.open(f'{folder}/{k}.png')).astype(np.float32).copy()
            a[..., :3] *= a[..., 3:] / 255
            s.im[k], s.at[k] = (a, V(*meta['layers'][k]['at']))
        for k in ['body'] + [q for q in spec['layers'] if q.startswith(('over', 'leg'))]:
            a = s.im[k]
            h, w = a.shape[:2]
            gx, gy = (max(2, round(w / step)), max(2, round(h / step)))
            X, Y = (np.linspace(0, w - 1, gx + 1), np.linspace(0, h - 1, gy + 1))
            v = np.stack(np.meshgrid(X, Y, indexing='ij'), -1).reshape(-1, 2)
            T = []
            for i in range(gx):
                for j in range(gy):
                    if a[int(Y[j]):int(Y[j + 1]) + 2, int(X[i]):int(X[i + 1]) + 2, 3].any():
                        q = i * (gy + 1) + j
                        T += [(q, q + gy + 1, q + gy + 2), (q, q + gy + 2, q + 1)]
            s.net[k] = (v, np.array(T))
        J = s.J
        s.len = dict(upper=np.linalg.norm(J['E'] - J['S']), fore=np.linalg.norm(J['W'] - J['E']), sword=np.linalg.norm(J['TIP'] - J['G']))
        s.rest = dict(U=ang(J['E'] - J['S']), F=ang(J['W'] - J['E']), W=ang(J['TIP'] - J['G']))
        s.legs = [k for k in ('leg1', 'leg2') if k in J]

    def skin(s, P):
        """P in degrees and pixels of the enlarged picture, all measured from the picture as drawn: hx, hy pelvis; lean; head; x1, y1, x2, y2 feet; sway of hair and hem"""
        J = s.J
        g = lambda k: P.get(k, 0.0)
        H, N = (J['HIP'], J['NECK'])
        d, ln, hd = (V(g('hx'), g('hy')), rad(g('lean')), rad(g('head')))
        up = N - H
        up = up / np.linalg.norm(up)
        side = V(-up[1], up[0])
        neck = about(N, H, ln) + d
        L = []
        for k, n in zip(s.legs, '12'):
            j = J[k]
            h0, k0, a0 = (j['hip'], j['knee'], j['ankle'])
            toe = j.get('toe', a0 + V(0, 80))
            h1 = about(h0, H, ln * .25) + d
            a1 = a0 + V(g('x' + n), g('y' + n))
            l1, l2 = (np.linalg.norm(k0 - h0), np.linalg.norm(a0 - k0))
            if s.spec.get('leg_depth'):      # stepping towards or away from the viewer: the leg shortens as a whole instead of bending sideways
                z = min(1.12, max(.78, np.linalg.norm(a1 - h1) / np.linalg.norm(a0 - h0)))
                l1, l2 = (l1 * z, l2 * z)
            cr = (k0 - h0)[0] * (a0 - h0)[1] - (k0 - h0)[1] * (a0 - h0)[0]
            k1, a1 = ik(h1, a1, l1, l2, 1 if cr < 0 else -1)
            L.append(([h0, k0, a0, toe], [h1, k1, a1, a1 + rot(rad(g('r' + n))) @ (toe - a0)]))

        def near(p, c):
            """distance to a chain of joints"""
            r = np.full(len(p), 1e9)
            heel = c[2] + V(-.7 * (c[3] - c[2])[0], (c[3] - c[2])[1])      # the heel belongs to its own boot, not to the other leg
            for a, b in [*zip(c[:-1], c[1:]), (c[2], heel)]:
                t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None]
                r = np.minimum(r, np.hypot(*(p - a - t * (b - a)).T))
            return r

        def f(p, only=None):
            use = [q for k, q in zip(s.legs, L) if (k == only if only else k not in s.spec['layers'])]      # a leg cut on its own bends alone
            p = np.atleast_2d(np.asarray(p, float))
            t = about(p, H, ln) + d
            h = (p - N) @ up      # height above the neck along the body
            w = sm(-14, 40, h) * (1 - sm(150, 220, np.abs((p - N) @ side)))
            hair = sm(110, 230, h) * w
            q = about(p, N, hd) - N + neck
            q = q + hair[:, None] * V(g('sx'), g('sy'))
            t = t * (1 - w[:, None]) + (about(q, neck, ln)) * w[:, None]
            low = sm(J['HIP'][1] + s.spec.get('hem', 40) - 60, J['HIP'][1] + s.spec.get('hem', 40) + 70, p[:, 1])[:, None]
            for x, y, r0 in ([] if only else s.spec.get('free', [])):      # the free hand hangs beside the legs but belongs to the body
                low = low * sm(r0 * .8, r0 * 1.15, np.hypot(p[:, 0] - x, p[:, 1] - y))[:, None]
            if len(use) and low.any():
                dist = np.stack([near(p, a) for a, _ in use])
                R = s.spec.get('leg_soft', 34)
                if len(use) == 2:
                    m = sm(-30, 30, dist[1] - dist[0])[:, None]
                    leg = s.chain(p, *use[0], R, True) * m + s.chain(p, *use[1], R, True) * (1 - m)
                else:
                    leg = s.chain(p, *use[0], s.spec.get('leg_soft_far', R) if only else R, True)
                t = t * (1 - low) + leg * low
            return t
        s.feet = [q[2] for _, q in L]
        s.neck = neck
        return f

    def pose(s, P, lag=None):
        """adds U, F, W: turn of upper arm, forearm and blade away from the drawn picture, in degrees; plate: how far the plate follows the arm"""
        f, J, o = (s.skin(P), s.J, {})
        for k in s.net:
            if k.startswith('leg'):
                o[k] = f(s.net[k][0] + s.at[k], k)
            elif k == 'body' or s.spec['layers'][k].get('with', 'body') == 'body':
                o[k] = f(s.net[k][0] + s.at[k])
        S1 = f(J['S'])[0] + V(P.get('ax', 0), P.get('ay', 0))
        U, F, W = (rad(P.get(k, 0.0)) for k in 'UFW')
        E1 = S1 + rot(U) @ (J['E'] - J['S'])
        W1 = E1 + rot(F) @ (J['W'] - J['E'])
        M = lambda c0, c1, th: (rot(th), c1 - rot(th) @ c0)
        o['upper'], o['fore'], o['sword'] = (M(J['S'], S1, U), M(J['E'], E1, F), M(J['W'], W1, W))
        for k in s.net:
            if k not in o:      # a plate that rides on the shoulder and follows the arm a little
                pr = P.get('plate', s.spec['layers'][k].get('follow', .35))
                o[k] = (s.net[k][0] + s.at[k] - J['S']) @ rot(rad(P.get('lean', 0)) * (1 - pr) + U * pr).T + S1
        r = lambda q: W1 + rot(W) @ (J[q] - J['W'])
        s.last = dict(S=S1, E=E1, W=W1, G=r('G'), TIP=r('TIP'), HEAD=f(J['HEAD'])[0], HIP=J['HIP'] + V(P.get('hx', 0), P.get('hy', 0)), NECK=s.neck, FOOT1=s.feet[0], FOOT2=s.feet[1] if len(s.feet) > 1 else s.feet[0])
        return o
