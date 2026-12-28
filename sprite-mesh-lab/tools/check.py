"""Measured checks of one run: lengths, rest recomposition, see-through spots, purple rims, cloth colour of sleeve against body.
Pixels are counted, nothing here says whether the art is good. usage: python check.py <run folder> <result.json>"""
import sys, os, json
import numpy as np
from PIL import Image
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgops import label
from render import LAYER_LAB, COMPOSITES, DIRECTIONS, compact


def lab(c):
    c = np.asarray(c, float) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92) @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]])
    c = c / np.array([0.9505, 1, 1.089])
    f = np.where(c > 0.008856, np.cbrt(c), 7.787 * c + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def cloth(im):
    """mean Lab of the blue-black cloth in one layer: bluish, neither outline nor metal"""
    p = im[im[..., 3] > 250][:, :3].astype(int)
    r, g, b = p.T
    k = (b > r + 3) & (b - r < 70) & (p.max(1) > 48) & (p.max(1) < 125) & (np.abs(r - g) < 26)
    return (lab(p[k]).mean(0), int(k.sum())) if k.sum() > 400 else (None, int(k.sum()))


def rims(a):
    """purple rim pixels: at the edge zone, clearly more red and blue than green"""
    q = a.astype(int)
    r, g, b, al = (q[..., 0], q[..., 1], q[..., 2], q[..., 3])
    return int(((al > 200) & (r - g > 22) & (b - g > 45) & (b > 95)).sum())


def slits(a):
    """see-through spots wholly inside the figure, 3 to 400 pixels"""
    ys, xs = np.where(a[..., 3] > 127)
    s = a[ys.min() - 2:ys.max() + 3, xs.min() - 2:xs.max() + 3, 3]
    L, n = label(s < 100)
    edge = set(np.unique(np.concatenate([L[0], L[-1], L[:, 0], L[:, -1]])))
    c = np.bincount(L.ravel())
    return [int(v) for i, v in enumerate(c) if i and i not in edge and (3 <= v <= 400)]


def one(a):
    run, d = a
    E = f'{COMPOSITES}/{d}'
    r = {}
    rd = lambda p: np.asarray(Image.open(p).convert('RGBA'))
    seq = json.load(open(f'{run}/frames/{d}/sequence.json', encoding='utf-8'))
    G = lambda j, p, q: float(np.hypot(*np.array(j[p]) - np.array(j[q])))
    J = [x['joints'] for x in seq['exposures'] + seq['smooth']]
    r['lengths_px'] = {k: dict(min=round(min(v), 2), max=round(max(v), 2)) for k, v in dict(upper_arm=[G(j, 'S', 'E') for j in J], forearm=[G(j, 'E', 'W') for j in J], sword=[G(j, 'G', 'TIP') for j in J]).items()}
    m = json.load(open(f'{run}/layers/{d}/layers.json'))
    r['rest_recompose'] = m['rest_recompose']
    r['filled_share'] = round(sum((v['filled_pixels'] for v in m['layers'].values())) / sum((v['pixels'] for v in m['layers'].values())), 4)
    mine = [rd(f'{run}/frames/{d}/F{i:02d}.png') for i in range(1, 9)]
    lay = [rd(f'{E}/F{i:02d}.png') for i in range(1, 9)]
    r['purple_rim_pixels_8_exposures'] = dict(layer=sum(map(rims, lay)), mesh=sum(map(rims, mine)))
    r['slits_8_exposures'] = dict(layer=[slits(x) for x in lay], mesh=[slits(x) for x in mine])
    # sleeve against body, each measured in the picture that holds it
    rec = json.load(open(f'{E}/F03.json', encoding='utf-8'))['layers']
    arm, body = (np.zeros((0, 4), np.uint8), np.zeros((0, 4), np.uint8))
    for q in rec:
        im = rd(os.path.join(LAYER_LAB, q['source'].replace('evidence/', 'research/'))).reshape(-1, 4)
        im = im[im[:, 3] > 250]
        if 'RIGHT' in q['id']:
            arm = np.vstack([arm, im])
        elif 'BODY' in q['id'] or 'ORIGINAL' in q['id']:
            body = np.vstack([body, im])
    a1, n1 = cloth(arm[None])
    b1, n2 = cloth(body[None])
    src = f'{run}/layers/SW' if seq['borrowed_layers'] else f'{run}/layers/{d}'
    a2, n3 = cloth(rd(f'{src}/upper.png'))
    b2, n4 = cloth(rd(f'{run}/layers/{d}/torso.png'))
    de = lambda p, q: None if p is None or q is None else round(float(np.linalg.norm(p - q)), 1)
    r['sleeve_body_colour_difference_deltaE76'] = dict(layer=de(a1, b1), mesh=de(a2, b2), pixels=[n1, n2, n3, n4])
    return (d, r)

def main():
    run, res = sys.argv[1:3]
    ds = [d for d in DIRECTIONS if os.path.exists(f'{run}/frames/{d}')]
    with Pool(4) as p:
        R = dict(p.map(one, [(run, d) for d in ds]))
    with open(res, 'w', encoding='utf-8', newline='\n') as f:
        f.write(compact(R, width=170))
    for d in ds:
        r = R[d]
        n = [sum(map(len, r['slits_8_exposures'][k])) for k in ('layer', 'mesh')]
        print(d, r['lengths_px']['sword'], r['rest_recompose']['share'], r['filled_share'], r['purple_rim_pixels_8_exposures'], 'slits', n, r['sleeve_body_colour_difference_deltaE76'])


if __name__ == '__main__':
    main()
