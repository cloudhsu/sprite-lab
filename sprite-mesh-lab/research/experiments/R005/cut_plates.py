"""Takes the shoulder plate out of the pictures of R004 as a piece of its own and puts cloth where it lay. Everything else of R004 is used as it is.
usage: python cut_plates.py [SE-1,E-2,...]      writes plates/<direction>-<n>/{plate,body,upper}.png with .filled.png masks and plates.json"""
import hashlib
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

RUN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(RUN, '..', '..', '..', 'tools')))
sys.path.insert(0, RUN)
import drawn as dr
import pose_source as ps
from cut import ROOT, big
from imgops import bleed, dilate, erode, gauss, label

R4 = os.path.join(RUN, '..', 'R004')
PICTURES = {'SE': (1, 2, 3), 'E': (2, 3), 'NE': (1, 2, 3), 'N': (1, 2), 'S': (1, 2, 3)}
NOT_THE_EDGE = ('SE-2', 'E-2')      # here the coat reaches past the plate, so nothing has to be taken in
INK = np.array([26, 21, 28], np.float32)
WHY_NOT = {'E-1': '前臂蓋住半片肩甲，剪出來只有半片，維持R004的做法', 'N-3': '圖裡只露出一條邊，沒有整片肩甲', 'NW': '劍手在身體後面，看不到這片肩甲', 'W': '劍手在身體後面，看不到這片肩甲', 'SW': '劍手在身體後面，看不到這片肩甲'}


def canvas(p, at, shape):
    a = np.asarray(Image.open(p)).astype(np.float32)
    o = np.zeros((*shape, a.shape[2] if a.ndim == 3 else 1), np.float32)
    o[at[1]:at[1] + a.shape[0], at[0]:at[0] + a.shape[1]] = a if a.ndim == 3 else a[..., None]
    return o


def cloth_like(rgb):
    m = rgb.max(2)
    return (m > 44) & (m < 92) & (rgb[..., 2] > rgb[..., 0] + 5)


def one(d, i, marks):
    f = json.load(open(f'{R4}/rigs/{d}-{i}.json', encoding='utf-8'))['source'][-7:-4]
    m = marks[d][f]
    x4 = big(os.path.join(ROOT, ps.path(d, f)))
    H, W = x4.shape[:2]
    p = dr.plate(d, f, m)
    out = f'{RUN}/plates/{d}-{i}'
    os.makedirs(out, exist_ok=True)
    meta = json.load(open(f'{R4}/layers/{d}-{i}/layers.json', encoding='utf-8'))['layers']
    rec = {'frame': f, 'source': ps.path(d, f), 'layers': {}}

    def save(name, a, made, box=None):
        if box is None:
            ys, xs = np.where(a[..., 3] > 0)
            box = (xs.min() - 3, ys.min() - 3, xs.max() + 4, ys.max() + 4)
        x0, y0, x1, y1 = (int(v) for v in box)
        Image.fromarray(a[y0:y1, x0:x1].round().clip(0, 255).astype(np.uint8)).save(f'{out}/{name}.png', optimize=True)
        Image.fromarray((made[y0:y1, x0:x1] * 255).astype(np.uint8)).save(f'{out}/{name}.filled.png', optimize=True)
        rec['layers'][name] = {'at': [x0, y0], 'size': [x1 - x0, y1 - y0], 'pixels': int((a[..., 3] > 127).sum()), 'filled_pixels': int((made & (a[..., 3] > 127)).sum()), 'sha256': hashlib.sha256(open(f'{out}/{name}.png', 'rb').read()).hexdigest()}

    # the plate with its own outline
    dark = x4[..., :3].max(2) < 84
    ring = dilate(p, 9) & dark & (x4[..., 3] > 128)
    q = dilate(p, 2) | ring
    q = erode(dilate(q, 2), 3)
    q = gauss(q.astype(np.float32), 4) > .5      # no teeth where hair, collar or sleeve touched it
    al = np.minimum(gauss(q.astype(np.float32), .9), x4[..., 3] / 255)
    rgb = bleed(x4[..., :3], al > .6, 5)
    save('plate', np.dstack([rgb, al * 255]), np.zeros((H, W), bool))
    zone = dilate(p, 14)
    for name in ('body', 'upper'):
        L = meta[name]
        a = canvas(f'{R4}/layers/{d}-{i}/{name}.png', L['at'], (H, W))
        made = canvas(f'{R4}/layers/{d}-{i}/{name}.filled.png', L['at'], (H, W))[..., 0] > 127
        rgb, al = (a[..., :3], a[..., 3] / 255)
        yy, xx = np.mgrid[0:H, 0:W]
        near = np.hypot(xx - m['c'][0], yy - m['c'][1]) < 135
        grey = (rgb.max(2) >= 78) & (rgb[..., 2] - rgb[..., 0] < 16) & (rgb.min(2) > 60)      # plate colour, also where it had been spread into a fill
        light = ~dilate(p, 6) & (rgb.max(2) > 120) & ~made      # collar trim, skin and hair beside the plate stay
        light = dilate(light, 4) & ~dilate(p, 4)
        take = (al > .05) & (zone & ~light | near & grey & dilate(made, 3) & dilate(p, 70) if name == 'body' else zone & (grey | dilate(grey, 5)) | near & grey & dilate(p, 40))
        good = (al > .9) & ~take & cloth_like(rgb) & near
        if not good.any():
            good = (al > .9) & ~take & cloth_like(rgb)
        fill = gauss(bleed(rgb, good, 160), 9)
        new = np.where(take[..., None], fill, rgb)
        if name == 'body':      # where the plate stood out over the shoulder the cloth ends a little further in, with a drawn line
            solid = al > .5
            empty = dilate(~solid, 1)
            depth = np.full((H, W), 99, int)
            z = empty.copy()
            for k in range(1, 20):
                n = dilate(z, 1)
                depth[n & ~z] = k
                z = n
            rim = dilate(p, 12) & dilate(~solid & dilate(p, 11), 18) & (f'{d}-{i}' not in NOT_THE_EDGE)      # only where the plate itself was the edge of the figure
            off = rim & ((depth <= 7) | ~solid)
            al = np.where(off, 0, al)
            al = np.where(rim, np.minimum(gauss(al, .8), al), al)
            edge = dilate(al < .5, 8) & (al > 0) & rim
            t = gauss(edge.astype(np.float32), .8)[..., None] * rim[..., None]
            new = new * (1 - t) + INK * t
            take = take | edge
            lb, n = label(al > .3)      # no slivers
            if n > 1:
                c = np.bincount(lb.ravel())
                c[0] = 0
                al = np.where(dilate(lb == c.argmax(), 2), al, 0)
        a = np.dstack([bleed(new, al > .6, 3) if name == 'body' else new, al * 255])
        x0, y0 = L['at']
        save(name, a, (made | take) & (al > 0), (x0, y0, x0 + L['size'][0], y0 + L['size'][1]))
    return rec


def main():
    marks = json.load(open(f'{RUN}/marks/marks.json', encoding='utf-8'))
    want = sys.argv[1].split(',') if len(sys.argv) > 1 else [f'{d}-{i}' for d, v in PICTURES.items() for i in v]
    path = f'{RUN}/plates/plates.json'
    all_ = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {'left_as_in_R004': WHY_NOT, 'pictures': {}}
    with Pool(4) as pool:
        done = pool.starmap(one, [(k.split('-')[0], int(k.split('-')[1]), marks) for k in want], 1)
    for k, r in zip(want, done):
        all_['pictures'][k] = r
        print(k, {n: (v['pixels'], v['filled_pixels']) for n, v in all_['pictures'][k]['layers'].items()}, flush=True)
    from render import compact
    with open(path, 'w', encoding='utf-8', newline='\n') as h:
        h.write(compact(all_))


if __name__ == '__main__':
    main()
