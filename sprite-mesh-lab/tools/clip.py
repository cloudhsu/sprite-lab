"""The moving result of an experiment: every direction at true speed, then four times slower. 1280x720, 30 pictures per second, no sound.
Every experiment from M002 on ends with one of these (owner, 2026-12-28: the motion of each experiment has to be seen).
usage: python clip.py M002 <out.mp4>
       python clip.py M003 <out.mp4> <smooth dir of the first cut> <smooth dir of the final motion>      (multi.py writes both)
       python clip.py FOUR <out.mp4>      the same eight exposures in the Layer Lab, R002, the Pose Lab and R004"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE_ = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE_]
from cards import CUT, INK, LINE, PAPER, STAGE, SUB, TEAL, film, stills, tag, text
from four import KINDS, LABEL, ORDER, picture, pose_place, ps
from story_art import NAMES

W, H, N = (1920, 1080, 1254)
TOTAL, REST = (745, 420)
MS = [90, 90, 140, 65, 65, 95, 110, 90]


class Sequence:
    """pictures with the moment at which each one ends; marks are the moments when the source picture changes"""

    def __init__(s, items, marks=()):
        s.items, s.marks = (items, marks)

    def at(s, t):
        """t < 0: standing between two slashes"""
        if t < 0:
            return 0
        for i, (end, _) in enumerate(s.items):
            if t < end - .01:
                return i
        return len(s.items) - 1


def smooth(folder, d, marks=(130, 398, 610)):
    return Sequence([((k + 1) * 1000 / 30, Image.open(f'{folder}/{d}/{k:02d}.png').convert('RGBA')) for k in range(23)], marks)


def key_pictures(d, picks):
    """whole pictures of the Pose Lab, switched directly: ready 385 ms, main slash 160 ms, recovery 200 ms"""
    k, dx, dy = pose_place(d)
    f = lambda q: ps.picture(d, q).convert('RGBa').transform((N, N), Image.AFFINE, (1 / k, 0, -dx / k, 0, 1 / k, -dy / k), Image.BICUBIC).convert('RGBA')
    return Sequence([(385, f(picks[0])), (545, f(picks[1])), (745, f(picks[2]))], (385, 545))


def box(seqs):
    b = [i.getchannel('A').point(lambda v: 255 * (v > 60)).getbbox() for s in seqs for _, i in s.items]
    return min(q[0] for q in b), min(q[1] for q in b), max(q[2] for q in b), max(q[3] for q in b)


class Page:
    """cells: [(x, y, w, h, label, colour of the label, Sequence)], all drawn at one scale; a cell of the same direction shares its place with the others"""

    def __init__(s, title, cells, places, number, loops=3, slow=2):
        s.title, s.cells, s.number, s.loops, s.slow = (title, cells, number, loops, slow)
        s.scale = min(min((w - 16) / (b[2] - b[0]), (h - 74) / (b[3] - b[1])) for (x, y, w, h, *_), b in zip(cells, places))
        s.view = []
        for (x, y, w, h, _, _, q), b in zip(cells, places):
            cx, base = ((b[0] + b[2]) / 2, b[3])
            v = []
            for _, im in q.items:
                c = im.convert('RGBa').transform((w, h), Image.AFFINE, (1 / s.scale, 0, cx - w / 2 / s.scale, 0, 1 / s.scale, base - (h - 10) / s.scale), Image.BICUBIC if s.scale > .7 else Image.BILINEAR, fillcolor=(0, 0, 0, 0)) if s.scale > .7 else small(im, (w, h), s.scale, cx, base)
                bg = Image.new('RGBA', (w, h), STAGE + (255,))
                bg.alpha_composite(c.convert('RGBA'))
                v.append(bg.convert('RGB'))
            s.view.append(v)
        s.cycle = (TOTAL + REST) / 1000
        s.seconds = s.loops * s.cycle + s.slow * (TOTAL * 4 + REST) / 1000

    def __call__(s, t):
        fast = t < s.loops * s.cycle
        if fast:
            u = t % s.cycle * 1000
        else:
            u = (t - s.loops * s.cycle) % ((TOTAL * 4 + REST) / 1000) * 1000
            u = u / 4 if u < TOTAL * 4 else TOTAL + 1
        u = u if u < TOTAL else -1
        im = Image.new('RGB', (W, H), PAPER)
        text(im, (40, 18), s.title, 44, INK, 1)
        text(im, (W - 40, 26), ('原速' if fast else '慢四倍') + f'　M{s.number:03d}', 38, TEAL if fast else CUT, 1, 'ra')
        for (x, y, w, h, label, colour, q), v in zip(s.cells, s.view):
            im.paste(v[q.at(u)], (x, y))
            if label:
                tag(im, (x + 10, y + 10), label, 30, colour, pad=(12, 6))
            if not fast and any(m <= u < m + 34 for m in q.marks):
                ImageDraw.Draw(im).rectangle([x, y, x + w - 1, y + h - 1], outline=CUT, width=7)
                tag(im, (x + w - 10, y + 10), '換圖', 30, CUT, 'r', pad=(12, 6))
        return im


def small(im, size, k, cx, base):
    """cut and shrink in one go, averaging"""
    w, h = size
    pad = 900
    b = Image.new('RGBa', (N + 2 * pad, N + 2 * pad))
    b.paste(im.convert('RGBa'), (pad, pad))
    x, y = (cx - w / 2 / k + pad, base - (h - 10) / k + pad)
    return b.resize(size, Image.LANCZOS, box=(x, y, x + w / k, y + h / k))


def m002():
    import json
    sel = json.load(open(os.path.join(HERE_, '..', 'research/experiments/R003/selection.json'), encoding='utf-8'))['directions']
    q = {d: key_pictures(d, sel[d]['picks']) for d in ORDER}
    cells = [(6 + i % 4 * 478, 84 + i // 4 * 498, 472, 492, f'{NAMES[d]} {d}', TEAL, q[d]) for i, d in enumerate(ORDER)]
    return [Page('多圖關鍵幀：三張整張圖直接換', cells, [box([q[d]]) for d in ORDER], 2, 5, 3)]


def m003(first, final):
    out = []
    for part in (ORDER[:4], ORDER[4:]):
        a, b = ({d: smooth(f, d) for d in part} for f in (first, final))
        p = {d: box([a[d], b[d]]) for d in part}
        cells = [(6 + i * 478, 84 + r * 498, 472, 492, f'{NAMES[d]}　{n}', c, q[d]) for r, (q, n, c) in enumerate(((a, '對齊前', CUT), (b, '對齊後', TEAL))) for i, d in enumerate(part)]
        out.append(Page('換圖會不會跳：上排第一次剪開，下排頭和手對齊後', cells, [p[d] for _ in range(2) for d in part], 3))
    return out


def eight(kind, d, marks=()):
    e = np.cumsum(MS)
    return Sequence([(float(e[i]), picture(kind, d, i + 1)) for i in range(8)], marks)


def four(loops=3, slow=1):
    """two directions a page, one version a column"""
    out = []
    for k in range(0, 8, 2):
        q = {(d, v): eight(v, d) for d in ORDER[k:k + 2] for v in KINDS}
        cells = [(6 + i * 478, 84 + r * 498, 472, 492, f'{NAMES[d]}　{LABEL[v]}', TEAL if v == 'three' else (92, 100, 108), q[d, v]) for r, d in enumerate(ORDER[k:k + 2]) for i, v in enumerate(KINDS)]
        out.append(Page('同樣 8 格、同樣的停留時間，四個版本', cells, [box([q[d, v] for v in KINDS]) for d in ORDER[k:k + 2] for _ in KINDS], 3, loops, slow))
    return out


def scenes(name, args):
    return [(round(p.seconds, 3), p, p.seconds) for p in dict(M002=m002, M003=m003, FOUR=four)[name](*args)]


if __name__ == '__main__':
    s = scenes(sys.argv[1], sys.argv[3:])
    if sys.argv[2].endswith('.mp4'):
        print(film(s, sys.argv[2], 18), 'pictures', sum(q[0] for q in s), 'seconds')
    else:      # a folder: a few stills to look at
        os.makedirs(sys.argv[2], exist_ok=True)
        for i, (n, f, _) in enumerate(s):
            for t in (.15, .42, .6, n - 2.6, n - 1.75):
                f(t).save(f'{sys.argv[2]}/{i}-{t:05.2f}.png')
