"""Side by side film: Layer Lab R051 against this lab, same body height, same clock. Needs ffmpeg and a font with Chinese characters.
First render the in-between pictures: python render.py <run> <run> --smooth <smooth dir>
usage: python build_video.py <run folder> <smooth dir> <file.mp4> [preview]      with "preview" only a few stills are written"""
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import COMPOSITES
W, H, FPS = (1920, 1080, 60)
BG, INK, SUB = ((203, 207, 202), (30, 34, 40), (92, 98, 104))
FONT = os.environ.get('MESH_FONT', '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc')
F = lambda s: ImageFont.truetype(FONT, s)
D = [('SE', '東南'), ('E', '東'), ('NE', '東北'), ('N', '北'), ('NW', '西北'), ('W', '西'), ('SW', '西南'), ('S', '南')]
VERDICT = {}
MS = [90, 90, 140, 65, 65, 95, 110, 90]
PH = ['平常持劍', '抬肘蓄力', '舉劍過頭', '前踏啟斬', '主斬', '隨揮', '收劍', '回到站姿']
TOTAL = 745
COL = {'ok': (38, 118, 78), 'flaw': (176, 112, 20), 'no': (176, 48, 44)}
CLOSE = dict(SE=3, E=5, NE=2, S=2, N=2, SW=5, W=5, NW=2)
SC = 0.84
REST, LOOPS, STEP, ZOOM = (420, 3, 480, 1700)      # ms: pause after a slash, slashes at full speed, one exposure, close-up


def verdicts(run):
    return json.load(open(f'{run}/verdicts.json', encoding='utf-8'))['directions']


def rgba(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)


def exposure(t):
    s = 0
    for i, m in enumerate(MS):
        s += m
        if t < s:
            return i
    return 7


class Dir:

    def __init__(s, d, run, smooth):
        s.d = d
        s.L = [rgba(f'{COMPOSITES}/{d}/F{i:02d}.png') for i in range(1, 9)]
        s.M = [rgba(f'{run}/frames/{d}/F{i:02d}.png') for i in range(1, 9)]
        s.S = [rgba(f'{smooth}/{d}/{i:02d}.png') for i in range(23)]
        s.seq = json.load(open(f'{run}/frames/{d}/sequence.json', encoding='utf-8'))
        b = [np.where(q[..., 3].max(0) > 60)[0][[0, -1]] for q in s.L + s.S + s.M]
        s.cx = (min((x[0] for x in b)) + max((x[1] for x in b))) / 2

    def view(s, a, cx, cy, sc, w, h):
        """cut of the 1254 canvas round (cx, cy), scaled, on the ground colour"""
        x0, y0 = (cx - w / 2 / sc, cy - h / 2 / sc)
        p = a.copy()
        p[..., :3] = p[..., :3] * (p[..., 3:] / 255) + np.array(BG, np.float32) * (1 - p[..., 3:] / 255)
        im = Image.fromarray(p[..., :3].round().clip(0, 255).astype(np.uint8))
        pad = 700
        c = Image.new('RGB', (1254 + 2 * pad, 1254 + 2 * pad), BG)
        c.paste(im, (pad, pad))
        return c.resize((w, h), Image.LANCZOS if sc < 1 else Image.BICUBIC, box=(x0 + pad, y0 + pad, x0 + pad + w / sc, y0 + pad + h / sc))


def frame_base(d, name, note, k):
    im = Image.new('RGB', (W, H), BG)
    g = ImageDraw.Draw(im)
    v = VERDICT[d]
    g.rectangle([0, 0, W, 86], fill=(241, 242, 238))
    g.text((36, 20), f'{name}\u3000{d}', font=F(42), fill=INK)
    g.text((300, 32), note, font=F(28), fill=SUB)
    g.text((W - 36, 32), f'{k}/8', font=F(28), fill=SUB, anchor='ra')
    g.line([(960, 86), (960, 1000)], fill=(168, 173, 168), width=2)
    g.text((480, 104), 'Layer 實驗室\u3000R051', font=F(34), fill=INK, anchor='ma')
    g.text((1440, 104), 'Mesh 實驗室\u3000' + ('自己這張圖＋西南的右臂和劍' if d == 'W' else '一張原圖剪開'), font=F(34), fill=INK, anchor='ma')
    g.rectangle([0, 1000, W, H], fill=(241, 242, 238))
    c = COL[v['level']]
    tw = g.textlength(v['tag'], font=F(34))
    g.rounded_rectangle([32, 1014, 32 + tw + 36, 1066], 10, fill=c)
    g.text((50, 1020), v['tag'], font=F(34), fill=(255, 255, 255))
    g.text((32 + tw + 60, 1022), v['why'], font=F(31), fill=INK)
    return im


def clip(a):
    k, d, name, run, smooth, out, only = a
    VERDICT.update(verdicts(run))
    q = Dir(d, run, smooth)
    y = 640
    pw, ph = (958, 850)
    views = {}

    def pane(kind, i):
        if (kind, i) not in views:
            views[kind, i] = q.view({'L': q.L, 'M': q.M, 'S': q.S}[kind][i], q.cx, y, SC, pw, ph)
        return views[kind, i]
    seg = []
    A = LOOPS * (TOTAL + REST)
    for f in range(round(A * FPS / 1000)):
        t = f * 1000 / FPS % (TOTAL + REST)
        t = min(t, TOTAL - 0.01) if t < TOTAL else -1
        seg.append(('原速，0.745 秒一刀。左邊 8 格，右邊補到每秒 30 格', ('L', exposure(t) if t >= 0 else 0), ('S', min(22, int(t * 30 / 1000 + 1e-06))) if t >= 0 else ('M', 0), None))
    for i in range(8):
        seg += [(f'逐格比\u3000F{i + 1:02d} {PH[i]}', ('L', i), ('M', i), None)] * round(STEP * FPS / 1000)
    z = CLOSE[d]
    seg += [(f'放大看肩膀和手肘\u3000F{z:02d} {PH[z - 1]}', ('L', z - 1), ('M', z - 1), 'zoom')] * round(ZOOM * FPS / 1000)
    cache = {}
    path = f'{out}/{k}_{d}.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(FPS), path]
    pr = None if only else subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n, key in enumerate(seg):
        if key not in cache:
            note, l, m, mode = key
            im = frame_base(d, name, note, k)
            if mode == 'zoom':
                j = q.seq['exposures'][z - 1]['joints']
                s2 = 2.0
                cm = np.array(j['S']) * 0.6 + np.array(j['E']) * 0.4
                im.paste(q.view(q.M[z - 1], cm[0], cm[1], s2, pw, ph - 6), (962, 150))
                cl = layer_centre(q.L[z - 1], q.M[z - 1], cm)
                im.paste(q.view(q.L[z - 1], cl[0], cl[1], s2, pw, ph - 6), (0, 150))
            else:
                im.paste(pane(*l), (0, 150))
                im.paste(pane(*m), (962, 150))
            cache[key] = np.asarray(im).tobytes()
        if pr:
            pr.stdin.write(cache[key])
    if only:
        [Image.frombytes('RGB', (W, H), v).save(f'{out}/p_{d}_{i:02d}.png') for i, (kk, v) in enumerate(cache.items()) if kk[3] or kk[1:3] in ((('L', 4), ('M', 4)),)]
    else:
        pr.stdin.close()
        if pr.wait():
            raise SystemExit('ffmpeg failed')
    return (path, len(seg))


def layer_centre(L, M, c):
    """the same spot of the body in the Layer figure: from the middle of the white hair in both"""

    def hair(a):
        p = a[..., :3]
        m = (a[..., 3] > 250) & (p.min(2) > 175) & (p.max(2) - p.min(2) < 34)
        k = np.ones(90) / 90
        r = m.astype(np.float32)
        r = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 0, r)
        r = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 1, r)
        return np.array(np.unravel_index(r.argmax(), r.shape))[::-1].astype(float)
    return np.asarray(c) + hair(L) - hair(M)


def ending(a):
    """all eight at once, Layer above, Mesh below"""
    run, smooth, out = a
    VERDICT.update(verdicts(run))
    Q = [Dir(d, run, smooth) for d, _ in D]
    path = f'{out}/9_all.mp4'
    loops = 3
    A = loops * (TOTAL + REST) + 900
    cache = {}
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(FPS), path], stdin=subprocess.PIPE)
    n = round(A * FPS / 1000)
    sm = {}

    def small(q, kind, i):
        if (q.d, kind, i) not in sm:
            sm[q.d, kind, i] = q.view({'L': q.L, 'M': q.M, 'S': q.S}[kind][i], q.cx, 640, 0.345, 238, 400)
        return sm[q.d, kind, i]
    for f in range(n):
        T = f * 1000 / FPS
        t = T % (TOTAL + REST) if T < loops * (TOTAL + REST) else TOTAL
        e = exposure(t) if t < TOTAL else 0
        s = min(22, int(t * 30 / 1000 + 1e-06)) if t < TOTAL else -1
        if (e, s) not in cache:
            im = Image.new('RGB', (W, H), BG)
            g = ImageDraw.Draw(im)
            g.rectangle([0, 0, W, 72], fill=(241, 242, 238))
            g.text((36, 16), '八個方向一起看', font=F(36), fill=INK)
            g.text((330, 24), '上排 Layer 實驗室 R051，下排 Mesh 實驗室', font=F(27), fill=SUB)
            for i, (q, (d, name)) in enumerate(zip(Q, D)):
                x = i * 240
                im.paste(small(q, 'L', e), (x + 1, 118))
                im.paste(small(q, 'S' if s >= 0 else 'M', max(s, 0)), (x + 1, 540))
                g.text((x + 120, 82), f'{name} {d}', font=F(28), fill=INK, anchor='ma')
                v = VERDICT[d]
                g.rounded_rectangle([x + 14, 962, x + 226, 1006], 9, fill=COL[v['level']])
                g.text((x + 120, 968), v['short'], font=F(26), fill=(255, 255, 255), anchor='ma')
            g.line([(0, 528), (W, 528)], fill=(168, 173, 168), width=2)
            g.text((960, 1030), '西向下排的右臂和劍借自西南向那張圖。判讀是 AI 看圖的結果，作者尚未驗收', font=F(26), fill=SUB, anchor='ma')
            cache[e, s] = np.asarray(im).tobytes()
        pr.stdin.write(cache[e, s])
    pr.stdin.close()
    pr.wait()
    return (path, n)

def main():
    run, smooth, dst = sys.argv[1:4]
    only = len(sys.argv) > 4
    out = dst + '.parts'
    os.makedirs(out, exist_ok=True)
    with Pool(4) as p:
        r = p.map(clip, [(i + 1, d, n, run, smooth, out, only) for i, (d, n) in enumerate(D)], chunksize=1)
    if only:
        return
    r.append(ending((run, smooth, out)))
    with open(f'{out}/list.txt', 'w', encoding='utf-8') as f:
        f.write(''.join(f"file '{os.path.abspath(x[0])}'\n" for x in r))
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{out}/list.txt', '-c', 'copy', '-movflags', '+faststart', dst])
    print(sum(x[1] for x in r), 'frames')


if __name__ == '__main__':
    main()
