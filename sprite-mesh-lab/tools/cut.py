"""One whole picture -> layers. Every layer is a hand-set outline on the 4x enlargement of that same picture; what another
part hid is filled by code and marked in a separate mask. No picture model is involved.
usage: python cut.py <rig.json> <out-dir> [contact-sheet.png]      the rig names its picture, relative to the repository"""
import sys, json, os, hashlib, math, tempfile
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgops import *
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OFF = [0, 0]      # left top of the figure in the enlarged picture; outlines are given in enlarged picture pixels


def poly(P, shape, soft=0.7):
    P = [(x - OFF[0], y - OFF[1]) for x, y in P]
    m = Image.new('L', (shape[1] * 2, shape[0] * 2), 0)
    ImageDraw.Draw(m).polygon([(2 * x, 2 * y) for x, y in P], fill=255)
    m = np.asarray(m.resize((shape[1], shape[0]), Image.BOX)).astype(np.float32) / 255
    return gauss(m, soft) if soft else m


def spline(P, n=14):
    """Catmull-Rom through the points."""
    P = np.array(P, float)
    if len(P) < 3:
        return np.stack([np.linspace(P[0][i], P[-1][i], n) for i in (0, 1)], 1)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            o.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [P[-1]])


def line_mask(P, w, shape, taper=0.0):
    """soft mask of a drawn line of width w (thinner towards both ends if taper)."""
    q = spline([(x - OFF[0], y - OFF[1]) for x, y in P])
    im = Image.new('L', (shape[1] * 2, shape[0] * 2), 0)
    d = ImageDraw.Draw(im)
    n = len(q)
    q = np.vstack([q[:-1] + (q[1:] - q[:-1]) * t for t in (0, 0.25, 0.5, 0.75)]).reshape(4, -1, 2).transpose(1, 0, 2).reshape(-1, 2)
    n = len(q)
    for i, (x, y) in enumerate(q):
        u = i / max(1, n - 1)
        r = w * (1 - taper * abs(2 * u - 1) ** 2)
        d.ellipse([2 * x - r, 2 * y - r, 2 * x + r, 2 * y + r], fill=255)
    return gauss(np.asarray(im.resize((shape[1], shape[0]), Image.BOX)).astype(np.float32) / 255, 0.7)


def rowfill(rgb, known, region, slope=0.0, axis='x', smooth=5, take=8, ink=46):
    """Fill region along rows (or columns) from the known pixels at both ends of the gap; slope = dy/dx of the rows."""
    if axis == 'y':
        return rowfill(rgb.transpose(1, 0, 2), known.T, region.T, slope, 'x', smooth, take, ink).transpose(1, 0, 2)
    h, w = known.shape
    ys, xs = np.where(region)
    if not len(ys):
        return rgb
    y0, y1, x0, x1 = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)
    out = np.zeros_like(rgb)
    wt = np.zeros((h, w), np.float32)
    X = np.arange(w)
    lit = known & (rgb.max(2) > ink)      # drawn outlines are not a colour to spread
    for c0 in range(int(y0 - abs(slope) * (x1 - x0)) - 2, int(y1 + abs(slope) * (x1 - x0)) + 3):
        yy = np.clip(np.round(c0 + slope * (X - x0)).astype(int), 0, h - 1)
        k = known[yy, X]
        r = region[yy, X] & ~k
        if not r.any():
            continue
        ki = np.where(lit[yy, X])[0]
        row = rgb[yy, X]
        for xx in np.split(np.where(r)[0], np.where(np.diff(np.where(r)[0]) > 1)[0] + 1):
            a, b = (xx[0], xx[-1])
            L = ki[ki < a][-take:]
            R_ = ki[ki > b][:take]
            L = L[L > a - 45]
            R_ = R_[R_ < b + 45]
            if not len(L) and (not len(R_)):
                continue
            cl = row[L].mean(0) if len(L) else row[R_].mean(0)
            cr = row[R_].mean(0) if len(R_) else row[L].mean(0)
            t = ((xx - a + 1) / (b - a + 2))[:, None]
            out[yy[xx], xx] = cl * (1 - t) + cr * t
            wt[yy[xx], xx] = 1
    need = region & ~known
    f = rgb.copy()
    have = wt > 0
    f[have] = out[have]
    hole = need & ~have
    if hole.any():
        g = bleed(f, lit | have, 60)
        f[hole] = g[hole]
    if smooth:
        b = gauss(f * (need | known)[..., None], smooth) / np.maximum(gauss((need | known).astype(np.float32), smooth), 0.001)[..., None]
        k = 0.35 if axis == 'x' else 0.35
        f[need] = (f * k + b * (1 - k))[need]
    return f


def big(p):
    """4x enlargement, kept beside the temp files because it is the same for every run"""
    k = os.path.join(tempfile.gettempdir(), 'mesh4x-' + hashlib.sha256(open(p, 'rb').read() + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'imgops.py'), 'rb').read()).hexdigest()[:20] + '.npy')
    if not os.path.exists(k):
        np.save(k, enlarge4(Image.open(p)))
    return np.load(k).astype(np.float32)


def build(spec, src_png, out):
    raw = open(src_png, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    if spec.get('source_sha256') and spec['source_sha256'] != sha:
        raise ValueError('source picture changed')
    full = big(src_png)
    os.makedirs(out, exist_ok=True)
    ys, xs = np.where(full[..., 3] > 30)
    x0, y0 = (max(0, xs.min() - 60), max(0, ys.min() - 40))
    OFF[:] = [int(x0), int(y0)]
    x4 = full[y0:ys.max() + 40, x0:xs.max() + 60]
    H, W = x4.shape[:2]
    ink = np.array(spec.get('ink', [26, 21, 28]), np.float32)
    meta = {'canvas': list(full.shape[1::-1]), 'source_sha256': sha, 'layers': {}}
    L = {}
    M = {k: np.maximum.reduce([poly(v['poly'], (H, W))] + [poly(q, (H, W)) for q in v.get('more', [])]) for k, v in spec['layers'].items() if 'poly' in v}
    for k, v in spec['layers'].items():
        if k in M and v.get('grow', 3):
            M[k] = gauss(dilate(M[k], v.get('grow', 3)), 0.6)      # an outline set on the line art takes the whole line along
    order = spec['order']
    for name, v in spec['layers'].items():
        rgb = x4[..., :3].copy()
        sa = x4[..., 3] / 255
        drawn = np.zeros((H, W), np.float32)
        m = M[name].copy() if name in M else np.zeros((H, W), np.float32)
        for q in v.get('minus', []):
            m = np.minimum(m, 1 - (M[q] if isinstance(q, str) else poly(q, (H, W))))
        for q in v.get('bright', []):      # a light part over dark cloth: its light pixels inside a loose outline, with their dark rim
            z = poly(q['poly'], (H, W)) > 0.5
            lit = z & (rgb.max(2) > q.get('min', 118)) & (sa > 0.9)
            lit = erode(dilate(lit, 6), 6)
            m = np.maximum(m, gauss((dilate(lit, q.get('rim', 7)) & z).astype(np.float32), 0.7))
            M[name] = np.maximum(M[name], m) if name in M else m
        a = m * sa
        known = a > 0.9
        g = v.get('keep_off', 0)
        if g:      # pixels close to a part that lies above belong to the outline of that part
            for q in v.get('minus', []):
                known &= ~dilate((M[q] if isinstance(q, str) else poly(q, (H, W))) > 0.5, g.get(q if isinstance(q, str) else '', g.get('*', 3)) if isinstance(g, dict) else g)
            a = np.where(known | (a <= 0.9), a, 0) if v.get('drop_rim', 1) else a
        for f in v.get('fill', []):
            t = f['op']
            if t in ('row', 'col'):
                r = poly(f['poly'], (H, W), 0.7)
                r = r * (1 - (M[f['not']] if 'not' in f else 0))
                reg = (r > 0.02) & ~known
                new = rowfill(rgb, known, reg, f.get('slope', 0), 'x' if t == 'row' else 'y', f.get('smooth', 5), f.get('take', 8), f.get('ink', 46))
                w = reg[..., None]
                rgb = np.where(w, new, rgb)
                add = np.where(reg, r, 0)
                drawn = np.maximum(drawn, add)
                a = np.maximum(a, add)
                known = known | reg & (r > 0.9)
            elif t == 'poly':
                r = poly(f['poly'], (H, W), f.get('soft', 0.7))
                r = r * ~known if f.get('under') else r
                rgb = rgb * (1 - r[..., None]) + np.array(f['rgb'], np.float32) * r[..., None]
                drawn = np.maximum(drawn, r)
                a = np.maximum(a, r)
                known |= r > 0.9
            elif t == 'copy':      # what the hidden place most likely looked like: the same material a little further on in the same picture
                dx, dy = f['by']
                yy, xx = np.mgrid[0:H, 0:W]
                y_, x_ = (np.clip(yy - dy, 0, H - 1), np.clip(xx - dx, 0, W - 1))
                r = poly(f['poly'], (H, W), 0.7)
                free = sa > 0.9
                for q in v.get('minus', []):
                    free &= ~(dilate((M[q] if isinstance(q, str) else poly(q, (H, W))) > 0.5, 6))
                reg = (r > 0.02) & ~known & free[y_, x_]
                rgb = np.where(reg[..., None], x4[y_, x_, :3], rgb)
                add = np.where(reg, r, 0)
                drawn = np.maximum(drawn, add)
                a = np.maximum(a, add)
                known = known | reg & (r > 0.9)
            elif t == 'line':
                r = line_mask(f['pts'], f.get('w', 8) / 2, (H, W), f.get('taper', 0)) * f.get('k', 1.0)
                c = np.array(f.get('rgb', ink), np.float32)
                rgb = rgb * (1 - r[..., None]) + c * r[..., None]
                drawn = np.maximum(drawn, r)
                if not f.get('inside'):
                    a = np.maximum(a, r)
            elif t == 'clear':
                r = poly(f['poly'], (H, W))
                a = a * (1 - r)
                drawn = drawn * (1 - r)
                known &= r < 0.5
            elif t == 'cap':      # a round end under a joint, so that nothing opens when it turns
                yy, xx = np.mgrid[0:H, 0:W]
                d = np.hypot(xx + OFF[0] - f['c'][0], yy + OFF[1] - f['c'][1])
                r = np.clip(f['r'] - d + 0.5, 0, 1)
                reg = (r > 0.02) & ~known
                new = bleed(rgb, known & (rgb.max(2) > f.get('ink', 46)), 60) if 'rgb' not in f else np.broadcast_to(np.array(f['rgb'], np.float32), rgb.shape)
                rgb = np.where(reg[..., None], new, rgb)
                e = np.clip(1 - np.abs(d - f['r'] + f.get('w', 8) / 2) / (f.get('w', 8) / 2) + 0.3, 0, 1) * (r > 0) * ~known
                if f.get('rim', 1):
                    rgb = rgb * (1 - e[..., None]) + ink * e[..., None]
                add = np.where(reg, r, 0)
                drawn = np.maximum(drawn, add)
                a = np.maximum(a, add)
                known |= add > 0.9
            else:
                raise ValueError(t)
        n_ = v.get('heal', 7)
        if n_:      # close slits that the outlines above left open
            on = a > 0.6
            cl = erode(dilate(on, n_), n_) | on
            inside = erode(cl, 3)
            new = inside & (a < 0.97) | cl & ~on
            g_ = bleed(rgb, a > 0.97, 14)
            rgb = np.where(new[..., None], g_, rgb)
            a = np.where(inside, 1, np.maximum(a, cl & ~on))
            drawn = np.maximum(drawn, new)
        if v.get('one_piece'):      # slivers that lie apart from the figure are rims of the part that was taken away
            lb, n = label(a > 0.3)
            if n > 1:
                c_ = np.bincount(lb.ravel())
                c_[0] = 0
                a = np.where(dilate(lb == c_.argmax(), 2), a, 0)
                drawn = np.where(a > 0, drawn, 0)
        rgb = bleed(rgb, a > 0.75, 5) if (a > 0.75).any() else rgb
        o = np.dstack([rgb, a * 255]).round().clip(0, 255).astype(np.uint8)
        ys, xs = np.where(o[..., 3] > 0)
        x0, y0, x1, y1 = (max(0, xs.min() - 3), max(0, ys.min() - 3), min(W, xs.max() + 4), min(H, ys.max() + 4))
        L[name] = o
        Image.fromarray(o[y0:y1, x0:x1]).save(f'{out}/{name}.png', optimize=True)
        Image.fromarray((drawn[y0:y1, x0:x1] * 255).round().astype(np.uint8)).save(f'{out}/{name}.filled.png', optimize=True)
        meta['layers'][name] = {'at': [int(x0) + OFF[0], int(y0) + OFF[1]], 'size': [int(x1 - x0), int(y1 - y0)], 'pixels': int((o[..., 3] > 127).sum()), 'filled_pixels': int(((drawn > 0.5) & (o[..., 3] > 127)).sum()), 'sha256': hashlib.sha256(open(f'{out}/{name}.png', 'rb').read()).hexdigest()}
    c = np.zeros((H, W, 4), np.float32)
    for k in order:
        c = over(c, L[k])
    d = np.abs(flat(c).astype(int) - flat(x4).astype(int)).max(2)
    fig = x4[..., 3] > 127
    meta['rest_recompose'] = {'figure_pixels': int(fig.sum()), 'pixels_off_by_more_than_40': int((d > 40).sum()), 'share': round(float((d > 40).sum() / fig.sum()), 5)}
    with open(f'{out}/layers.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(meta, f, indent=1)
        f.write('\n')
    return (x4, L, c, d, meta)


def sheet(x4, L, c, d, order, path):
    ys, xs = np.where(x4[..., 3] > 60)
    b = (max(0, ys.min() - 20), ys.max() + 20, max(0, xs.min() - 20), xs.max() + 20)
    cr = lambda q: q[b[0]:b[1], b[2]:b[3]]
    dd = np.dstack([np.clip(d * 3, 0, 255)] * 3).astype(np.uint8)
    T = [cr(flat(x4)), cr(flat(c)), cr(dd)] + [cr(flat(L[k], (200, 120, 200))) for k in order]
    n = 5
    while len(T) % n:
        T.append(np.zeros_like(T[0]))
    im = np.vstack([np.hstack(T[i:i + n]) for i in range(0, len(T), n)])
    im = Image.fromarray(im)
    s = 1800 / im.width
    im.resize((1800, int(im.height * s)), Image.LANCZOS).save(path)

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    r = build(spec, os.path.join(ROOT, spec['source']), sys.argv[2])
    print(spec['direction'], json.dumps(r[4]['rest_recompose']), {k: v['filled_pixels'] for k, v in r[4]['layers'].items()})
    if len(sys.argv) > 3:
        sheet(*r[:4], spec['order'], sys.argv[3])
