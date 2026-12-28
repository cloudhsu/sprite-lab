"""The video diary of M001: cards before and after the side by side film of R002, 1280x720, no sound.
usage: python build_diary.py <side by side film, from tools/build_video.py> <out.mp4> [--stills dir]"""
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
from build_pictures import AWAY
from build_reels import closeup, puppet, swing
import add_cover_logo

W, H, FPS = (1920, 1080, 30)
X = 110


def put(im, fig, xy=(0, 0)):
    im.paste(fig, xy, fig)


def sheet(title, size=84):
    im = Image.new('RGB', (W, H), PAPER)
    text(im, (X, 54), '2D 精靈圖研究｜單張原圖拆件動畫實驗-1', 32, TEAL)
    text(im, (W - X, 54), 'Mesh Lab · M001', 32, TEAL, anchor='ra')
    ImageDraw.Draw(im).line([X, 112, W - X, 112], fill=LINE, width=2)
    if title:
        text(im, (X, 160), title, size, INK, 2)
    return im


def opening(t):
    im = sheet('')
    put(im, add_cover_logo.prepared_logo(), (X, 170))
    text(im, (X, 372), '一張現成的圖，\n剪開就能揮砍嗎？', 104, INK, 2, gap=1.3)
    text(im, (X, 690), 'R001、R002｜2026-12-28', 42, SUB)
    text(im, (X, 752), '這支影片就是這一篇日誌。', 42, SUB)
    tag(im, (X, 850), '作者尚未驗收', 42, NAVY, pad=(24, 12))
    k = spring((t - .8) / .7)
    put(im, apart('SE', round(k, 3), (W, H), .54, (1400, 560), 6) if t > .8 else puppet('SE').draw(0, (W, H), .54, (1400, 560)))
    return im


def question(t):
    im = sheet('這輪在試什麼')
    text(im, (X, 320), 'Layer 實驗室把手臂、肩甲和身體\n分開產圖，再疊起來。\n顏色和線條差一點，\n接縫就看得到補丁。', 48, INK, gap=1.45)
    text(im, (X, 660), '這輪改成：每個方向只拿\n一張現成的待機圖，剪開來動。', 48, TEAL, 1, gap=1.45)
    text(im, (X, 850), '沒有呼叫圖片模型。', 42, SUB)
    pic, c = closeup('layer', 'E')
    a = window(pic, c, 3.2, (890, 700))
    k = ease((t - 1.2) / .4)
    if k > 0:
        ring(a, (445 + 6 * 3.2, 350 + 11 * 3.2), 116, CUT, 8, k)
    tag(a, (24, 616), 'Layer R051　東向主斬', 38, NAVY, pad=(20, 10))
    round_paste(im, a, (920, 250))
    return im


@functools.lru_cache(8)
def apart(d, k, size, scale, at, sticker):
    return puppet(d).apart(k, size, scale, at, AWAY, sticker=sticker)


STEPS = [('挑一張現成的待機圖', '圖來自 Pose 實驗室，八個方向各一張'), ('剪成 10 塊', '輪廓壓著黑線剪，關節兩邊留重疊'), ('補上被擋住的地方', '紅色是程式補的，另外存成遮罩'), ('繞著關節轉', '劍和手臂不縮短，不逐格縮放')]


def method(t):
    im = sheet('怎麼做')
    n = 0 if t < 2 else 1 if t < 4 else 2 if t < 6.5 else 3
    for i, (a, b) in enumerate(STEPS):
        y = 320 + i * 160
        on = i == n
        ImageDraw.Draw(im).ellipse([X, y, X + 72, y + 72], fill=CUT if on else (196, 192, 178))
        text(im, (X + 36, y + 9), str(i + 1), 46, (255, 255, 255), 1, 'ma')
        text(im, (X + 104, y - 6), a, 54, INK if on else (150, 154, 158), 1 if on else 0)
        text(im, (X + 104, y + 66), b, 36, SUB if on else (176, 178, 178))
    size, at = ((W, H), (1330, 570))
    p = puppet('SE')
    if n == 0:
        f = p.draw(0, size, .54, at)
    elif n < 3:
        f = apart('SE', 1.0 if t > 3 else round(spring((t - 2) / .6), 3), size, .54, at, 7)
    elif t < 7:
        k = ease((t - 6.5) / .45)
        f = apart('SE', round(max(0.0, 1 - k), 3), size, .54 - .04 * k, (at[0], at[1] + 80 * k), 7)
    else:
        f = p.draw(swing('SE', t, (7.8, 9.2)), size, .5, (at[0], at[1] + 80))
    put(im, f)
    if n == 2:
        v = p.filled(size, .54, at, away=AWAY, k=1)
        v.putalpha(v.getchannel('A').point(lambda x, q=ease((t - 4) / .4): int(x * q)))
        put(im, v)
    return im


def guide(t):
    im = sheet('接下來怎麼看')
    rows = [('左邊 Layer，右邊 Mesh', '同一個方向、同樣高度、同樣 0.745 秒。'),
            ('原速那段，右邊看起來比較順', '一部分只是因為多補了中間格：左邊 8 格，右邊每秒 30 格。'),
            ('比接縫，看「逐格比」和「放大」', '那兩段兩邊都是同樣的 8 格。')]
    for i, (a, b) in enumerate(rows):
        y = 330 + i * 206
        ImageDraw.Draw(im).rounded_rectangle([X, y, X + 12, y + 140], 6, fill=CUT if i == 1 else TEAL)
        text(im, (X + 50, y - 4), a, 62, INK, 1)
        text(im, (X + 50, y + 84), b, 46, SUB)
    return im


def results(t):
    im = sheet('八個方向的結果')
    v = verdicts()
    say = {'SE': '接縫看不出來', 'E': '側面最適合', 'NE': '肩甲接得住', 'N': '手臂被身體擋住', 'NW': '手臂藏在頭後面', 'SW': '上臂是補畫的', 'S': '不能朝鏡頭砍', 'W': '沒畫右手和劍柄'}
    w, h = (204, 470)
    for i, d in enumerate(['SE', 'E', 'NE', 'N', 'NW', 'SW', 'S', 'W']):
        c = Image.new('RGB', (w, h), (255, 255, 251))
        f = frame('mesh', d, 5)
        a = np.asarray(f)[..., 3] > 100
        xs, ys = (np.where(a.any(0))[0], np.where(a.any(1))[0])
        c.paste(window(f, ((xs[0] + xs[-1]) / 2, ys[-1] - 150 / .37), .37, (w, 320)), (0, 0))
        tag(c, (10, 10), f'{NAMES[d]} {d}', 26, NAVY, pad=(12, 6))
        ImageDraw.Draw(c).rectangle([0, 320, w, 386], fill=LEVEL[v[d]['level']])
        text(c, (w / 2, 332), {'ok': '可用', 'flaw': '有瑕疵', 'no': '單張做不到'}[v[d]['level']], 36, (255, 255, 255), 1, 'ma')
        text(c, (w / 2, 410), say[d], 27, INK, 0, 'ma')
        round_paste(im, c, (X + i * (w + 9), 300), 18)
    text(im, (X, 820), '西向畫面裡的右臂和劍，是從西南那張圖借來的，不算單張圖成功。', 46, INK)
    text(im, (X, 900), '這是 AI 看圖的判讀，作者尚未驗收。', 46, SUB)
    return im


def limits(t):
    im = sheet('變好的，還不夠的')
    n = numbers()
    good = [n[d]['sleeve_body_colour_difference_deltaE76'] for d in n if n[d]['sleeve_body_colour_difference_deltaE76']['mesh'] < 4]
    rim = [sum(n[d]['purple_rim_pixels_8_exposures'][k] for d in n) for k in ('layer', 'mesh')]
    text(im, (X, 310), '變好', 52, LEVEL['ok'], 1)
    text(im, (X, 396), f'袖子和身體的色差，{len(good)} 個方向從\n{min(q["layer"] for q in good)}～{max(q["layer"] for q in good)} 降到 {min(q["mesh"] for q in good)}～{max(q["mesh"] for q in good)}。\n\n紫色邊像素，八個方向合計\n從 {rim[0]} 降到 {rim[1]}。\n\n西南和西的色差沒有明顯變好。', 44, INK, gap=1.42)
    text(im, (1010, 310), '還不夠', 52, LEVEL['no'], 1)
    text(im, (1010, 396), '弓步比 Layer 淺，轉不出新的角度。\n\n臉和手的細節比較少，\n來源圖比 Layer 的小。\n\n人物內部的小透空點沒有變少：\nLayer 38 處，這輪 54 處。', 44, INK, gap=1.42)
    ImageDraw.Draw(im).line([955, 320, 955, 900], fill=LINE, width=3)
    return im


def closing(t):
    im = sheet('要補什麼')
    text(im, (X, 320), '北、西北、西南、南、西：\n各一張看得到手臂的同方向圖。', 56, INK, 1, gap=1.4)
    text(im, (X, 520), '弓步要更深：\n前踏那一格換成第二張完整的圖。', 56, INK, 1, gap=1.4)
    text(im, (X, 730), '以上都還沒開始做。', 46, SUB)
    text(im, (X, 850), '契約、零件、每一步紀錄：Sprite Lab 的 sprite-mesh-lab/research', 38, SUB)
    text(im, (X, 910), '作者尚未驗收', 46, CUT, 1)
    logo = add_cover_logo.prepared_logo()
    put(im, logo, (W - X - logo.width, 850))
    put(im, puppet('SE').draw(swing('SE', t, (1.4, 3.0, 4.6)), (W, H), .46, (1390, 620)))
    return im


BEFORE, AFTER = ([(5, opening), (7, question), (10.5, method), (8, guide)], [(9, results), (9, limits), (7, closing)])


def one(a):
    f, t = a
    return globals()[f](t).tobytes()


def film(cards, dst, pool):
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    n = 0
    for s, f in cards:
        moving = {'opening': 1.7, 'question': 1.7, 'method': 99, 'closing': 99}.get(f.__name__, 0)      # after that the card stands still
        k = round(s * FPS)
        live = min(k, max(1, round(moving * FPS)))
        last = None
        for last in pool.imap(one, [(f.__name__, i / FPS) for i in range(live)], chunksize=4):
            pr.stdin.write(last)
        for _ in range(k - live):
            pr.stdin.write(last)
        n += k
    pr.stdin.close()
    if pr.wait():
        raise SystemExit('ffmpeg failed')
    return n


def main():
    if '--stills' in sys.argv:
        out = sys.argv[sys.argv.index('--stills') + 1]
        os.makedirs(out, exist_ok=True)
        for i, (n, t) in enumerate((('opening', 3), ('question', 3), ('method', 1), ('method', 3), ('method', 5), ('method', 7.8), ('guide', 1), ('results', 1), ('limits', 1), ('closing', 1.4))):
            globals()[n](t).save(f'{out}/{i}_{n}.png')
        return
    side, dst = sys.argv[1:3]
    with Pool(4) as p:
        n = film(BEFORE, dst + '.before.mp4', p), film(AFTER, dst + '.after.mp4', p)
    chain = ''.join(f'[{i}:v]fps=60,scale=1280:720:flags=lanczos,setsar=1,format=yuv420p[v{i}];' for i in range(3))
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', dst + '.before.mp4', '-i', side, '-i', dst + '.after.mp4', '-filter_complex', chain + '[v0][v1][v2]concat=n=3:v=1[v]',
                           '-map', '[v]', '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-movflags', '+faststart', '-map_metadata', '-1', dst])
    for x in ('.before.mp4', '.after.mp4'):
        os.remove(dst + x)
    print(n, 'card pictures')


if __name__ == '__main__':
    main()
