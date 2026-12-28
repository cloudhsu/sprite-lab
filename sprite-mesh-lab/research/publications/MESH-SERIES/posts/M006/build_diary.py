"""The video diary of M006, who covers whom when the arm goes up (R007).
usage: python build_diary.py <out.mp4> <smooth dir R005> <smooth dir R007> | --stills <dir> <…> <…>"""
import os
import sys

POST = os.path.dirname(os.path.abspath(__file__))
LAB_ = os.path.abspath(os.path.join(POST, '..', '..', '..', '..', '..'))
R7 = os.path.join(LAB_, 'research/experiments/R007')
sys.path[:0] = [os.path.join(LAB_, 'tools')]
from cards import *
import clip
import four

M = json.load(open(f'{R7}/measurements.json', encoding='utf-8'))
GREY = (92, 100, 108)
card = lambda title: sheet(title, 6)
DIRS = {}
NEAR = {'SE': (395, 400, 725, 730), 'E': (395, 390, 725, 720)}


def shot(p, box, size):
    im = Image.new('RGBA', (1254, 1254), STAGE + (255,))
    im.alpha_composite((Image.open(p) if isinstance(p, str) else p).convert('RGBA'))
    return im.resize(size, Image.LANCZOS, box=box).convert('RGB')


tick = lambda which, d, k, size: shot(f'{DIRS[which]}/{d}/{k:02d}.png', NEAR[d], (size, size))


def opening(t):
    im = card('')
    put(im, add_cover_logo.prepared_logo(), (X, 170))
    text(im, (X, 372), '手臂抬起來，\n誰蓋住誰？', 110, INK, 2, gap=1.35)
    text(im, (X, 720), 'R007｜2026-12-28', 42, SUB)
    text(im, (X, 782), '這支影片就是這一篇日誌。', 42, SUB)
    tag(im, (X, 870), '作者尚未驗收', 42, NAVY, pad=(24, 12))
    k = 3 + min(8, int(t % 1.6 * 6))
    round_paste(im, tick('new', 'E', k, 760), (1050, 170), 16)
    return im


def drawn(t):
    im = card('先看原圖：東向第 2 到第 5 格')
    for i, (f, n) in enumerate(((2, '手和前臂蓋住一部分'), (3, '幾乎全被前臂蓋住'), (4, '只剩一小片'), (5, '整片看得到'))):
        if t >= i * .5:
            round_paste(im, shot(four.picture('pose', 'E', f), (400, 330, 800, 780), (406, 456)), (X + i * 430, 270), 16)
            tag(im, (X + i * 430 + 12, 282), f'第 {f} 格', 32, TEAL, pad=(12, 6))
            text(im, (X + i * 430 + 4, 742), n, 38, INK)
    text(im, (X, 836), '前臂和手永遠在上面，肩甲在下面。', 50, INK, 1)
    text(im, (X, 916), '東南的手往旁邊抬，肩甲整片露著，只是變窄。', 46, SUB)
    return im


def wrong(t):
    im = card('原本疊錯了：肩甲在最上面')
    for i, (w, d, k, n, c) in enumerate((('old', 'SE', 5, '東南 原本', CUT), ('new', 'SE', 5, '東南 新的', TEAL), ('old', 'E', 5, '東 原本', CUT), ('new', 'E', 5, '東 新的', TEAL))):
        if t >= i * .4:
            round_paste(im, tick(w, d, k, 415), (X + i * 430, 270), 16)
            tag(im, (X + i * 430 + 12, 282), n, 32, c, pad=(12, 6))
    text(im, (X, 740), '原本前臂被肩甲切掉一塊。', 50, CUT, 1)
    text(im, (X, 820), '新的順序：身體、上臂、肩甲、劍和手、前臂。', 50, INK, 1)
    text(im, (X, 900), '肩甲整片留在下面，不剪、不淡出，讓手臂自己去蓋。', 46, SUB)
    return im


def lent(t):
    im = card('東的準備圖只畫了一小片肩甲')
    for i, (p, n, s, c) in enumerate(((tick('new', 'E', 4, 500), '前臂放下', '向同方向的收招圖\n借整片，墊在下面', TEAL), (tick('new', 'E', 6, 500), '前臂蓋過去', '蓋住最多的時候\n換片', NAVY), (tick('new', 'E', 8, 500), '前臂舉高', '用回自己畫的\n那一小片', TEAL))):
        round_paste(im, p, (X + i * 575, 270), 16)
        tag(im, (X + i * 575 + 14, 284), n, 34, c, pad=(12, 6))
        text(im, (X + i * 575 + 4, 790), s, 42, INK, gap=1.4)
    text(im, (X, 960), '兩張圖的零件平常不混，這一片是寫明的例外。', 44, SUB)
    return im


def broken(t):
    im = card('試壞的也留著')
    a = Image.open(f'{R7}/attempts/A02-upper-arm-on-top/pictures.png').convert('RGB')
    c = Image.open(f'{R7}/attempts/A01-three-orders/pictures.png').convert('RGB')
    P = ((c.crop((4 * 283 + 9, 3 * 283 + 18, 4 * 283 + 271, 3 * 283 + 280)), '整片放著', '舉高時肩甲太大，\n原圖只剩一小片'), (a.crop((5 * 283 + 9, 2 * 283 + 18, 5 * 283 + 271, 2 * 283 + 280)), '上臂也蓋上去', '數字變好，\n肩頭卻多一個深色圓塊'), (shot(f'{R7}/attempts/A05-cloth-patch/E-F03.png', NEAR['E'], (500, 500)), '補一塊布', '舉高時\n多一圈黑線'))
    for i, (q, n, s) in enumerate(P):
        if t >= i * .6:
            round_paste(im, q.resize((500, 500), Image.LANCZOS), (X + i * 575, 270), 16)
            tag(im, (X + i * 575 + 14, 284), n, 34, CUT, pad=(12, 6))
            text(im, (X + i * 575 + 4, 790), s, 42, INK, gap=1.4)
    return im


def numbers(t):
    im = card('量出來的：對的地方和沒變好的地方')
    off = lambda d, r: M['rules'][d][r]['off_from_the_drawing'] * 100
    bad = lambda d, r: len(M['rules'][d][r]['plate_over_forearm']['ticks'])
    rows = (('肩甲壓在前臂上的格數（23 格裡）', 3, [('東南 原本', bad('SE', 'O0'), GREY), ('東南 新的', bad('SE', 'O1'), TEAL), ('東 原本', bad('E', 'O0'), GREY), ('東 新的', bad('E', 'O4'), TEAL)], '{:g} 格'),
            ('露出的肩甲跟原圖差多少（百分點）', 15, [('東南 原本', off('SE', 'O0'), GREY), ('東南 新的', off('SE', 'O1'), TEAL), ('東 原本', off('E', 'O0'), GREY), ('東 新的', off('E', 'O4'), TEAL)], '{:.1f}'))
    for r, (n, top, bars_, unit) in enumerate(rows):
        y = 270 + r * 310
        text(im, (X, y), n, 44, INK, 1)
        for j, (m, v, c) in enumerate(bars_):
            z = v if t >= .3 + r * .6 + j * .15 else 0
            yy = y + 66 + j * 54
            text(im, (X, yy), m, 36, c if c == TEAL else SUB, 1 if c == TEAL else 0)
            ImageDraw.Draw(im).rounded_rectangle([X + 260, yy + 4, X + 260 + 1180, yy + 42], 8, fill=LINE)
            if z:
                ImageDraw.Draw(im).rounded_rectangle([X + 260, yy + 4, X + 260 + max(16, 1180 * z / top), yy + 42], 8, fill=c)
            if t >= .3 + r * .6 + j * .15:
                text(im, (X + 1470, yy - 4), unit.format(v), 40, INK, 1)
    text(im, (X, 900), '疊錯的沒有了。露出的多少沒有更接近原圖，照原本約定的選法不會換。', 42, INK, 1)
    text(im, (X, 966), '第一個量法是看過第一輪結果才加的，寫在更正裡。', 40, SUB)
    return im


def answer(t):
    im = card('所以，手臂抬起來怎麼處理？')
    bars(im, [('讓前臂、手和劍蓋住肩甲', '原圖沒有一格把肩甲畫在前臂上。東南和東疊錯的 4 格沒有了。', TEAL), ('東北、北、南不用改', '肩甲本來就沒有蓋到前臂；另外三個方向看不到這片。', TEAL), ('東在主斬那一刻，肩甲一下變整片', '原圖第 4 格到第 5 格也是這樣變，改順序不會讓它變慢。', CUT)], 300)
    text(im, (X, 950), '補中間格的版本（M005）已經用這個順序。', 48, INK, 1)
    return im


def after(t):
    im = card('接下來')
    bars(im, [('先看 M005 和 M006 的動作', '哪個方向、第幾格看起來不對，指出來就改那裡。', TEAL), ('另外畫一片舉過頭的肩甲', '排在 M007，需要才做，要產圖。', GREY)], 320, 220)
    text(im, (X, 880), 'AI 逐格看圖判讀，沒有看播放。', 40, SUB)
    text(im, (X, 950), '作者尚未驗收', 44, CUT, 1)
    put(im, add_cover_logo.prepared_logo(), (W - X - 131, 900))
    return im


def scenes(old, new):
    DIRS.update(old=old, new=new)
    return [(4, opening, 4), (8, drawn, 1.6), (8, wrong, 1.4)] + [(p.seconds, p, p.seconds) for p in clip.m006(old, new)] + [
        (9, lent, 0), (8, broken, 1.4), (10, numbers, 1.8), (9, answer, 0), (6, after, 0)]


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--stills':
        os.makedirs(a[1], exist_ok=True)
        for i, (n, f, still) in enumerate(scenes(*a[2:4])):
            f(min(n, still) if not isinstance(f, clip.Page) else .45).save(f'{a[1]}/{i:02d}.png')
    else:
        s = scenes(*a[1:3])
        print(film(s, a[0]), 'pictures', round(sum(q[0] for q in s), 2), 'seconds')
