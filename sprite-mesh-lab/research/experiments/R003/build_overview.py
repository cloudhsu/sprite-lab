"""The key actions of R003 on one sheet: eight directions, three whole pictures each, flaws written under them. Pictures are only enlarged and put on one sole line.
usage: python build_overview.py <out.png>"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

RUN3 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(RUN3, '..', '..', '..', 'tools')))
import pose_source as ps
from story_art import *

ORDER = ['SE', 'E', 'NE', 'N', 'NW', 'W', 'SW', 'S']
SEL = json.load(open(os.path.join(RUN3, 'selection.json'), encoding='utf-8'))
TALL = 238      # hair to sole of every direction on the sheet


def clear(im):
    """without the faint mist that the picture model left round the figure (alpha under 60)"""
    a = im.getchannel('A').point(lambda v: round(min(1, max(0, (v - 60) / 140)) * 255))
    im.putalpha(a)
    return im


def cell(d, f, size, tall=TALL, floor=26, bg=STAGE):
    """one whole picture, the body centred and the sole on one line"""
    im, k = (clear(ps.picture(d, f)), tall / ps.tall(d))
    a = np.asarray(im)[..., 3] > 127
    y = ps.sole(im)
    xs = np.where(a[y - 60:y + 1].any(0))[0]
    cx, w, h = ((xs[0] + xs[-1]) / 2, *size)
    out = Image.new('RGBA', size, bg + (255,))
    full = im.convert('RGBa').resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).convert('RGBA')
    x0 = round(w / 2 - cx * k)
    sx = np.where(a.any(0))[0] * k      # sword may reach out: shift so that everything stays inside
    x0 += max(0, round(12 - (x0 + sx[0]))) - max(0, round(x0 + sx[-1] - (w - 12)))
    out.alpha_composite(full, (max(0, x0), max(0, h - floor - round(y * k))), (max(0, -x0), max(0, -(h - floor - round(y * k)))))
    return out.convert('RGB')


def main(dst):
    M, G, CW, CH = (44, 12, 322, 372)
    W = 2 * M + 3 * CW + 2 * G
    high = {d: 54 + CH + 62 + (40 if any(SEL['directions'][d]['note']) else 0) for d in ORDER}
    H = 300 + sum(high.values()) + 150
    im = Image.new('RGB', (W, H), PAPER)
    text(im, (M, 40), '2D 精靈圖研究｜單張原圖拆件動畫實驗', 28, TEAL)
    text(im, (M, 84), '八個方向的關鍵動作', 64, INK, 1)
    text(im, (M, 176), '每格都是 Pose 實驗室現成的整張圖，只放大、對齊腳底', 28, SUB)
    for i, p in enumerate(SEL['poses']):
        text(im, (M + i * (CW + G) + CW / 2, 236), p, 40, INK, 1, 'ma')
    y = 296
    for d in ORDER:
        s = SEL['directions'][d]
        text(im, (M + 2, y), f'{NAMES[d]} {d}', 36, TEAL, 1)
        for i in range(3):
            x = M + i * (CW + G)
            round_paste(im, cell(d, s['picks'][i], (CW, CH)), (x, y + 54), 16)
            text(im, (x + CW - 12, y + 62), s['picks'][i], 24, (118, 126, 124), anchor='ra')
            tag(im, (x, y + 64 + CH), SEL['scale'][s['level'][i]], 26, LEVEL[s['level'][i]], pad=(12, 5))
            text(im, (x + 2, y + 104 + CH), s['note'][i], 26, INK)
        y += high[d]
    n = [sum(l == k for d in ORDER for l in SEL['directions'][d]['level']) for k in ('ok', 'flaw', 'no')]
    text(im, (M, H - 118), f'24 張裡 {n[0]} 張可用、{n[1]} 張有瑕疵、{n[2]} 張不能用', 32, INK, 1)
    text(im, (M, H - 66), 'AI 看圖判讀，作者尚未驗收｜Mesh Lab R003', 26, SUB)
    im.save(dst, optimize=True)


if __name__ == '__main__':
    main(sys.argv[1])
