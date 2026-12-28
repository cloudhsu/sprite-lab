"""One whole picture -> body, upper arm, forearm, hand with sword, shoulder plate, without hand-set outlines (R006). Only the joints are set by hand; every pixel goes to the part
it reaches most cheaply, and crossing a drawn dark outline is what costs, so the parts end on the outlines. Meant for small movements (a third of the way to the next drawn
picture): what a part uncovers is filled with the colour beside it and marked in a mask."""
import hashlib
import heapq
import json
import os

import numpy as np
from PIL import Image, ImageDraw

from cut import ROOT, big
from imgops import bleed, dilate, erode, gauss, label

INK = np.array([26, 21, 28], np.float32)
V = lambda *a: np.array(a, float)


def seg(p, q, a, b, n=24):
    """points of the line p -> q between the shares a and b"""
    p, q = (V(*p), V(*q))
    return [tuple(p + (q - p) * (a + (b - a) * i / (n - 1))) for i in range(n)]


def near(shape, pts, r, off):
    im = Image.new('L', (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(im)
    pts = [(x - off[0], y - off[1]) for x, y in pts]
    (x0, y0), (x1, y1) = (pts[0], pts[-1])      # always a straight stretch; one polygon, since many short thick lines leave a ragged edge
    n = np.hypot(x1 - x0, y1 - y0) or 1
    a, b = (-(y1 - y0) / n * r, (x1 - x0) / n * r)
    d.polygon([(x0 + a, y0 + b), (x1 + a, y1 + b), (x1 - a, y1 - b), (x0 - a, y0 - b)], fill=255)
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return np.asarray(im) > 0


def grow(cost, seeds, block):
    """label of the cheapest seed for every pixel; block[label] = where that label may go"""
    h, w = cost.shape
    D = np.full((h, w), 1e9)
    L = np.zeros((h, w), np.int16)
    Q = []
    for k, m in seeds.items():
        for y, x in zip(*np.where(m)):
            D[y, x], L[y, x] = (0, k)
            Q.append((0.0, int(y), int(x)))
    heapq.heapify(Q)
    while Q:
        c, y, x = heapq.heappop(Q)
        if c > D[y, x]:
            continue
        k = L[y, x]
        for dy, dx, s in ((0, 1, 1), (1, 0, 1), (0, -1, 1), (-1, 0, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            v, u = (y + dy, x + dx)
            if 0 <= v < h and 0 <= u < w and block[k][v, u]:
                n = c + s * (cost[y, x] + cost[v, u]) / 2
                if n < D[v, u]:
                    D[v, u], L[v, u] = (n, k)
                    heapq.heappush(Q, (n, v, u))
    return L


def blade(x4, m, J, line=7, covered=None):
    """a blade is straight: its two edges are smoothed along its length, and a stretch that something covers is repaired with the colours beside it on the blade"""
    g, t = (V(*J['G']), V(*J['TIP']))
    L = np.hypot(*(t - g))
    u = (t - g) / L
    v = V(-u[1], u[0])
    S = 34
    a = np.arange(int(L * .1), int(L) + 14)
    b = np.arange(-S, S + 1)
    X = g[0] + a[:, None] * u[0] + b * v[0]
    Y = g[1] + a[:, None] * u[1] + b * v[1]
    xi, yi = (np.clip(np.round(X).astype(int), 0, x4.shape[1] - 1), np.clip(np.round(Y).astype(int), 0, x4.shape[0] - 1))
    rgb = x4[yi, xi, :3].astype(np.float32)
    ok = m[yi, xi] & (rgb.max(2) > 62) & (x4[yi, xi, 3] > 200)
    if covered:      # shares of the length where hair lies over it
        ok &= ~((a / L > covered[0]) & (a / L < covered[1]))[:, None]
    mid = ok[:, S - 6:S + 7].mean(1) > .5
    lo = np.array([np.where(q)[0].min() if w and q.any() else -1 for q, w in zip(ok, mid)], float)
    hi = np.array([np.where(q)[0].max() if w and q.any() else -1 for q, w in zip(ok, mid)], float)
    good = lo >= 0
    if good.sum() < 40:
        return None
    end = np.where(good)[0].max()
    for i in range(end + 1, len(a)):      # the point is narrower than that; follow it to its last bright pixel
        k = np.where(ok[i, S - 14:S + 15])[0]
        if not len(k):
            break
        lo[i], hi[i], good[i], end = (S - 14 + k.min(), S - 14 + k.max(), True, i)
    tip = 70 * L / 380
    idx = np.arange(len(a))
    for w in (lo, hi):
        w[:] = np.interp(idx, idx[good], w[good])
        flat_ = [np.median(w[max(0, i - 40):i + 41][good[max(0, i - 40):i + 41]]) if good[max(0, i - 40):i + 41].any() else np.nan for i in idx]
        flat_ = np.array(flat_)
        flat_ = np.interp(idx, idx[~np.isnan(flat_)], flat_[~np.isnan(flat_)])
        near_tip = np.array([np.median(w[max(0, i - 3):i + 4]) for i in idx])
        q = np.clip((idx - (end - tip)) / 12, 0, 1)
        w[:] = flat_ * (1 - q) + near_tip * q
    lo, hi = (gauss(lo[:, None], 3)[:, 0], gauss(hi[:, None], 3)[:, 0])
    inside = (np.arange(2 * S + 1) >= lo[:, None]) & (np.arange(2 * S + 1) <= hi[:, None]) & (idx[:, None] <= end)
    near_ = np.full(rgb.shape[:2], -1)
    for s_ in range(2 * S + 1):
        g_ = np.where(ok[:, s_] & (mid | (idx > end - tip)))[0]
        if len(g_):
            near_[:, s_] = g_[np.abs(g_[None] - idx[:, None]).argmin(1)]
    for s_ in range(S - 1, -1, -1):
        near_[:, s_] = np.where(near_[:, s_] < 0, near_[:, s_ + 1], near_[:, s_])
    col = np.where((ok & mid[:, None] | ok & (idx > end - tip)[:, None])[..., None], rgb, rgb[np.maximum(near_, 0), np.arange(2 * S + 1)])
    colour = np.where(inside[..., None], col, INK)
    reach = np.clip((end + 2 * line - idx) / (2.0 * line), 0, 1) * line
    whole = (np.arange(2 * S + 1) >= (lo - reach)[:, None]) & (np.arange(2 * S + 1) <= (hi + reach)[:, None]) & (idx[:, None] <= end + 1.6 * line)
    yy, xx = np.mgrid[0:x4.shape[0], 0:x4.shape[1]]
    p = (xx - g[0]) * u[0] + (yy - g[1]) * u[1] - a[0]
    q = (xx - g[0]) * v[0] + (yy - g[1]) * v[1] + S
    at = (p >= 0) & (p <= len(a) - 1) & (q >= 0) & (q <= 2 * S)
    pi, qi = (np.round(p[at]).astype(int), np.round(q[at]).astype(int))
    M, C, new = (np.zeros(at.shape, bool), np.zeros((*at.shape, 3), np.float32), np.zeros(at.shape, bool))
    M[at], C[at], new[at] = (whole[pi, qi], colour[pi, qi], (inside & ~ok)[pi, qi])
    return M, C, new, at


NAMES = {1: 'body', 2: 'upper', 3: 'fore', 4: 'sword', 5: 'plate'}


def regions(x4, J, plate=None, opt=None):
    """labels at half of the enlarged size, on the crop of the figure"""
    o = opt or {}
    ys, xs = np.where(x4[..., 3] > 30)
    x0, y0, x1, y1 = (max(0, xs.min() - 30) // 2 * 2, max(0, ys.min() - 30) // 2 * 2, xs.max() + 30, ys.max() + 30)
    a = x4[y0:y1, x0:x1]
    a = a[:a.shape[0] // 2 * 2, :a.shape[1] // 2 * 2].reshape(a[:a.shape[0] // 2 * 2].shape[0] // 2, 2, a[:, :a.shape[1] // 2 * 2].shape[1] // 2, 2, 4).mean((1, 3))
    solid = a[..., 3] > 110
    m = a[..., :3].max(2)
    r, g, b = (a[..., i] for i in range(3))
    off = (x0, y0)
    P = lambda q: ((q[0] - x0) / 2, (q[1] - y0) / 2)
    S, E, W, G, T = (P(J[k]) for k in ('S', 'E', 'W', 'G', 'TIP'))
    sh = m.shape
    z = lambda pts, rad: near(sh, pts, rad, (0, 0))
    dark = np.clip((58 - m) / 30, 0, 1)
    cost = 1 + 60 * dark
    size = o.get('size', 1.0)
    ra = 27 * size      # half width of the arm at this scale
    chain = {2: z(seg(S, E, -.1, 1), ra + 6), 3: z(seg(E, W, -.25, 1.1), ra + 6), 4: z(seg(W, G, -.2, 1), 24 * size) | z(seg(G, T, -.3, 1.03), o.get('blade', 14) * size) | z(seg(G, G, 0, 1), o.get('guard', 42) * size)}
    for k, v in o.get('room', {}).items():      # more room for a part
        im = Image.new('L', (sh[1], sh[0]), 0)
        ImageDraw.Draw(im).polygon([P(q) for q in v], fill=1)
        chain[int(k)] = chain[int(k)] | (np.asarray(im) > 0)
    for k, v in o.get('not', {}).items():
        im = Image.new('L', (sh[1], sh[0]), 0)
        ImageDraw.Draw(im).polygon([P(q) for q in v], fill=1)
        chain[int(k)] = chain[int(k)] & (np.asarray(im) == 0)
    if 'arm' in o:      # an arm behind the body: roughly where it shows; the exact edge is still the drawn line
        im = Image.new('L', (sh[1], sh[0]), 0)
        for v in o['arm']:
            ImageDraw.Draw(im).polygon([P(q) for q in v], fill=1)
        area = np.asarray(im) > 0
        chain = {k: dilate(v, 14) & area for k, v in chain.items()}
    lit = m > 60
    core = 15 * size
    seeds = {2: z(seg(S, E, *o.get('upper', (.35, .85))), core) & lit, 3: z(seg(E, W, *o.get('fore', (.3, .85))), core) & lit, 4: (z(seg(W, G, *o.get('hand', (.45, .8))), 10 * size) | z(seg(G, T, .15, .97), 2.5)) & lit}
    n = V(-(T[1] - G[1]), T[0] - G[0]) / np.hypot(T[0] - G[0], T[1] - G[1]) * o.get('bar', 17)
    seeds[4] |= z([tuple(V(*G) - n), tuple(V(*G) + n)], 3) & lit & chain[4]
    seeds[2] &= ~seeds[3]
    seeds[3] &= ~seeds[4]
    block = {k: v & solid for k, v in chain.items()}
    for k, v in o.get('seeds', {}).items():
        for q in v:
            seeds[int(k)] = seeds.get(int(k), np.zeros(sh, bool)) | z([P(q), P(q)], 4) & solid
    arm = chain[2] | chain[3] | chain[4]
    if 'arm' in o:
        arm = area
    if plate is not None:
        p = plate[y0:y0 + sh[0] * 2, x0:x0 + sh[1] * 2][::2, ::2]
        seeds[5] = erode(p, 2)
        block[5] = dilate(p, 6) & solid
        for k in (2, 3, 4):
            seeds[k] = seeds[k] & ~p
    seeds[1] = solid & ~dilate(arm, 2)
    if plate is not None:
        seeds[1] &= ~dilate(p, 5)
    for q in o.get('body', []):
        seeds[1] |= z([P(q), P(q)], 4) & solid
        for k in (2, 3, 4):
            seeds[k] = seeds[k] & ~z([P(q), P(q)], 4)
    block[1] = solid & ~seeds[2] & ~seeds[3] & ~seeds[4]
    L = grow(cost, {k: v for k, v in seeds.items() if v.any()}, block)
    L[~solid] = 0
    # a drawn line belongs to the part it runs along: every dark pixel takes the label of the nearest bright one
    light = {k: (L == k) & (m > 46) for k in seeds}
    L = grow(np.ones(sh), {k: v for k, v in light.items() if v.any()}, {k: solid for k in light})
    # small islands go to what is round them
    for k in (2, 3, 4):
        lb, n = label(L == k)
        c = np.bincount(lb.ravel(), minlength=n + 1)
        c[0] = 0
        for i in range(1, n + 1):
            if c[i] < 60 and i != c.argmax():
                L[lb == i] = 1
    thick = erode(L == 1, 3)
    lb, n = label(L == 1)
    good = np.unique(lb[thick])
    loose = (lb > 0) & ~np.isin(lb, good) | (L == 1) & ~dilate(thick, 5) & (dilate(L > 1, 3))
    if 'arm' in o:      # loose bits next to the arm are the arm's
        c = np.bincount(lb.ravel(), minlength=n + 1)
        c[0] = 0
        near_ = np.unique(lb[dilate(area, 8) & (lb > 0)])
        loose |= np.isin(lb, [i for i in near_ if c[i] < .04 * c.max()])
        chain = {k: v | loose for k, v in chain.items()}
    if loose.any():
        L = grow(np.ones(sh), {k: (L == k) & ~loose for k in seeds if ((L == k) & ~loose).any()}, {k: solid & (chain[k] | loose) if k in chain else solid for k in seeds})
    return L, off


def build(x4, J, out, plate=None, order=('body', 'upper', 'plate', 'sword', 'fore'), opt=None, source=None, lend=()):
    """lend: bodies of the neighbouring drawn pictures brought to this pose [(rgba, mask of what is not drawn there)]; what the arm covers here is taken from them.
    writes the layers and layers.json like cut.py; returns the labels"""
    o = opt or {}
    L, (x0, y0) = regions(x4, J, plate, o)
    H, W = x4.shape[:2]
    full = np.zeros((H, W), np.int16)
    big_ = np.kron(L, np.ones((2, 2), np.int16))
    full[y0:y0 + big_.shape[0], x0:x0 + big_.shape[1]] = big_
    # outlines smoothed at full size
    soft = {k: gauss((full == k).astype(np.float32), 3.0) for k in NAMES}
    win = np.argmax(np.stack([soft[k] for k in NAMES]), 0) + 1
    fig = x4[..., 3] > 110
    os.makedirs(out, exist_ok=True)
    meta = {'canvas': [W, H], 'source': source, 'layers': {}}
    behind = order.index('body') > order.index('upper')
    dark = x4[..., :3].max(2) < 62
    core = fig
    trousers = (gauss(x4[..., 0] - x4[..., 1], 2) > 3.5) & (gauss(x4[..., :3].max(2), 1) < 88)      # dark and a little purple, unlike the grey of the guard
    up = {k: i for i, k in enumerate(order)}
    got = {}
    for k, name in NAMES.items():
        if name == 'plate' and plate is None:
            continue
        m = win == k
        if not m[fig].any():
            continue
        m &= fig | dilate(fig, 2)
        ring = dilate(m, 6) & dark & (x4[..., 3] > 60)      # every part keeps the whole drawn line round it
        if name == 'body':
            lower = m
            if behind:
                rest = fig & ~m
                lower = m & ~(dilate(rest, 16) & ~dilate(erode(m, 6), 8))      # crumbs of the arm
                lower = gauss((lower | dilate(lower, 6) & dark & fig).astype(np.float32), 1.5) > .5
        else:
            core = m & fig & (x4[..., :3].max(2) > 50) & ~(trousers & (name == 'sword' and not behind)) & ((x4[..., :3].max(2) < o.get('sleeve', 112 if plate is not None else 255)) if name == 'upper' else True) & (gauss(x4[..., 0] - x4[..., 2], 2) < (14 if name == 'upper' else 999))      # the coloured part, then one even drawn line round it
            core = erode(dilate(core, 6), 6) & fig
            wide = dilate(erode(core, 9), 11) & core      # thin pieces of something else beside the arm fall off
            core = wide | core & near((H, W), seg(J['G'], J['TIP'], .05, 1.02), 15 * o.get('size', 1.0), (0, 0)) if name == 'sword' else wide
            lower = gauss((dilate(core, o.get('line', 8)) & fig).astype(np.float32), 3) > .5
        rgb, al = (x4[..., :3].copy(), np.minimum(gauss(lower.astype(np.float32), .8), x4[..., 3] / 255))
        drawn = np.zeros((H, W), bool)
        if name != 'body':
            ink = lower & ~m & ~(x4[..., :3].max(2) < 44) | lower & ~gauss(core.astype(np.float32), 1).astype(bool) & ~dark
            t = gauss(ink.astype(np.float32), .8)[..., None]
            rgb = rgb * (1 - t) + INK * t
        if name == 'body' and not behind:      # cloth where the arm lay across the body; an arm held away from it leaves nothing to fill
            other = fig & ~m
            base = m & ~(dilate(other, 7) & dark)
            light = base & (x4[..., :3].max(2) > 50)
            base &= ~(dilate(other, 18) & dark & ~dilate(light, 9))      # lines that belong to the arm
            base &= ~(dilate(other, 16) & ~dilate(erode(base, 6), 9))      # crumbs of the arm
            R = o.get('close', 130)
            hole = np.zeros((H, W), bool)
            for t in (0, 1):      # cloth on both sides, across or above and below: the arm lies on the body
                q = base.T if t else base
                n = np.arange(q.shape[1])[None]
                left = np.maximum.accumulate(np.where(q, n, -9999), 1)
                right = np.minimum.accumulate(np.where(q, n, 99999)[:, ::-1], 1)[:, ::-1]
                h = right - left < R
                hole |= h.T if t else h
            hole &= other | dilate(other, 7)
            hole |= dilate(base & (np.arange(H)[:, None] > J['NECK'][1] - 10), o.get('under', 26)) & other      # and a little way under everything else, below the neck
            if plate is not None and o.get('shoulder', True):
                hole |= erode(win == 5, 8)
            for q in o.get('wipe', []):      # what is left of something the arm hides for the most part
                im = Image.new('L', (W, H), 0)
                ImageDraw.Draw(im).polygon([tuple(v) for v in q], fill=1)
                base &= ~(np.asarray(im) > 0)
                hole |= (np.asarray(im) > 0) & fig
            for q in o.get('fill', []):
                im = Image.new('L', (W, H), 0)
                ImageDraw.Draw(im).polygon([tuple(v) for v in q], fill=1)
                hole |= (np.asarray(im) > 0) & other
            known = np.zeros((H, W), bool)
            given = np.zeros((H, W, 3), np.float32)
            have = np.zeros((H, W), bool)
            for q, unsure in lend:
                new = ~known & (unsure < .2) & (other | dilate(other, 7)) & ~base
                got_ = new & (q[..., 3] > 127)
                given[got_], have[got_] = (q[..., :3][got_], True)
                known |= new
            hole = np.where(known, have, hole)
            for q in o.get('empty', []):
                im = Image.new('L', (W, H), 0)
                ImageDraw.Draw(im).polygon([tuple(v) for v in q], fill=1)
                hole &= ~(np.asarray(im) > 0)
                base &= ~((np.asarray(im) > 0) & dilate(other, 40))
            hole &= ~base
            lb, n = label(~(base | hole))      # openings left in the middle of the figure
            c = np.bincount(lb.ravel(), minlength=n + 1)
            real = np.bincount(lb.ravel(), weights=(~fig).ravel(), minlength=n + 1)
            hole |= np.isin(lb, [i for i in range(1, n + 1) if real[i] < .2 * c[i]])
            cloth = base & (x4[..., :3].max(2) > 40) & (x4[..., :3].max(2) < 105) & ~dilate(other, 9)
            col = gauss(bleed(rgb, cloth, 90), 7)
            col = np.where(have[..., None], given, col)
            keep = gauss((base | hole).astype(np.float32), 4) > .5
            keep |= base
            lb, n = label(keep)
            c = np.bincount(lb.ravel(), minlength=n + 1)
            c[0] = 0
            keep &= np.isin(lb, [i for i in range(1, n + 1) if c[i] > .02 * c.max()])
            base &= keep
            hole &= keep
            edge = keep & dilate(~keep, 7) & (hole | dilate(hole, 5) & dilate(other, 8))
            rgb = np.where(hole[..., None], col, rgb)
            t = gauss(edge.astype(np.float32), .8)[..., None]
            rgb = rgb * (1 - t) + INK * t
            al = np.where(dilate(hole, 2), gauss(keep.astype(np.float32), .8), al * dilate(base, 2))
            drawn = hole
        if name == 'sword' and o.get('straight', True):
            q = blade(x4, m & fig, J, o.get('blade_line', 7), o.get('covered'))
            if q is not None:
                M, C, new, at = q
                M = M & (x4[..., 3] >= 0)
                rgb = np.where(at[..., None], C, rgb)
                al = np.where(at, gauss(M.astype(np.float32), .9), al)
                drawn |= new
        if not behind and name in ('upper', 'fore'):      # the length of the arm that lies under the hand, the forearm or the plate
            c, q = {'upper': ('S', 'E'), 'fore': ('E', 'W')}[name]
            rad_ = o.get('arm', {}).get(name, 40 * o.get('size', 1.0))
            tube = near((H, W), seg(J[c], J[q], 0, 1), rad_, (0, 0))
            hid = tube & np.isin(win, [j for j, n in NAMES.items() if n in up and up[n] > up[name]]) & fig & (al < .9)
            if hid.any() and core.any():
                col = gauss(bleed(rgb, core & ~dilate(~core, 5) if (core & ~dilate(~core, 5)).any() else core, 120), 6)
                whole = gauss((lower | hid).astype(np.float32), 3) > .5
                rim = whole & dilate(~whole, 7)
                rgb = np.where(hid[..., None], col, rgb)
                t = gauss((rim & dilate(hid, 2)).astype(np.float32), .8)[..., None]
                rgb = rgb * (1 - t) + INK * t
                al = np.maximum(al, gauss((whole & dilate(hid, 2)).astype(np.float32), .8))
                drawn |= hid
        if behind and name in ('upper', 'fore', 'sword') and al.max() > .5:      # goes on a little behind the body that covers it
            ext = dilate(m & fig, o.get('hidden', 60)) & (win == 1) & fig & near((H, W), {'upper': seg(J['S'], J['E'], 0, 1), 'fore': seg(J['E'], J['W'], 0, 1), 'sword': seg(J['W'], J['G'], 0, 1)}[name], 44 * o.get('size', 1.0), (0, 0))
            tube = near((H, W), {'upper': seg(J['S'], J['E'], 0, 1), 'fore': seg(J['E'], J['W'], 0, 1), 'sword': seg(J['W'], J['G'], 0, .6)}[name], 33 * o.get('size', 1.0), (0, 0))
            ext |= lower & dark & dilate(win == 1, 24) & tube      # and the line where the body cuts it off is not its own
            own = m & core & (x4[..., :3].max(2) > 50) & ~dilate(win == 1, 9)
            if name == 'upper':      # little of the sleeve shows: one plain navy, so that nothing of skin or plate spreads
                navy = own & (x4[..., 2] > x4[..., 0] + 8)
                col = np.broadcast_to(np.median(x4[..., :3][navy], 0) if navy.sum() > 200 else np.array([44, 49, 72], np.float32), rgb.shape)
            else:
                col = gauss(bleed(rgb, own, 60), 6)
            rgb = np.where(ext[..., None], col, rgb)
            al = np.maximum(al, gauss(ext.astype(np.float32), .8))
            drawn = ext
        if name in ('upper', 'fore', 'sword') and name not in o.get('no_cap', []):      # round ends under the joints
            yy, xx = np.mgrid[0:H, 0:W]
            for joint, r in {'upper': (('S', 34), ('E', 34)), 'fore': (), 'sword': (('W', 20),)}[name]:
                r = r * o.get('size', 1.0)
                d = np.hypot(xx - J[joint][0], yy - J[joint][1])
                add = (d < r) & (al < .9)
                near_ = (al > .95) & (d < r * 3) & (x4[..., :3].max(2) > 50)
                if not near_.any():
                    continue
                colour = np.median(rgb[near_], 0)
                rim = add & (d > r - 8) & (joint != 'S')
                rgb = np.where(add[..., None], colour, rgb)
                rgb = np.where(rim[..., None], INK, rgb)
                al = np.maximum(al, np.clip(r - d + .5, 0, 1))
                drawn |= add
        rgb = bleed(rgb, al > .7, 4)
        a = np.dstack([rgb, al * 255]).round().clip(0, 255).astype(np.uint8)
        ys, xs = np.where(a[..., 3] > 0)
        b = (max(0, xs.min() - 3), max(0, ys.min() - 3), min(W, xs.max() + 4), min(H, ys.max() + 4))
        f = 'over_plate' if name == 'plate' else name
        Image.fromarray(a[b[1]:b[3], b[0]:b[2]]).save(f'{out}/{f}.png', optimize=True)
        Image.fromarray((drawn[b[1]:b[3], b[0]:b[2]] * 255).astype(np.uint8)).save(f'{out}/{f}.filled.png', optimize=True)
        meta['layers'][f] = {'at': [int(b[0]), int(b[1])], 'size': [int(b[2] - b[0]), int(b[3] - b[1])], 'pixels': int((a[..., 3] > 127).sum()), 'filled_pixels': int((drawn & (a[..., 3] > 127)).sum()), 'sha256': hashlib.sha256(open(f'{out}/{f}.png', 'rb').read()).hexdigest()}
        got[f] = a
    c = np.zeros((H, W, 4), np.float32)
    from imgops import flat, over
    for k in order:
        k = 'over_plate' if k == 'plate' else k
        if k in got:
            c = over(c, got[k])
    d = np.abs(flat(c).astype(int) - flat(x4).astype(int)).max(2)
    meta['rest_recompose'] = {'figure_pixels': int(fig.sum()), 'pixels_off_by_more_than_40': int((d > 40).sum()), 'share': round(float((d > 40).sum() / fig.sum()), 5)}
    with open(f'{out}/layers.json', 'w', encoding='utf-8', newline='\n') as h:
        json.dump(meta, h, indent=1)
        h.write('\n')
    return win * (full > 0), got, meta
