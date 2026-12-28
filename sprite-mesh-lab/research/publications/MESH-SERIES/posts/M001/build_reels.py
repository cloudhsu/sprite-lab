"""The vertical film of M001 (1080x1920, 30 pictures per second, 24 s). 120 beats per minute: every cut and every slash sits on a beat.
usage: python build_reels.py <out.mp4 without sound> [--stills dir t,t,...]      sound: build_reels_sound.py, both together: make_reels.py"""
import functools
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(LAB, 'tools'), os.path.join(LAB, '..', 'tools'), HERE]
from story_art import *
from build_pictures import AWAY, CLOSE
import add_cover_logo
import cut

W, H, FPS, LONG = (1080, 1920, 30, 24.0)
TOP, X0 = (262, 56)      # nothing that matters above 250, below 1530, or close to the right edge low down
RINGS = {'E': ((6, 11), 34), 'S': ((36, 0), 34)}      # seam seen from the middle of the close-up, canvas pixels
# (moment, direction or group) of every slash; the blade is fastest exactly there
HITS = [(8.0, 'SE'), (9.0, 'SE'), (10.5, 'E'), (11.5, 'NE'), (13.0, 'N NW SW S'), (17.0, 'W'), (19.0, 'STEP'), (21.0, 'ALL'), (22.0, 'ALL'), (23.0, 'ALL')]
SAY = {'N': '手臂被身體擋住', 'NW': '手臂藏在頭後面', 'SW': '上臂是補畫的', 'S': '不能朝鏡頭砍'}


@functools.lru_cache(None)
def puppet(d):
    p = Puppet(d)
    p.hit = fastest(p)
    return p


def swing(d, t, hits):
    """moment of the slash of direction d at film time t; rest pose between slashes"""
    p = puppet(d)
    for h in hits:
        u = (t - h) * 1000 + p.hit
        if 0 < u < 745:
            return round(u, 1)
    return 0.0


@functools.lru_cache(None)
def closeup(kind, d):
    i, k = CLOSE[d]
    j = puppet(d).seq['exposures'][i - 1]['joints']
    c = np.array(j['S']) * k + np.array(j['E']) * (1 - k)
    L, S = (frame('layer', d, i), frame('mesh', d, i))
    return (L, c + hair(L) - hair(S)) if kind == 'layer' else (S, c)


@functools.lru_cache(None)
def west():
    full = cut.big(os.path.join(ROOT, puppet('W').R.spec['source'])).round().astype(np.uint8)
    return Image.fromarray(full)


def base(bg=PAPER):
    return Image.new('RGB', (W, H), bg)


def put(im, fig, xy=(0, 0)):
    im.paste(fig, xy, fig)


def head(im, s, t, fill=INK, size=88, sub=None, y=TOP):
    k = ease(t / .2)
    text(im, (X0 - round((1 - k) * 60), y), s, size, fill, 2, gap=1.25)
    if sub:
        text(im, (X0, y + size * 1.32 * len(s.split('\n'))), sub, 46, SUB if im.getpixel((5, 5)) == PAPER else (190, 198, 210))


def seam(im, t):
    """two pairs of close-ups, two seconds each"""
    d = 'E' if t < 2 else 'S'
    u = t % 2
    head(im, '同一刀，看肩膀接縫', 1, size=88)
    s = (2.75 if d == 'E' else 2.5) * (1 + .05 * u)
    for r, (kind, name, col) in enumerate((('layer', 'Layer　分開產圖再疊', CUT), ('mesh', 'Mesh　一張圖剪開', TEAL))):
        pic, c = closeup(kind, d)
        y, h = ((420, 590), (1026, 894))[r]
        a = window(pic, (c[0], c[1] + (h / 2 - 300) / s), s, (W, h))
        o, rad = RINGS[d]
        k = ease((u - (.22 if r == 0 else .72)) / .28)
        if k > 0:
            ring(a, (W / 2 + o[0] * s, 300 + o[1] * s), rad * s, col, 9, k)
        im.paste(a, (0, y))
        tag(im, (X0 - 16, y + 496), name, 50, col, pad=(24, 12))


def doll(im, t):
    """one picture, ten pieces, the hidden places, and the slash"""
    size, at = ((W, 1400), (550, 660))      # the stage begins at y 380
    if t < 7.0:
        k = 0 if t < 5 else spring((t - 5) / .5)
        big = .84
        f = puppet('SE').apart(k, size, big, at, AWAY, sticker=8) if k else puppet('SE').draw(0, size, big, at)
        put(im, f, (0, 380))
        if t >= 6:
            v = puppet('SE').filled(size, big, at, away=AWAY, k=1)
            v.putalpha(v.getchannel('A').point(lambda x, q=ease((t - 6) / .3): int(x * q)))
            put(im, v, (0, 380))
        if t < 5:
            head(im, '他只有一張現成的圖', t - 4)
        elif t < 6:
            head(im, '剪成 10 塊', t - 5, CUT, 104)
        else:
            head(im, '補上被擋住的地方', t - 6, (190, 34, 34), sub='紅色是程式補的，沒有再產圖')
        return
    k = ease((t - 7) / .5)
    big, x = (.84 + (.61 - .84) * k, 550 - 48 * k)
    if t < 7.5:
        f = puppet('SE').apart(max(0.0, 1 - ease((t - 7) / .4)), size, big, (x, 660), AWAY, sticker=8)
    else:
        f = puppet('SE').draw(swing('SE', t, (8.0, 9.0)), size, big, (x, 660))
    put(im, f, (0, 380))
    head(im, '繞著關節轉，自己揮砍', t - 7, size=84)


def good(im, t):
    d, h = ('E', 10.5) if t < 11 else ('NE', 11.5)
    im.paste(STAGE, (0, 420, W, H))
    put(im, puppet(d).draw(swing(d, t, (h,)), (W, 1200), .74, (380 if d == 'E' else 420, 680)), (0, 420))
    head(im, '3 個方向可用', 1, LEVEL['ok'], 104)
    x = X0
    for q, at in (('SE', 0), ('E', 0), ('NE', 11)):
        if t >= at:
            x = tag(im, (x, 1540), f'{NAMES[q]}', 52, LEVEL['ok'] if q == d else (120, 136, 128), pad=(24, 12)) + 16


def flawed(im, t):
    head(im, '4 個有瑕疵', t - 12, LEVEL['flaw'], 104)
    w, h = (484, 566)
    for i, d in enumerate(('N', 'NW', 'SW', 'S')):
        x, y = (X0 - 20 + (i % 2) * (w + 28), 424 + (i // 2) * (h + 22))
        c = Image.new('RGB', (w, h), STAGE)
        p = puppet(d)
        s = p.seq['placement']['scale'] * .76
        put(c, p.draw(swing(d, t, (13.0,)), (w, h), s, (w / 2 + {'N': 20, 'NW': 40, 'SW': 60, 'S': -30}[d], 306), about=p.R.J['HIP']))
        ImageDraw.Draw(c).rectangle([0, h - 82, w, h], fill=LEVEL['flaw'])
        text(c, (w / 2, h - 70), SAY[d], 44, (255, 255, 255), 1, 'ma')
        tag(c, (14, 14), NAMES[d], 38, NAVY, pad=(18, 9))
        round_paste(im, c, (x, y))


def lost(im, t):
    red = LEVEL['no']
    if t < 16:
        head(im, '西：單張圖做不到', t - 14, red, 100, '原圖只畫到劍尖，沒有右手和劍柄')
        pic, s = (west(), .9)
        f = premultiplied(pic, (round(pic.width * s), round(pic.height * s)))
        x, y = (540 - round(803 * s), 1050 - round(1017 * s))
        put(im, f, (x, y))
        k = ease((t - 14.7) / .3)
        if k > 0:
            ring(im, (x + 782 * s, y + 1420 * s), 92, red, 10, k)
        return
    im.paste(STAGE, (0, 420, W, H))
    p = puppet('W')
    put(im, p.draw(swing('W', t, (17.0,)), (W, 1200), .78, (690, 690), about=p.R.J['HIP']), (0, 420))
    head(im, '借西南的手臂和劍，才揮得動', t - 16, INK, 74)
    tag(im, (X0, 1540), '借件，不算單張圖成功', 50, red, pad=(24, 12))


def shallow(im, t):
    """the 8 exposures of both, stopping on the main slash"""
    head(im, '還不夠：弓步比 Layer 淺', 1, size=78)
    at, i, z = (18.5, 1, .86)
    for n, d in ((1, 0), (2, .09), (3, .18), (4, .40), (5, .465)):
        if t >= at + d + .03:
            i = n
    for r, (kind, name, col) in enumerate((('layer', 'Layer', CUT), ('mesh', 'Mesh', TEAL))):
        f = frame(kind, 'SE', i)
        a = np.asarray(frame(kind, 'SE', 5))[..., 3] > 127
        sole = np.where(a.any(1))[0][-1]
        h = (530, 934)[r]
        c = window(f, (690, sole + (h / 2 - 496) / z), z, (W, h))
        if i == 5:
            feet = np.where(a[sole - 120:sole + 1].any(0))[0]
            k = ease((t - 19.0) / .25)
            x0, x1 = [540 + (v - 690) * z for v in (feet[0], feet[-1])]
            m, y = ((x0 + x1) / 2, 512)
            ImageDraw.Draw(c).line([m - (x1 - x0) / 2 * k, y, m + (x1 - x0) / 2 * k, y], fill=col, width=12)
        im.paste(c, (0, 420 + r * 566))
        tag(im, (X0 - 16, 440 + r * 566), name, 50, col, pad=(24, 12))


def compass(im, t):
    light = (244, 242, 233)
    c, r = ((540, 1030), (340, 346))
    for d, a in (('N', -90), ('NE', -45), ('NW', -135), ('E', 0), ('W', 180), ('SE', 45), ('SW', 135), ('S', 90)):
        p = puppet(d)
        k = ease((t - 20) / .35)
        x, y = (c[0] + r[0] * k * np.cos(np.radians(a)), c[1] + r[1] * k * np.sin(np.radians(a)))
        s = p.seq['placement']['scale'] * .47
        q = 460
        put(im, p.draw(swing(d, t, (21.0, 22.0, 23.0)), (q, q), s, (q / 2, q / 2), about=p.R.J['HIP']), (round(x - q / 2), round(y - q / 2)))
    logo = add_cover_logo.prepared_logo()
    put(im, logo, (c[0] - logo.width // 2, c[1] - logo.height // 2))
    head(im, '接縫乾淨了', t - 20, light, 104)
    text(im, (X0, 402), '弓步還太淺，西向還缺一張圖', 50, (190, 198, 210))
    if t >= 21:
        text(im, (540, 1540), 'AI 看圖判讀，作者尚未驗收', 44, light, 1, 'ma')
        text(im, (540, 1606), '2D 精靈圖研究｜單張原圖拆件動畫實驗-1', 38, (190, 198, 210), 0, 'ma')


SCENES = [(0, 4, seam, PAPER), (4, 10, doll, PAPER), (10, 12, good, PAPER), (12, 14, flawed, PAPER), (14, 18, lost, PAPER), (18, 20, shallow, PAPER), (20, 24.01, compass, (26, 36, 58))]


def picture(t):
    for a, b, f, bg in SCENES:
        if a <= t < b:
            im = base(bg)
            text(im, (X0, 200), 'AI 精靈圖實驗日誌 · Mesh Lab', 34, TEAL if bg == PAPER else (150, 205, 192))
            f(im, t)
            return im


def one(i):
    return picture(i / FPS).tobytes()


def main():
    if '--stills' in sys.argv:
        out, ts = sys.argv[sys.argv.index('--stills') + 1:][:2]
        os.makedirs(out, exist_ok=True)
        with Pool(4) as p:
            for t, b in zip(ts.split(','), p.imap(one, [round(float(t) * FPS) for t in ts.split(',')])):
                Image.frombytes('RGB', (W, H), b).save(f'{out}/{float(t):05.2f}.png')
        return
    dst = sys.argv[1]
    a, b = (int(x) for x in sys.argv[2].split(':')) if len(sys.argv) > 2 else (0, round(LONG * FPS))
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-g', '30', dst], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for q in p.imap(one, range(a, b), chunksize=4):
            pr.stdin.write(q)
    pr.stdin.close()
    if pr.wait():
        raise SystemExit('ffmpeg failed')
    print(b - a, 'pictures')


if __name__ == '__main__':
    main()
