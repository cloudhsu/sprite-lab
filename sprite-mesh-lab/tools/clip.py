"""The moving result of an experiment: every direction at true speed, then four times slower. 1280x720, 30 pictures per second, no sound.
Every experiment from M002 on ends with one of these (owner, 2026-12-28: the motion of each experiment has to be seen).
usage: python clip.py M002 <out.mp4>
       python clip.py M003 <out.mp4> <smooth dir of the first cut> <smooth dir of the final motion>      (multi.py writes both)
       python clip.py M004 <out.mp4> <dir of the trials of R002> <smooth dir of R004> <smooth dir of R005>      (R005/trial.py, multi.py, R005/figures.py)
       python clip.py M005 <out.mp4> <smooth dir of R005> <dir of tools/gaps.py for R006>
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

    def __init__(s, items, marks=(), notes=None):
        s.items, s.marks, s.notes = (items, marks, notes)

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
            if not fast and q.notes and u >= 0:
                n, c = q.notes[q.at(u)]
                tag(im, (x + w - 10, y + 10), n, 30, c, 'r', pad=(12, 6))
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


def shoulder(run, d, wide, up, down):
    """a still window round the way of the arm root, for looking at the shoulder"""
    import json
    j = [q['joints']['S'] for q in json.load(open(os.path.join(HERE_, '..', f'research/experiments/{run}/frames/{d}/sequence.json'), encoding='utf-8'))['smooth']]
    x, y = (sum(f(q[i] for q in j) for f in (min, max)) / 2 for i in (0, 1))
    return x - wide, y - up, x + wide, y + down


def m004(trials, before, after, loops=2, slow=2):
    GREY = (92, 100, 108)
    names = [('P0', '現在：硬片，跟 35%', CUT), ('P1', '硬片，繞領口轉', GREY), ('P2', '用網格軟彎', GREY), ('P3', '軟彎，手臂壓在上面', GREY), ('P4a', '照畫好的走，從領口算', GREY), ('P4b', '照畫好的走，蓋住肩頭', TEAL)]
    flat = lambda d, r: Sequence([((k + 1) * 1000 / 30, Image.open(f'{trials}/{d}/{r}/{k:02d}.png').convert('RGBA')) for k in range(23)])
    out = []
    a = [(6 + i % 3 * 638, 84 + i // 3 * 498, 632, 492, n, c, flat('SE', r)) for i, (r, n, c) in enumerate(names)]
    out.append(Page('一張圖，東南：動作不變，只換肩甲的規則', a, [shoulder('R002', 'SE', 215, 150, 145)] * 6, 4, loops, slow))
    ds = ('SE', 'E', 'NE', 'S')
    a = [(6 + i * 478, 84 + r * 498, 472, 492, f'{NAMES[d]}　{n}', c, flat(d, k)) for r, (k, n, c) in enumerate((('P0', '原本', CUT), ('P4b', '新規則', TEAL))) for i, d in enumerate(ds)]
    out.append(Page('一張圖，四個方向：上排原本，下排新規則', a, [shoulder('R002', d, 165, 150, 145) for _ in (0, 1) for d in ds], 4, loops, slow))
    ds = ('SE', 'E', 'NE', 'N', 'S')
    q = [{d: smooth(f, d) for d in ds} for f in (before, after)]
    a = [(6 + i * 382, 84 + r * 498, 376, 492, f'{NAMES[d]}　{n}', c, q[r][d]) for r, (n, c) in enumerate((('原本', CUT), ('新規則', TEAL))) for i, d in enumerate(ds)]
    out.append(Page('三張圖接起來（M003 的動作）：上排原本，下排新規則', a, [shoulder('R004', d, 135, 150, 145) for _ in (0, 1) for d in ds], 4, loops, slow))
    q = {d: smooth(after, d) for d in ORDER}
    a = [(6 + i % 4 * 478, 84 + i // 4 * 498, 472, 492, f'{NAMES[d]}' + ('　看不到這片肩甲' if d in ('NW', 'W', 'SW') else ''), GREY if d in ('NW', 'W', 'SW') else TEAL, q[d]) for i, d in enumerate(ORDER)]
    out.append(Page('八個方向：三張圖加新的肩甲規則', a, [box([q[d]]) for d in ORDER], 4, 3, 1))
    return out


def filled(folder, d):
    """R006: 23 pictures, 11 of them drawn ones"""
    import json
    t = json.load(open(f'{folder}/{d}/ticks.json'))
    q = smooth(folder, d, ())
    q.notes = [('補的', (92, 100, 108)) if 'made_from' in r else ('原圖', TEAL) for r in t]
    return q


def m005(three, eight_, loops=2, slow=1):
    GREY = (92, 100, 108)
    q = {d: filled(eight_, d) for d in ORDER}
    a = [(6 + i % 4 * 478, 84 + i // 4 * 498, 472, 492, NAMES[d], TEAL, q[d]) for i, d in enumerate(ORDER)]
    out = [Page('原本 8 格當關鍵圖，中間補 12 格', a, [box([q[d]]) for d in ORDER], 5, 3, 1)]
    for k in range(0, 8, 2):
        ds = ORDER[k:k + 2]
        v = {d: (eight('pose', d), smooth(three, d), q[d]) for d in ds}
        n = (('原本 8 格直接播', GREY), ('三張圖接起來（M004）', GREY), ('8 格加中間格', TEAL))
        a = [(6 + i * 638, 84 + r * 498, 632, 492, f'{NAMES[d]}　{n[i][0]}', n[i][1], v[d][i]) for r, d in enumerate(ds) for i in range(3)]
        out.append(Page('同樣的時間，三個版本', a, [box(v[d]) for d in ds for _ in range(3)], 5, loops, slow))
    return out


def m006(before, after, loops=2, slow=2):
    """R007: who covers whom at the shoulder; the drawn frames stand beside the old and the new order"""
    GREY = (92, 100, 108)
    q = {d: [eight('pose', d), smooth(before, d), smooth(after, d)] for d in ('SE', 'E')}
    n = (('原圖 8 格', GREY), ('原本：肩甲疊在最上面', CUT), ('新的：前臂蓋住肩甲', TEAL))
    out = []
    for title, where in (('手臂抬起來，誰蓋住誰（近看肩膀）', lambda d: shoulder('R004', d, 215, 170, 165)), ('同樣的動作，看全身', lambda d: box(q[d]))):
        a = [(6 + i * 638, 84 + r * 498, 632, 492, f'{NAMES[d]}　{n[i][0]}', n[i][1], q[d][i]) for r, d in enumerate(q) for i in range(3)]
        out.append(Page(title, a, [where(d) for d in q for _ in range(3)], 6, loops, slow))
    ds = ('SE', 'E', 'NE', 'N', 'S')
    v = {d: smooth(after if d in q else before, d) for d in ds}
    a = [(6 + i % 3 * 638, 84 + i // 3 * 498, 632, 492, NAMES[d] + ('' if d in q else '　順序本來就對，沒有改'), TEAL if d in q else GREY, v[d]) for i, d in enumerate(ds)]
    out.append(Page('看得見這片肩甲的五個方向', a, [shoulder('R004', d, 215, 170, 165) for d in ds], 6, loops, 1))
    return out


def scenes(name, args):
    return [(round(p.seconds, 3), p, p.seconds) for p in dict(M002=m002, M003=m003, M004=m004, M005=m005, M006=m006, FOUR=four)[name](*args)]


if __name__ == '__main__':
    s = scenes(sys.argv[1], sys.argv[3:])
    if sys.argv[2].endswith('.mp4'):
        print(film(s, sys.argv[2], 18), 'pictures', sum(q[0] for q in s), 'seconds')
    else:      # a folder: a few stills to look at
        os.makedirs(sys.argv[2], exist_ok=True)
        for i, (n, f, _) in enumerate(s):
            for t in (.15, .42, .6, n - 2.6, n - 1.75):
                f(t).save(f'{sys.argv[2]}/{i}-{t:05.2f}.png')
