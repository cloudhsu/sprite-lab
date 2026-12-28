"""Drawing helpers for the pictures and films of the M series: text, tags, saved frames of both labs, and the cut-apart figure.
Everything shown comes from saved frames or from the layers of a run; nothing is painted here but text, lines and frames."""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import rig
from render import COMPOSITES, EXPO, ROOT

LAB = os.path.dirname(HERE)
RUN = os.path.join(LAB, 'research', 'experiments', 'R002')
FONT = os.environ.get('MESH_FONT', '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc')
PAPER, INK, SUB, LINE = ((247, 244, 235), (27, 36, 48), (92, 100, 108), (212, 208, 194))
NAVY, TEAL, CUT = ((34, 45, 74), (28, 104, 92), (214, 78, 42))
STAGE = (203, 207, 202)
LEVEL = {'ok': (38, 118, 78), 'flaw': (166, 104, 16), 'no': (176, 48, 44)}
NAMES = {'SE': '東南', 'E': '東', 'NE': '東北', 'N': '北', 'NW': '西北', 'W': '西', 'SW': '西南', 'S': '南'}
_fonts = {}


def font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size)
    return _fonts[size]


def text(im, xy, s, size, fill=INK, bold=0, anchor='la', gap=1.38):
    """one or several lines; bold is the width of the extra stroke, since the font has one weight"""
    g = ImageDraw.Draw(im)
    x, y = xy
    for i, line in enumerate(s.split('\n')):
        g.text((x, y + i * round(size * gap)), line, font=font(size), fill=fill, anchor=anchor, stroke_width=bold, stroke_fill=fill)
    return y + len(s.split('\n')) * round(size * gap)


def width(s, size, bold=0):
    return font(size).getlength(s) + 2 * bold


def tag(im, xy, s, size, fill, anchor='l', pad=(20, 9), ink=(255, 255, 255)):
    w, h = (width(s, size, 1) + 2 * pad[0], size + 2 * pad[1])
    x = xy[0] - (w if anchor == 'r' else w / 2 if anchor == 'm' else 0)
    ImageDraw.Draw(im).rounded_rectangle([x, xy[1], x + w, xy[1] + h], h / 4, fill=fill)
    text(im, (x + pad[0], xy[1] + pad[1] - size * .08), s, size, ink, 1)
    return x + w


def frame(kind, d, i):
    """saved exposure i (1 to 8), RGBA, of 'layer' (Layer Lab R051) or 'mesh' (this lab R002)"""
    return Image.open(f'{COMPOSITES}/{d}/F{i:02d}.png' if kind == 'layer' else f'{RUN}/frames/{d}/F{i:02d}.png').convert('RGBA')


def premultiplied(im, size, box=None, f=Image.LANCZOS):
    return im.convert('RGBa').resize(size, f, box=box).convert('RGBA')


def window(im, centre, scale, size, bg=STAGE):
    """cut of a 1254 canvas round centre, scaled; may reach over the edge"""
    w, h = size
    pad = 800
    big = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad))
    big.paste(im, (pad, pad))
    x, y = (centre[0] + pad - w / 2 / scale, centre[1] + pad - h / 2 / scale)
    cut = premultiplied(big, (w, h), (x, y, x + w / scale, y + h / scale), Image.LANCZOS if scale < 1 else Image.BICUBIC)
    if bg is None:
        return cut
    out = Image.new('RGBA', (w, h), bg + (255,))
    out.alpha_composite(cut)
    return out.convert('RGB')


def round_paste(im, pic, xy, r=22):
    m = Image.new('L', (pic.width * 2, pic.height * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, pic.width * 2 - 1, pic.height * 2 - 1], r * 2, fill=255)
    im.paste(pic, xy, m.resize(pic.size, Image.LANCZOS))


def hair(im):
    """middle of the white hair, the one mark that both labs draw alike; used to look at the same spot of the body in both"""
    a = np.asarray(im).astype(np.float32)
    p = a[..., :3]
    m = ((a[..., 3] > 250) & (p.min(2) > 175) & (p.max(2) - p.min(2) < 34)).astype(np.float32)
    k = np.ones(90) / 90
    for ax in (0, 1):
        m = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), ax, m)
    return np.array(np.unravel_index(m.argmax(), m.shape))[::-1].astype(float)


class Puppet:
    """the layers of one direction, drawn at any size from the 4x picture"""

    def __init__(s, d, run=RUN):
        s.d, s.keys = (d, json.load(open(f'{run}/motion.json', encoding='utf-8')))
        s.K = s.keys[d]
        s.R = rig.load(run, d, s.keys)
        s.seq = json.load(open(f'{run}/frames/{d}/sequence.json', encoding='utf-8'))
        s.run = run
        s.layers = json.load(open(f'{run}/layers/{d}/layers.json'))['layers']

    def pose(s, t):
        return s.R.pose(rig.track(s.K['keys'], t), rig.lag(s.K, t) if 0 < t < 745 else None), rig.order_at(s.K, s.R.spec, t)

    def draw(s, t, size, scale, at, about=(812, 1010)):
        """moment t; the picture point `about` lands on `at`"""
        o, order = s.pose(t)
        im = s.R.draw(o, size, scale, np.array(at, float) - np.array(about, float) * scale, order)
        return Image.fromarray(im.round().astype(np.uint8))

    def apart(s, k, size, scale, at, away, about=(812, 1010), only=None, sticker=7):
        """rest pose with every layer moved by k times its way out, each with a paper edge and a soft shadow"""
        o, order = s.pose(0)
        out = Image.new('RGBA', size)
        o0 = np.array(at, float) - np.array(about, float) * scale
        for q in order:
            if only and q not in only:
                continue
            v = np.array(away.get(q, (0, 0)), float) * k
            im = Image.fromarray(s.R.draw({q: o[q]}, size, scale, o0 + v * scale, [q]).round().astype(np.uint8))
            if sticker and k > 0 and im.getbbox():
                w = sticker * min(1, k * 1.4)
                b = im.getbbox()
                b = (max(0, b[0] - 48), max(0, b[1] - 48), min(size[0], b[2] + 48), min(size[1], b[3] + 48))        # the edge and the shadow end inside this
                a = im.crop(b).getchannel('A')
                e = a.filter(ImageFilter.MaxFilter(2 * max(1, round(w)) + 1)).filter(ImageFilter.GaussianBlur(1.2))
                sh = Image.new('RGBA', a.size, (40, 40, 52, 0))
                sh.putalpha(e.filter(ImageFilter.GaussianBlur(7)).point(lambda x: int(x * .28 * min(1, k * 1.4))))
                out.alpha_composite(shifted(sh, 3, 7), b[:2])
                w_ = Image.new('RGBA', a.size, (255, 255, 255, 0))
                w_.putalpha(e)
                out.alpha_composite(w_, b[:2])
            out.alpha_composite(im)
        return out

    def filled(s, size, scale, at, about=(812, 1010), away=None, k=0, only=None):
        """what was not in the picture and was filled in by code, as a red veil over the same places"""
        o, order = s.pose(0)
        out = Image.new('RGBA', size)
        o0 = np.array(at, float) - np.array(about, float) * scale
        for q in order:
            if q not in s.layers or (only and q not in only):
                continue
            m = Image.open(f'{s.run}/layers/{s.d}/{q}.filled.png')
            p = s.layers[q]['at']
            v = np.array((away or {}).get(q, (0, 0)), float) * k
            a = np.asarray(Image.open(f'{s.run}/layers/{s.d}/{q}.png'))[..., 3]
            m = Image.fromarray((np.minimum(np.asarray(m), a) * .72).astype(np.uint8))
            w, h = (max(1, round(m.width * scale)), max(1, round(m.height * scale)))
            red = Image.new('RGBA', (w, h), (222, 44, 44, 0))
            red.putalpha(m.resize((w, h), Image.LANCZOS))
            x, y = ((np.array(p) + v) * scale + o0).round().astype(int)
            out.paste(red, (int(x), int(y)), red.getchannel('A'))
        return out


def shifted(im, dx, dy):
    out = Image.new('RGBA', im.size)
    out.paste(im, (dx, dy))
    return out


def dashes(im, a, b, fill=CUT, w=4, on=14, off=11):
    g = ImageDraw.Draw(im)
    a, b = (np.array(a, float), np.array(b, float))
    n = np.linalg.norm(b - a)
    if n < 1:
        return
    u = (b - a) / n
    x = 0
    while x < n:
        p, q = (a + u * x, a + u * min(n, x + on))
        g.line([tuple(p), tuple(q)], fill=fill, width=w)
        x += on + off


def ring(im, c, r, fill=CUT, w=7, part=1.0):
    """circle drawn up to `part` of its round, smooth edge"""
    k = 3
    s = int(r * 2 + 4 * w)
    m = Image.new('RGBA', (s * k, s * k))
    ImageDraw.Draw(m).arc([2 * w * k, 2 * w * k, (s - 2 * w) * k, (s - 2 * w) * k], -90, -90 + 360 * part, fill=fill + (255,), width=w * k)
    m = m.resize((s, s), Image.LANCZOS)
    im.paste(m, (round(c[0] - s / 2), round(c[1] - s / 2)), m)


def verdicts():
    return json.load(open(f'{RUN}/verdicts.json', encoding='utf-8'))['directions']


def numbers():
    return json.load(open(f'{RUN}/measurements.json', encoding='utf-8'))


def fastest(p, lo=300, hi=500):
    """moment of the main slash at which the tip of the blade moves fastest, ms"""
    T = np.arange(lo, hi + 1, 2.0)
    tip = []
    for t in T:
        p.pose(t)
        tip.append(p.R.last['TIP'].copy())
    v = np.hypot(*np.diff(np.array(tip), axis=0).T)
    return float(T[v.argmax()] + 1)


def ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def spring(x):
    """out with a small overshoot"""
    x = min(1.0, max(0.0, x))
    return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2
