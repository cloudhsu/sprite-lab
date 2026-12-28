"""The slash of every direction of one run: the 8 exposures of the shared timeline, and a preview with 30 pictures per second.
usage: python render.py <run folder with rigs/ layers/ motion.json> <out-dir> [N,NE,...] [--smooth <dir for full size in-between pictures>]"""
import sys, os, json, hashlib, argparse
import numpy as np
from PIL import Image
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import rig
V = rig.V
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
LAYER_LAB = os.path.join(ROOT, 'sprite-layer-lab')
COMPOSITES = os.path.join(LAYER_LAB, 'research', 'experiments', 'R051', 'composites', 'INTEGRATED')
DIRECTIONS = 'N NE E SE S SW W NW'.split()
# id, ms on screen (the Layer Lab timeline), moment of our motion that is shown
EXPO = [('F01', 90, 0), ('F02', 90, 140), ('F03', 140, 270), ('F04', 65, 365), ('F05', 65, 415), ('F06', 95, 490), ('F07', 110, 620), ('F08', 90, 0)]
TOTAL, SMOOTH, FPS = (745, 23, 30)
SS, N = (2, 1254)      # drawn at twice the size and averaged down; output canvas


def body_box(a):
    ys, xs = np.where(a > 127)
    return (xs.min(), ys.min(), xs.max(), ys.max())


def place(R, K, d, layer_root):
    """one scale and one position per direction: hair top to lowest sole as tall as the Layer figure, feet on the same spot"""
    f1, f2 = (np.asarray(Image.open(f'{layer_root}/{d}/{q}.png').convert('RGBA'))[..., 3] for q in ('F01', 'F02'))
    top = np.where((f1 > 127).any(1))[0][0]
    sole = np.where((f2 > 127).any(1))[0][-1]
    H = sole - top
    feet = f2[sole - int(H * 0.1):sole + 1]
    xs = np.where((feet > 127).any(0))[0]
    cx = (xs[0] + xs[-1]) / 2
    o = R.pose(rig.track(K['keys'], 0), None)
    body = {k: v for k, v in o.items() if k not in ('sword', 'hand', 'fore', 'upper', 'plate')}
    im = R.draw(body, (1700, 1700), 1.0, V(0, 0), [k for k in R.order if k in body])[..., 3]
    x0, y0, x1, y1 = body_box(im)
    h = y1 - y0
    ft = im[y1 - int(h * 0.1):y1 + 1]
    xs = np.where((ft > 127).any(0))[0]
    mx = (xs[0] + xs[-1]) / 2
    s = H / h
    return dict(scale=float(s), origin=[float(cx - mx * s), float(sole - y1 * s)], layer_body_height=int(H), layer_sole_y=int(sole), layer_feet_x=float(cx))


def frame(R, K, t, pl):
    P = rig.track(K['keys'], t)
    o = R.pose(P, rig.lag(K, t) if 0 < t < 745 else None)
    im = R.draw(o, (N * SS, N * SS), pl['scale'] * SS, V(*pl['origin']) * SS, rig.order_at(K, R.spec, t))
    a = im[..., 3:] / 255
    p = np.concatenate([im[..., :3] * a, im[..., 3:]], -1)
    p = p.reshape(N, SS, N, SS, 4).mean((1, 3))
    p[..., :3] /= np.maximum(p[..., 3:] / 255, 0.0001)
    L = R.last
    to = lambda q: [round(float(v), 2) for v in np.asarray(q) * pl['scale'] + np.array(pl['origin'])]
    return (p.round().clip(0, 255).astype(np.uint8), dict(S=to(L['S']), E=to(L['E']), W=to(L['W']), G=to(L['G']), TIP=to(L['TIP'])))


def run(a):
    run_dir, out, d, smooth_dir = a
    keys = json.load(open(f'{run_dir}/motion.json', encoding='utf-8'))
    K = keys[d]
    R = rig.load(run_dir, d, keys)
    pl = place(R, K, d, COMPOSITES)
    os.makedirs(f'{out}/frames/{d}', exist_ok=True)
    os.makedirs(f'{out}/previews', exist_ok=True)
    rec = dict(direction=d, canvas=[N, N], total_ms=TOTAL, placement=pl, borrowed_layers=R.borrowed, exposures=[], smooth=[])
    f1 = None
    for q, ms, t in EXPO:
        im, j = f1 if q == 'F08' else frame(R, K, t, pl)      # the last exposure is the first one again
        f1 = f1 or (im, j)
        p = f'{out}/frames/{d}/{q}.png'
        Image.fromarray(im).save(p, optimize=True)
        rec['exposures'].append(dict(id=q, duration_ms=ms, at_ms=t, file=f'{q}.png', sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), joints=j))
    small = []
    for i in range(SMOOTH):
        t = i * 1000 / FPS
        im, j = frame(R, K, t, pl)
        rec['smooth'].append(dict(i=i, at_ms=round(t, 2), joints=j))
        small.append(half(im))
        if smooth_dir:
            os.makedirs(f'{smooth_dir}/{d}', exist_ok=True)
            Image.fromarray(im).save(f'{smooth_dir}/{d}/{i:02d}.png')
    small.append(half(f1[0]))
    ms = [round((i + 1) * 1000 / FPS) - round(i * 1000 / FPS) for i in range(SMOOTH)] + [420]
    small[0].save(f'{out}/previews/{d}.png', save_all=True, append_images=small[1:], duration=ms, loop=0, disposal=1, blend=0, optimize=True)
    with open(f'{out}/frames/{d}/sequence.json', 'w', encoding='utf-8', newline='\n') as f:
        f.write(compact(rec))
    return (d, round(pl['scale'], 4))


def half(im):
    """627 px version for the preview, colours weighted by alpha"""
    a = im[..., 3:].astype(np.float32) / 255
    p = np.concatenate([im[..., :3] * a, a * 255], -1).reshape(N // 2, 2, N // 2, 2, 4).mean((1, 3))
    p[..., :3] /= np.maximum(p[..., 3:] / 255, 0.0001)
    return Image.fromarray(p.round().clip(0, 255).astype(np.uint8))


def compact(o, ind=0, width=190):
    """JSON with short things kept on one line"""
    s = json.dumps(o, ensure_ascii=False)
    if len(s) + ind <= width or not isinstance(o, (dict, list)):
        return s + ('\n' if ind == 0 else '')
    pad, end = (' ' * (ind + 1), ' ' * ind)
    if isinstance(o, dict):
        s = '{\n' + ',\n'.join(pad + json.dumps(k, ensure_ascii=False) + ': ' + compact(v, ind + 1, width) for k, v in o.items()) + '\n' + end + '}'
    else:
        s = '[\n' + ',\n'.join(pad + compact(v, ind + 1, width) for v in o) + '\n' + end + ']'
    return s + ('\n' if ind == 0 else '')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('run')
    p.add_argument('out')
    p.add_argument('directions', nargs='?')
    p.add_argument('--smooth')
    a = p.parse_args()
    ds = a.directions.split(',') if a.directions else [d for d in DIRECTIONS if os.path.exists(f'{a.run}/rigs/{d}.json')]
    with Pool(min(4, len(ds))) as pool:
        for r in pool.imap_unordered(run, [(a.run, a.out, d, a.smooth) for d in ds]):
            print(*r, flush=True)


if __name__ == '__main__':
    main()
