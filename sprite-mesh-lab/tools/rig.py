"""Layers of one picture as a figure that moves: rigid parts turn about their joints, cloth, legs and hair bend on a net.
Lengths of blade, forearm and upper arm never change. Numpy and Pillow only."""
import json, math, os
import numpy as np
from PIL import Image
V = lambda *a: np.array(a, float)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
rot = lambda a: np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])      # y points down, so positive turns clockwise
about = lambda p, c, a: (np.asarray(p, float) - c) @ rot(a).T + c
ang = lambda v: math.atan2(v[1], v[0])


def turn(a):
    """how far the shoulder plate feels the arm turned: follows it up either way and flips to the other side while the arm is overhead,
    so that a full circle of the arm ends where it began"""
    d = math.degrees(a)
    k = 1 if d >= 0 else -1
    d = abs(d)
    w = float(sm(150, 235, d))
    return math.radians(k * (d * (1 - w) + (d - 360) * w))


def track(keys, t):
    """[(ms, {name: value}, ease)] -> values at t; a name that a key leaves out keeps its last value.
    ease: s soft, o quick start, i slow start, l even."""
    full, acc = ([], {})
    for k in keys:
        acc = {**acc, **k[1]}
        full.append((k[0], dict(acc), k[2] if len(k) > 2 else 's'))
    if t <= full[0][0]:
        return dict(full[0][1])
    for i in range(1, len(full)):
        a, b = (full[i - 1], full[i])
        if t < b[0]:
            x = (t - a[0]) / (b[0] - a[0])
            e = b[2]
            y = dict(s=x * x * (3 - 2 * x), o=1 - (1 - x) ** 2.2, i=x ** 2.0, l=x)[e]
            return {q: a[1].get(q, b[1][q]) + (b[1][q] - a[1].get(q, b[1][q])) * y for q in b[1]}
    return dict(full[-1][1])


def load(root, d, keys, **kw):
    """rig of one direction below root/rigs and root/layers"""
    rd = lambda q: json.load(open(f'{root}/rigs/{q}.json'))
    b = keys[d].get('borrow') if kw.pop('borrow', True) else None
    return Rig(rd(d), f'{root}/layers/{d}', borrow=b, borrow_spec=b and rd(b['dir']), borrow_folder=b and f"{root}/layers/{b['dir']}", **kw)


def ik(a, w, l1, l2, side):
    d = w - a
    L = np.linalg.norm(d)
    r = min(max(L, abs(l1 - l2) * 1.001), (l1 + l2) * 0.9995)
    u = d / (L + 1e-09)
    x = (l1 * l1 - l2 * l2 + r * r) / (2 * r)
    h = math.sqrt(max(0, l1 * l1 - x * x))
    return (a + u * x + V(-u[1], u[0]) * h * side, a + u * r)


class Rig:

    def __init__(s, spec, folder, step=18, borrow=None, borrow_spec=None, borrow_folder=None):
        s.spec = spec
        meta = json.load(open(f'{folder}/layers.json'))
        s.order = spec['order']
        s.J = J = {k: V(*v) if not isinstance(v, dict) else {q: V(*w) for q, w in v.items()} for k, v in spec['joints'].items()}
        s.im, s.at, s.net = ({}, {}, {})
        for k in spec['layers']:
            s.im[k] = np.asarray(Image.open(f'{folder}/{k}.png')).astype(np.float32)
            s.at[k] = V(*meta['layers'][k]['at'])
            s.im[k] = s.im[k].copy()
            s.im[k][..., :3] *= s.im[k][..., 3:] / 255
        s.borrowed = []
        if borrow:      # the sword arm of another direction's picture: one fixed scale, never mirrored
            k_ = borrow['scale']
            bm = json.load(open(f'{borrow_folder}/layers.json'))
            bj = {q: V(*v) for q, v in borrow_spec['joints'].items() if not isinstance(v, dict)}
            mv = J['S'] - bj['S'] * k_
            for q in borrow['layers']:
                im = Image.open(f'{borrow_folder}/{q}.png')
                w, h = im.size
                a = np.asarray(im).astype(np.float32)
                a = a.copy()
                a[..., :3] *= a[..., 3:] / 255
                z = (max(1, round(w * k_)), max(1, round(h * k_)))
                s.im[q] = np.stack([np.asarray(Image.fromarray(a[..., c], 'F').resize(z, Image.LANCZOS)) for c in range(4)], -1).clip(0, 255)
                s.at[q] = V(*bm['layers'][q]['at']) * k_ + mv
                s.borrowed.append(q)
            for q in ('E', 'W', 'G', 'TIP'):
                J[q] = bj[q] * k_ + mv
            s.order = borrow['layers'] + [q for q in s.order if q not in borrow['layers']]
        s.soft = [k for k in spec['layers'] if k in spec.get('soft', ['farm', 'legB', 'legF', 'torso', 'head'])]
        for k in s.soft:
            h, w = s.im[k].shape[:2]
            gx, gy = (max(2, round(w / step)), max(2, round(h / step)))
            X, Y = (np.linspace(0, w - 1, gx + 1), np.linspace(0, h - 1, gy + 1))
            v = np.stack(np.meshgrid(X, Y, indexing='ij'), -1).reshape(-1, 2)
            T = []
            for i in range(gx):
                for j in range(gy):
                    if s.im[k][int(Y[j]):int(Y[j + 1]) + 2, int(X[i]):int(X[i + 1]) + 2, 3].any():
                        q = i * (gy + 1) + j
                        T += [(q, q + gy + 1, q + gy + 2), (q, q + gy + 2, q + 1)]
            s.net[k] = (v, np.array(T))
        s.len = dict(upper=np.linalg.norm(J['E'] - J['S']), fore=np.linalg.norm(J['W'] - J['E']), sword=np.linalg.norm(J['TIP'] - J['G']))
        s.rest = dict(U=ang(J['E'] - J['S']), F=ang(J['G'] - J['E']), W=ang(J['TIP'] - J['G']))

    def chain(s, p, P0, Q0, r=26, flat_last=False):
        """soft skin over a chain of joints: P0 rest joints, Q0 posed joints"""
        P0, Q0 = ([V(*q) for q in P0], [V(*q) for q in Q0])
        n = len(P0) - 1
        out = np.zeros_like(p)
        segs = []
        for i in range(n):
            a0, a1 = (P0[i + 1] - P0[i], Q0[i + 1] - Q0[i])
            th = ang(a1) - ang(a0)
            segs.append((P0[i], Q0[i], th))
        w = np.zeros((len(p), n))
        w[:, 0] = 1
        for i in range(1, n):
            u = (P0[i] - P0[i - 1]) / np.linalg.norm(P0[i] - P0[i - 1]) + (P0[i + 1] - P0[i]) / np.linalg.norm(P0[i + 1] - P0[i])
            u = u / np.linalg.norm(u) if not (flat_last and i == n - 1) else V(0, 1)
            k = sm(-r, r, (p - P0[i]) @ u)
            w[:, i] = w[:, i - 1] * k
            w[:, i - 1] *= 1 - k
        for i, (c0, c1, th) in enumerate(segs):
            out += w[:, i:i + 1] * ((p - c0) @ rot(th).T + c1)
        return out

    def pose(s, P, lag=None):
        """P in degrees and pixels of the 4x picture. U, F, W: direction of upper arm, forearm, blade on the screen; dx, dy pelvis; lean; head;
        sx, sy lift of the shoulder; fx/fy front foot, bx/by back foot, fr/br their turn; fu/ff far arm; plate share. Returns layer -> positions or matrix"""
        J = s.J
        g = lambda k, d=0.0: P.get(k, d)
        rad = math.radians
        d = V(g('dx'), g('dy'))
        ln = rad(g('lean'))
        lag = lag or {}
        H = J['HIP']
        o = {}

        def body(p):
            p = np.asarray(p, float)
            q = np.atleast_2d(p)
            up = sm(H[1] + 90, H[1] - 130, q[:, 1])[:, None]
            r = about(q, H, ln)
            r2 = about(q, H, ln * 0.25)
            r = r * up + r2 * (1 - up) + d
            return r if p.ndim == 2 else r[0]

        def pts(k):
            return s.net[k][0] + s.at[k]
        p = pts('torso')
        q = body(p)
        sk = sm(H[1] - 10, H[1] + 80, p[:, 1])
        q[:, 0] += sk * (lag.get('x', 0) * 0.35)
        q[:, 1] += sk * lag.get('y', 0) * 0.12
        o['torso'] = q
        N = J['NECK']      # the head turns on the neck, the hair follows late
        hd = rad(g('head'))
        p = pts('head')
        c = N + V(0, -110)
        far = np.hypot(p[:, 0] - c[0], p[:, 1] - c[1])
        hair = sm(70, 170, far) * sm(N[1] - 30, N[1] - 130, p[:, 1])
        q = about(p, N, hd) - N + body(N)
        q[:, 0] += hair * lag.get('x', 0)
        q[:, 1] += hair * lag.get('y', 0)
        o['head'] = q
        for k, fx, fy, fr in (('legF', 'fx', 'fy', 'fr'), ('legB', 'bx', 'by', 'br')):
            if k not in s.net:
                continue
            j = s.J[k]
            h0, k0, a0 = (j['hip'], j['knee'], j['ankle'])
            toe = a0 + V(0, 90)
            h1 = about(h0, H, ln * 0.25) + d
            a1 = a0 + V(g(fx), g(fy))
            l1, l2 = (np.linalg.norm(k0 - h0), np.linalg.norm(a0 - k0))
            cr = (k0 - h0)[0] * (a0 - h0)[1] - (k0 - h0)[1] * (a0 - h0)[0]
            side = s.spec.get('knee_side', {}).get(k, 1 if cr < 0 else -1)
            k1, a1 = ik(h1, a1, l1, l2, side)
            t1 = a1 + rot(rad(g(fr))) @ (toe - a0)
            o[k] = s.chain(pts(k), [h0, k0, a0, toe], [h1, k1, a1, t1], 34, True)
        if 'farm' in s.net:
            j = s.J['farm']
            a, b, c = (j['sh'], j['el'], j['ha'])
            a1 = body(a)
            th = ln + rad(g('fu'))
            b1 = a1 + rot(th) @ (b - a)
            c1 = b1 + rot(th + rad(g('ff'))) @ (c - b)
            o['farm'] = s.chain(pts('farm'), [a, b, c], [a1, b1, c1], 24)
        # sword arm: directions are given, lengths are fixed
        S1 = body(J['S']) + V(g('sx'), g('sy'))
        U, F, W = (rad(P[k]) if k in P else s.rest[k] for k in 'UFW')
        u = lambda a: V(math.cos(a), math.sin(a))
        E1 = S1 + u(U) * s.len['upper']
        W1 = E1 + rot(F - s.rest['F']) @ (J['W'] - J['E'])
        th = W - s.rest['W']
        G1 = W1 + rot(th) @ (J['G'] - J['W'])
        TIP = W1 + rot(th) @ (J['TIP'] - J['W'])
        M = lambda c0, c1, th: (rot(th), c1 - rot(th) @ c0)
        if 'upper' not in s.im:
            s.last = dict(S=S1)
            return o
        o['upper'] = M(J['S'], S1, U - s.rest['U'])
        o['fore'] = M(J['E'], E1, F - s.rest['F'])
        o['sword'] = o['hand'] = M(J['W'], W1, th)      # fist and sword stay one piece, as drawn, and turn on the wrist under the cuff
        if 'plate' in s.im:
            pr = g('plate', 0.35)
            dU = turn(U - s.rest['U'])
            o['plate'] = M(J['S'], S1, ln * (1 - pr) + dU * pr)
        s.last = dict(S=S1, E=E1, W=W1, G=G1, TIP=TIP, head=o['head'], dx=d[0], dy=d[1])
        return o

    def draw(s, o, size, scale, origin, order=None):
        """size of the output, scale from 4x-picture pixels, origin = output position of picture point (0, 0)"""
        W, H = size
        acc = np.zeros((H, W, 4), np.float32)
        for k in order or s.order:
            if k not in o:
                continue
            im, at = (s.im[k], s.at[k])
            ih, iw = im.shape[:2]
            if isinstance(o[k], tuple):
                R_, t = o[k]
                c = (np.array([[0, 0], [iw, 0], [0, ih], [iw, ih]], float) + at) @ R_.T + t
                c = c * scale + origin
                x0, y0 = np.maximum(np.floor(c.min(0)).astype(int) - 1, 0)
                x1, y1 = np.minimum(np.ceil(c.max(0)).astype(int) + 2, [W, H])
                if x1 <= x0 or y1 <= y0:
                    continue
                Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
                q = (np.stack([(X + 0.5 - origin[0]) / scale - t[0], (Y + 0.5 - origin[1]) / scale - t[1]], -1) @ R_).astype(np.float32)
                sx, sy = (q[..., 0] - at[0] - 0.5, q[..., 1] - at[1] - 0.5)
                ok = np.ones(sx.shape, bool)
            else:
                v, T = s.net[k]
                P = o[k] * scale + origin
                x0, y0 = np.maximum(np.floor(P.min(0)).astype(int) - 1, 0)
                x1, y1 = np.minimum(np.ceil(P.max(0)).astype(int) + 2, [W, H])
                if x1 <= x0 or y1 <= y0:
                    continue
                sx = np.full((y1 - y0, x1 - x0), -9.0, np.float32)
                sy = sx.copy()
                for a, b, c in T:
                    A, B, C = (P[a], P[b], P[c])
                    bx0, by0 = (max(x0, int(math.floor(min(A[0], B[0], C[0]) - 0.5))), max(y0, int(math.floor(min(A[1], B[1], C[1]) - 0.5))))
                    bx1, by1 = (min(x1, int(math.ceil(max(A[0], B[0], C[0]) + 0.5))), min(y1, int(math.ceil(max(A[1], B[1], C[1]) + 0.5))))
                    if bx1 <= bx0 or by1 <= by0:
                        continue
                    D = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
                    if abs(D) < 1e-06:
                        continue
                    X = np.arange(bx0, bx1) + 0.5
                    Y = (np.arange(by0, by1) + 0.5)[:, None]
                    w1 = ((X - A[0]) * (C[1] - A[1]) - (Y - A[1]) * (C[0] - A[0])) / D
                    w2 = ((B[0] - A[0]) * (Y - A[1]) - (B[1] - A[1]) * (X - A[0])) / D
                    e = -0.001
                    m = (w1 >= e) & (w2 >= e) & (w1 + w2 <= 1 - e)
                    if not m.any():
                        continue
                    vx = v[a, 0] + w1 * (v[b, 0] - v[a, 0]) + w2 * (v[c, 0] - v[a, 0])
                    vy = v[a, 1] + w1 * (v[b, 1] - v[a, 1]) + w2 * (v[c, 1] - v[a, 1])
                    sl = (slice(by0 - y0, by1 - y0), slice(bx0 - x0, bx1 - x0))
                    sx[sl][m] = vx[m]
                    sy[sl][m] = vy[m]
                ok = sx > -8
            i, j = (np.floor(sx).astype(int), np.floor(sy).astype(int))
            fx, fy = ((sx - i)[..., None], (sy - j)[..., None])
            ok &= (i >= 0) & (j >= 0) & (i < iw - 1) & (j < ih - 1)
            i, j = (np.clip(i, 0, iw - 2), np.clip(j, 0, ih - 2))
            c = (im[j, i] * (1 - fx) + im[j, i + 1] * fx) * (1 - fy) + (im[j + 1, i] * (1 - fx) + im[j + 1, i + 1] * fx) * fy
            c = c * ok[..., None]
            R = acc[y0:y1, x0:x1]
            R *= 1 - c[..., 3:] / 255
            R += c
        a = acc[..., 3:]
        acc[..., :3] /= np.maximum(a / 255, 0.0001)
        return acc.clip(0, 255)


def lag(K, t):
    """how far hair and skirt trail behind the body, from the pelvis and lean 55 ms earlier"""
    f = lambda x: track(K['keys'], max(0, min(745, x)))
    a, b = (f(t - 55), f(t))
    x = (a.get('dx', 0) - b.get('dx', 0)) * 0.55 + (a.get('lean', 0) - b.get('lean', 0)) * 1.6
    return dict(x=max(-26, min(26, x)), y=max(-14, min(14, (a.get('dy', 0) - b.get('dy', 0)) * 0.5)))


def order_at(K, spec, t):
    """back to front order of the layers at t; the sword arm changes sides of the body only where the motion says so"""
    if 'borrow' in K:
        return K['borrow']['layers'] + [q for q in spec['order'] if q not in K['borrow']['layers']]
    for a, b, o in K.get('orders', []):
        if a <= t < b:
            return o
    return spec['order']
