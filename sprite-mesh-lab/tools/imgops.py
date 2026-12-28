"""Image operations in numpy and Pillow only: clean enlargement, soft masks, colour bleed, small morphology."""
import numpy as np
from PIL import Image


def gauss(a, s):
    """Separable Gaussian blur with edge padding; a is H x W or H x W x C."""
    if s <= 0:
        return a.astype(np.float32)
    r = max(1, int(3 * s + 0.5))
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * s * s))
    k = (k / k.sum()).astype(np.float32)
    a = a.astype(np.float32)
    for ax in (0, 1):
        p = [(0, 0)] * a.ndim
        p[ax] = (r, r)
        b = np.pad(a, p, 'edge')
        n = a.shape[ax]
        o = np.zeros_like(a)
        for i, w in enumerate(k):
            s_ = [slice(None)] * a.ndim
            s_[ax] = slice(i, i + n)
            o += w * b[tuple(s_)]
        a = o
    return a


def shift_stack(a, pts):
    h, w = a.shape[:2]
    p = np.pad(a, [(1, 1), (1, 1)] + [(0, 0)] * (a.ndim - 2), 'edge')
    return [p[1 + dy:1 + dy + h, 1 + dx:1 + dx + w] for dx, dy in pts]
CROSS = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]
BOX = [(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1)]


def dilate(m, n=1, pts=None):
    for i in range(n):
        m = np.maximum.reduce(shift_stack(m, pts or (BOX if i % 2 else CROSS)))
    return m


def erode(m, n=1, pts=None):
    for i in range(n):
        m = np.minimum.reduce(shift_stack(m, pts or (BOX if i % 2 else CROSS)))
    return m


def bleed(rgb, m, n=12):
    """Colours run over the edge of mask m (bool), so that no foreign colour shows at a rim."""
    if not m.any():
        return rgb.astype(np.float32)
    ys, xs = (np.where(m.any(1))[0], np.where(m.any(0))[0])
    y0, y1, x0, x1 = (max(0, ys[0] - n - 1), ys[-1] + n + 2, max(0, xs[0] - n - 1), xs[-1] + n + 2)
    o = rgb[y0:y1, x0:x1].astype(np.float32).copy()
    k = m[y0:y1, x0:x1].copy()
    o[~k] = 0
    for _ in range(n):
        s = sum(shift_stack(o, BOX))
        w = sum(shift_stack(k.astype(np.float32), BOX))
        new = (w > 0) & ~k
        if not new.any():
            break
        o[new] = s[new] / w[new][:, None]
        k = k | new
    if not k.all():
        o[~k] = o[k].mean(0)
    f = np.empty(rgb.shape, np.float32)
    f[:] = o[k].mean(0)
    f[y0:y1, x0:x1] = o
    return f


def shock(a, n=4, sg=1.5, st=2.0, k=0.5):
    """Coherence shock filter: edges are pulled together along their own direction, so lines stay crisp after enlarging."""
    a = a.astype(np.float32).copy()
    for _ in range(n):
        g = a if a.ndim == 2 else a[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
        gx = np.gradient(g, axis=1)
        gy = np.gradient(g, axis=0)
        jxx, jxy, jyy = (gauss(gx * gx, st), gauss(gx * gy, st), gauss(gy * gy, st))
        th = 0.5 * np.arctan2(2 * jxy, jxx - jyy)
        x, y = (np.cos(th), np.sin(th))
        b = gauss(g, sg)
        bx = np.gradient(b, axis=1)
        by = np.gradient(b, axis=0)
        gvv = x * x * np.gradient(bx, axis=1) + 2 * x * y * np.gradient(bx, axis=0) + y * y * np.gradient(by, axis=0)
        w = np.clip(np.abs(gvv) / (np.percentile(np.abs(gvv), 90) * 0.25 + 1e-06), 0, 1) * k
        neg = gvv < 0
        if a.ndim == 3:
            w = w[..., None]
            neg = neg[..., None]
        a = a * (1 - w) + np.where(neg, dilate(a, 1, CROSS), erode(a, 1, CROSS)) * w
    return a


def resize(a, size, f=Image.LANCZOS):
    a = a.astype(np.float32)
    if a.ndim == 2:
        return np.asarray(Image.fromarray(a, 'F').resize(size, f))
    return np.stack([np.asarray(Image.fromarray(a[..., c], 'F').resize(size, f)) for c in range(a.shape[2])], -1)


def enlarge4(im, lo=60, hi=200):
    """RGBA uint8 -> 4x RGBA uint8. The faint mist round the source figure (alpha under lo) is dropped."""
    im = np.asarray(im.convert('RGBA')).astype(np.float32)
    a = np.clip((im[..., 3] - lo) / (hi - lo), 0, 1)
    c = bleed(im[..., :3], im[..., 3] > 170, 10)
    h, w = a.shape
    for f, n, k in ((2, 1, 0.3), (4, 2, 0.35)):
        c = np.clip(shock(np.clip(resize(c, (w * f, h * f)), 0, 255), n, k=k), 0, 255)
        a = np.clip(shock(np.clip(resize(a, (w * f, h * f)), 0, 1) * 255, n, k=k) / 255, 0, 1)
    return np.dstack([c, a * 255]).round().clip(0, 255).astype(np.uint8)


def over(dst, src):
    """Straight-alpha src over straight-alpha dst (uint8 or float 0..255), returns float32."""
    d, s = (dst.astype(np.float32), src.astype(np.float32))
    sa = s[..., 3:] / 255
    da = d[..., 3:] / 255
    oa = sa + da * (1 - sa)
    rgb = (s[..., :3] * sa + d[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-06)
    return np.concatenate([rgb, oa * 255], -1)


def flat(im, bg=(120, 150, 125)):
    im = im.astype(np.float32)
    a = im[..., 3:] / 255
    return (im[..., :3] * a + np.array(bg, np.float32) * (1 - a)).round().clip(0, 255).astype(np.uint8)


def label(m):
    """4-connected components of a bool mask (run based union-find); returns label image, count."""
    h, w = m.shape
    L = np.zeros((h, w), np.int32)
    par = [0]

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    prev = []
    for y in range(h):
        d = np.diff(np.concatenate([[0], m[y].astype(np.int8), [0]]))
        st, en = (np.where(d == 1)[0], np.where(d == -1)[0])
        cur = []
        j = 0
        for s, e in zip(st, en):
            l = 0
            for ps, pe, pl in prev:
                if pe > s and ps < e:
                    r = find(pl)
                    if l == 0:
                        l = r
                    elif r != l:
                        par[max(l, r)] = min(l, r)
                        l = min(l, r)
            if l == 0:
                l = len(par)
                par.append(l)
            cur.append((s, e, l))
            L[y, s:e] = l
        prev = cur
    root = np.array([find(i) for i in range(len(par))])
    u, inv = np.unique(root, return_inverse=True)
    return (inv[L] if u[0] == 0 else L, len(u) - 1)
