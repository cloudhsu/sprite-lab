"""How the shoulder plate moves when the arm turns (R005). A rule takes the points of the plate as drawn and gives their places; nothing else in the figure changes.
  stiff    one stiff piece turning about the arm root, by a share of the arm's turn       (R002, R004: 35 percent)
  collar   one stiff piece turning about its own fixing point on the side of the collar
  bend     soft: the collar side stays on the body, the open edge is carried round by the arm
  drawn    the same piece shifted, turned and narrowed the way the Pose Lab drew the plate at that angle of the arm (R005/drawn.json)"""
import math

import numpy as np

from rig import V, about, rot, sm, turn

rad, deg = math.radians, math.degrees
wrap = lambda a: (a + 180) % 360 - 180


class Curve:
    """what the drawn plates of one direction do against the turn of the arm from hanging: shift of its middle from the collar or from the arm root (percent of body height, along the back), turn, length and width"""

    def __init__(s, drawn, leave=(), rest='F01', extra=(), at='collar'):
        r = drawn[rest]
        k_ = {'collar': 'from_collar_percent', 'arm': 'from_arm_root_percent'}[at]
        K = [(0.0, (0.0, 0.0, 0.0, 1.0, 1.0))]
        for f, v in drawn.items():
            if f in ('one', 'F01', 'F08', *leave) or 'arm' not in v or 'hidden' in v or 'foreshortened' in v:
                continue
            K.append((wrap(v['arm'] - r['arm']), (*(np.array(v[k_]) - r[k_]), wrap(v['opens'] - r['opens']), v['length'] / r['length'], v['width'] / r['width'])))
        if min(k[0] for k in K) > -60:      # no plate was drawn with the arm across the chest (south): less than the mean of the other directions, so that the round end of the sleeve stays covered
            K += [(-60.0, (-.5, 0.0, -30.0, 1.0, 1.0)), (-105.0, (-.8, .2, -42.0, .95, 1.0))]
        K += list(extra)
        K.sort(key=lambda k: k[0])
        s.x, y = (np.array([k[0] for k in K]), np.array([k[1] for k in K]))
        # frames with nearly the same arm are one sample
        keep = [[0]]
        for i in range(1, len(s.x)):
            if s.x[i] - s.x[keep[-1][-1]] < 12:
                keep[-1].append(i)
            else:
                keep.append([i])
        mid = lambda a, g: a[g].mean(0) if not any(abs(s.x[i]) < 1e-9 for i in g) or len(g) == 1 else a[[i for i in g if abs(s.x[i]) < 1e-9][0]]
        s.y = np.array([mid(y, g) for g in keep])
        s.x = np.array([mid(s.x, g) for g in keep])
        n = len(s.x)
        s.x = np.concatenate([[s.x[-1] - 360], s.x, [s.x[0] + 360]])      # a full circle of the arm ends where it began
        s.y = np.vstack([s.y[-1:], s.y, s.y[:1]])
        assert n > 1

    def __call__(s, a):
        a = wrap(a)
        if a < s.x[0]:
            a += 360
        i = min(max(int(np.searchsorted(s.x, a, 'right')) - 1, 0), len(s.x) - 2)
        u = (a - s.x[i]) / (s.x[i + 1] - s.x[i])
        if s.x[i + 1] - s.x[i] > 100:      # over the head no plate was drawn: it keeps the last drawn state of its side and changes sides while the arm points straight up
            u = float(sm(162, 198, a % 360))
        return s.y[i] * (1 - u) + s.y[i + 1] * u


def place(rule, p, w):
    """p: points of the plate in the picture. w: S, S1 arm root drawn and now; body: where a point of the body goes; lean (radians); arm: turn of the upper arm in degrees, not wrapped;
    middle, opens (degrees), length, width of the drawn plate; collar, back (lean of the picture as drawn), height"""
    k = rule['kind']
    p = np.asarray(p, float)
    if k == 'stiff':
        q = rule.get('share', .35)
        return (p - w['S']) @ rot(w['lean'] * (1 - q) + turn(rad(w['arm'])) * q).T + w['S1']
    n = V(math.cos(rad(w['opens'])), math.sin(rad(w['opens'])))
    top = w['middle'] - n * w['length'] / 2      # the side of the collar
    if k == 'collar':
        q = rule.get('share', .35)
        return (p - top) @ rot(w['lean'] * (1 - q) + turn(rad(w['arm'])) * q).T + w['body'](top)
    if k == 'bend':
        u = np.clip((p - top) @ n / w['length'], 0, 1)
        t = sm(rule.get('from', .1), rule.get('to', 1.0), u)
        a = w['lean'] * (1 - t) + turn(rad(w['arm'])) * rule.get('share', .75) * t
        c, s = (np.cos(a), np.sin(a))
        d = p - w['S']
        arm = np.stack([c * d[:, 0] - s * d[:, 1], s * d[:, 0] + c * d[:, 1]], 1) + w['S1']
        t = t[:, None]
        return w['body'](p) * (1 - t) + arm * t
    if k == 'drawn':
        base = w.get('base', 0.0)      # arm angle at which this picture was drawn, measured from hanging
        now, then = (w['curve'](base + w['arm'] - deg(w['lean'])), w['curve'](base))
        dx, dy, tn, L, W = (now[0] - then[0], now[1] - then[1], now[2] - then[2], now[3] / then[3], now[4] / then[4])
        e = V(-n[1], n[0])
        q = (p - w['middle'])
        q = (q @ n)[:, None] * n * L + (q @ e)[:, None] * e * W
        back = rot(rad(w['back']))
        m = w['middle'] + back @ V(dx, dy) * w['height'] / 100
        m1 = w['body'](m[None])[0]
        if rule.get('at') == 'arm':      # sits on the arm root, wherever the motion puts it
            m1 = m1 + w['S1'] - w['body'](w['S'][None])[0]
        return q @ rot(rad(tn) + w['lean']).T + m1
    raise ValueError(k)


def world(R, P, m, curve):
    """what place() needs, for one pose of a figure: R a rig.Rig or figure.Figure, m the marks of its picture"""
    from figure import Figure
    J, L = (R.J, R.last)
    if isinstance(R, Figure):
        body, arm, lean = (R.skin(P), P.get('U', 0.0), rad(P.get('lean', 0)))
    else:
        H, d, lean = (J['HIP'], V(P.get('dx', 0), P.get('dy', 0)), rad(P.get('lean', 0)))
        body = lambda q: about(np.atleast_2d(np.asarray(q, float)), H, lean) + d
        arm = P.get('U', deg(R.rest['U'])) - deg(R.rest['U'])
    return dict(S=J['S'], S1=L['S'], body=body, lean=lean, arm=arm, middle=V(*m['middle']), opens=m['opens'] + m['lean'], length=m['length'] * m['height_4x_px'] / 100, width=m['width'] * m['height_4x_px'] / 100,
                back=m['lean'], height=m['height_4x_px'], curve=curve, base=m.get('base', 0.0))


def net(im, step=9):
    """a fine net over a layer, so that a small piece can bend"""
    h, w = im.shape[:2]
    gx, gy = (max(4, round(w / step)), max(4, round(h / step)))
    X, Y = (np.linspace(0, w - 1, gx + 1), np.linspace(0, h - 1, gy + 1))
    v = np.stack(np.meshgrid(X, Y, indexing='ij'), -1).reshape(-1, 2)
    T = []
    for i in range(gx):
        for j in range(gy):
            if im[int(Y[j]):int(Y[j + 1]) + 2, int(X[i]):int(X[i + 1]) + 2, 3].any():
                q = i * (gy + 1) + j
                T += [(q, q + gy + 1, q + gy + 2), (q, q + gy + 2, q + 1)]
    return v, np.array(T)


def give(R, rule, m, curve, layer='plate'):
    """lets one figure move its plate by a rule; everything else stays as it was"""
    if layer not in R.im:
        return R
    R.net[layer] = net(R.im[layer])
    first = R.pose

    def pose(P, lag=None):
        o = first(P, lag)
        o[layer] = place(rule, R.net[layer][0] + R.at[layer], world(R, P, m, curve))
        return o
    R.pose = pose
    return R
