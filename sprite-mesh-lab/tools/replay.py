"""Cut and draw one run again in a temporary folder and compare it with the saved pictures. Writes nothing into the run.
usage: python replay.py <run folder> [N,NE,...]
Another version of Pillow or numpy may round differently, so up to 2 of 255 levels of difference pass; the largest one is printed."""
import sys, os, json, shutil, subprocess, tempfile
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from render import DIRECTIONS, ROOT
LIMIT = 2


def read(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(int)


def biggest(a, b):
    """largest difference of two pictures, colour weighted by alpha; 255 if the sizes differ"""
    a, b = (read(a), read(b))
    if a.shape != b.shape:
        return 255
    pre = lambda q: np.concatenate([q[..., :3] * q[..., 3:] / 255, q[..., 3:]], -1)
    return float(np.abs(pre(a) - pre(b)).max())


def main():
    run = os.path.abspath(sys.argv[1])
    ds = sys.argv[2].split(',') if len(sys.argv) > 2 else [d for d in DIRECTIONS if os.path.exists(f'{run}/rigs/{d}.json')]
    motion = json.load(open(f'{run}/motion.json', encoding='utf-8'))
    need = list(dict.fromkeys(ds + [motion[d]['borrow']['dir'] for d in ds if 'borrow' in motion[d]]))
    bad = 0
    with tempfile.TemporaryDirectory(prefix='mesh-replay-') as tmp:
        shutil.copytree(f'{run}/rigs', f'{tmp}/rigs')
        shutil.copy(f'{run}/motion.json', tmp)
        for i in range(0, len(need), 4):
            jobs = [subprocess.Popen([sys.executable, f'{HERE}/cut.py', f'{tmp}/rigs/{d}.json', f'{tmp}/layers/{d}'], cwd=ROOT) for d in need[i:i + 4]]
            if any([j.wait() for j in jobs]):
                raise SystemExit('cutting failed')
        subprocess.check_call([sys.executable, f'{HERE}/render.py', tmp, tmp, ','.join(ds)], cwd=ROOT)
        for d in ds:
            layers = [f'layers/{d}/{n}' for n in sorted(os.listdir(f'{run}/layers/{d}')) if n.endswith('.png')]
            frames = [f'frames/{d}/F{i:02d}.png' for i in range(1, 9)]
            m = {n: biggest(f'{run}/{n}', f'{tmp}/{n}') for n in layers + frames}
            worst = max(m, key=m.get)
            bad += m[worst] > LIMIT
            print(d, 'PASS' if m[worst] <= LIMIT else 'FAIL', len(m), 'pictures, largest difference', round(m[worst], 2), worst if m[worst] else '', flush=True)
    raise SystemExit(1 if bad else 0)


if __name__ == '__main__':
    main()
