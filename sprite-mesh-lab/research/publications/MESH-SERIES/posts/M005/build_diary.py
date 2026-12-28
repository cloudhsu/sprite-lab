"""The video diary of M005, the eight drawn pictures as key pictures and parts only in between (R006).
usage: python build_diary.py <out.mp4> <smooth dir R005> <dir of tools/gaps.py for R006> | --stills <dir> <…> <…>"""
import os
import sys

POST = os.path.dirname(os.path.abspath(__file__))
LAB_ = os.path.abspath(os.path.join(POST, '..', '..', '..', '..', '..'))
R6 = os.path.join(LAB_, 'research/experiments/R006')
sys.path[:0] = [os.path.join(LAB_, 'tools')]
from cards import *
import clip
import four

read = lambda p: json.load(open(os.path.join(LAB_, 'research/experiments', p), encoding='utf-8'))
M, VERDICT = (read('R006/measurements.json'), read('R006/verdicts.json')['directions'])
MEAN = M['mean']
ORDER = four.ORDER
GREY = (92, 100, 108)
card = lambda title: sheet(title, 5)
DIRS = {}


def shot(p, box, size):
    im = Image.new('RGBA', (1254, 1254), STAGE + (255,))
    im.alpha_composite((Image.open(p) if isinstance(p, str) else p).convert('RGBA'))
    return im.resize(size, Image.LANCZOS, box=box).convert('RGB')


tick = lambda d, k, box, size: shot(f'{DIRS["made"]}/{d}/{k:02d}.png', box, size)


def opening(t):
    im = card('')
    put(im, add_cover_logo.prepared_logo(), (X, 170))
    text(im, (X, 372), '原本 8 格都留著，\n中間補得順嗎？', 100, INK, 2, gap=1.35)
    text(im, (X, 690), 'R006｜2026-12-28', 42, SUB)
    text(im, (X, 752), '這支影片就是這一篇日誌。', 42, SUB)
    tag(im, (X, 850), '作者尚未驗收', 42, NAVY, pad=(24, 12))
    k = min(22, int(t % 1.4 * 30))
    round_paste(im, tick('SE', k, (250, 170, 1130, 1190), (690, 800)), (1120, 150), 16)
    return im


def timeline(t):
    im = card('一刀 23 格：11 格原圖，12 格補的')
    drawn = {0: 1, 1: 1, 4: 2, 7: 3, 8: 3, 10: 4, 12: 5, 15: 6, 18: 7, 21: 8, 22: 8}
    n = min(23, int(t / .09) + 1)
    for k in range(n):
        x, y = (X + k % 12 * 143, 270 + k // 12 * 270)
        round_paste(im, tick('SE', k, (330, 170, 1080, 1190), (135, 184)), (x, y), 8)
        c = TEAL if k in drawn else GREY
        ImageDraw.Draw(im).rectangle([x, y + 190, x + 134, y + 200], fill=c)
        text(im, (x + 67, y + 206), f'原圖 {drawn[k]}' if k in drawn else '補', 28, c, 1, 'ma')
    text(im, (X, 836), '原圖到它的時間就原封不動放出來，不剪、不移、不補。', 50, INK, 1)
    text(im, (X, 916), '補的格子只從最近的那張原圖做，零件往下一張的關節走三分之一。', 50, INK)
    return im


def cutting(t):
    im = card('這次只點關節，剪開的線讓程式找')
    k = ease(min(1, max(0, t - .3) / 1.2))
    L = f'{R6}/layers'
    for i, (q, n) in enumerate((('SE-F06', '東南 第 6 格'), ('NE-F05', '東北 第 5 格'), ('SW-F02', '西南 第 2 格'))):
        m = read(f'R006/layers/{q}/layers.json')
        c = Image.new('RGBA', tuple(m['canvas']), STAGE + (255,))
        order = read(f'R006/layers/{q}/rig.json')['order']
        xs = [m['layers'][o]['at'][0] for o in order] + [m['layers'][o]['at'][0] + m['layers'][o]['size'][0] for o in order]
        ys = [m['layers'][o]['at'][1] for o in order] + [m['layers'][o]['at'][1] + m['layers'][o]['size'][1] for o in order]
        for o in order:
            z = Image.new('RGBA', c.size)
            a = Image.open(f'{L}/{q}/{o}.png').convert('RGBA')
            off = 0 if o == 'body' else -150 * k if q[:2] == 'SW' else 170 * k
            z.paste(a, (round(m['layers'][o]['at'][0] + off), m['layers'][o]['at'][1]))
            c.alpha_composite(z)
        cx, cy = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
        round_paste(im, c.resize((550, 550), Image.LANCZOS, box=(cx - 600, cy - 600, cx + 600, cy + 600)).convert('RGB'), (X + i * 575, 270), 16)
        tag(im, (X + i * 575 + 14, 284), n, 34, NAVY, pad=(12, 6))
    text(im, (X, 850), '程式沿著畫好的黑線剪，八個方向、56 張都用同一個剪法。', 48, INK, 1)
    text(im, (X, 926), '手擋住的衣服，向前一張或後一張原圖借，借不到才用旁邊的顏色補。', 48, TEAL, 1)
    return im


def broken(t):
    im = card('試壞的也留著')
    a = Image.open(f'{R6}/attempts/A01-first-southeast/pictures.png').convert('RGB')
    b = Image.open(f'{R6}/attempts/A03-first-eight/pictures.png').convert('RGB')
    w, h = (a.width // 3, a.height // 2)
    P = ((a.crop((0, h, w - 4, a.height - 4)).crop((60, 60, 560, 640)), '第一次', '劍邊有黑點，\n手移開後的布是糊的'), (b.crop((1284, 1284, 1464, 1504)), '手在身體後面', '剪刀把頭髮也剪走了'), (b.crop((1100, 1284, 1282, 1504)), '同一次', '肩甲和後腿不見了'))
    for i, (q, n, s) in enumerate(P):
        if t >= i * .7:
            x = X + i * 575
            k = max(540 / q.width, 540 / q.height)
            q = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS)
            q = q.crop(((q.width - 540) // 2, 0, (q.width - 540) // 2 + 540, 540))
            round_paste(im, q, (x, 270), 16)
            tag(im, (x + 14, 284), n, 34, CUT, pad=(12, 6))
            text(im, (x + 6, 832), s, 44, INK, gap=1.4)
    text(im, (X, 980), '改法：手在身體後面的三個方向，先框出手臂看得見的範圍再剪。', 42, INK, 1)
    return im


def cover(t):
    im = card('手舉起來，前臂要蓋在肩甲上面')
    q = four.picture('pose', 'E', 2)
    for i, (p, n, c) in enumerate(((shot(q, (400, 380, 780, 820), (520, 600)), '東：原圖第 2 格', TEAL), (tick('E', 5, (400, 380, 780, 820), (520, 600)), '東：補的格子', TEAL), (shot(f'{DIRS["three"]}/E/06.png', (400, 380, 780, 820), (520, 600)), '東：M004 三張圖', CUT))):
        round_paste(im, p, (X + i * 575, 270), 16)
        tag(im, (X + i * 575 + 14, 284), n, 34, c, pad=(12, 6))
    text(im, (X, 896), '原圖畫的就是前臂和手蓋住肩甲，補的格子照這個順序疊。', 48, INK, 1)
    text(im, (X, 970), '三張圖的版本把肩甲疊在最上面，下一個實驗專門處理。', 48, SUB)
    return im


def held(t):
    im = card('56 個空檔補了 54 個，2 個停著原圖')
    a = f'{R6}/attempts/A05-held-gaps'
    for i, (p, d, box, n, s) in enumerate(((f'{a}/W-03.png', 'W', (330, 330, 850, 850), '西：第 1 格到第 2 格', '兩張原圖都看不到握劍的手，\n補出來像從嘴邊伸出一把劍'), (f'{a}/S-11.png', 'S', (420, 330, 940, 850), '南：第 4 格到第 5 格', '從頭頂往鏡頭砍只有一格可補，\n補出來變成劍橫在胸前'))):
        x = X + i * 860
        round_paste(im, shot(p, box, (520, 520)), (x, 270), 16)
        tag(im, (x + 14, 284), n, 34, CUT, pad=(12, 6))
        text(im, (x, 816), s, 44, INK, gap=1.4)
    text(im, (X, 970), '這兩個空檔直接停在原圖，不硬補。', 48, INK, 1)
    return im


def numbers(t):
    im = card('量出來的：八個方向平均')
    rows = (('劍一步最多轉幾度', 'blade_largest_step_deg', 180, '度'), ('頭一步最多移多少（占身高）', 'head_largest_step', 12, '%'), ('22 步裡劍沒有動的', 'blade_standing_still', 18, '步'))
    names = (('pose_8_pictures', '原本 8 格直接播', GREY), ('R005_three_pictures', '三張圖接起來', GREY), ('R006', '8 格加中間格', TEAL))
    for r, (n, k, top, unit) in enumerate(rows):
        y = 280 + r * 220
        text(im, (X, y), n, 44, INK, 1)
        for j, (v, m, c) in enumerate(names):
            z = MEAN[v][k] if t >= .3 + r * .4 + j * .2 else 0
            yy = y + 62 + j * 48
            text(im, (X, yy), m, 34, c if c == TEAL else SUB, 1 if c == TEAL else 0)
            ImageDraw.Draw(im).rounded_rectangle([X + 340, yy + 4, X + 340 + 1100, yy + 38], 8, fill=LINE)
            if z:
                ImageDraw.Draw(im).rounded_rectangle([X + 340, yy + 4, X + 340 + max(16, 1100 * z / top), yy + 38], 8, fill=c)
                text(im, (X + 1460, yy - 4), f'{z:g}{unit}', 38, INK, 1)
    text(im, (X, 960), '原本 8 格是一格一格停著看，不是畫錯；補了中間格，跳的幅度少一半。', 42, INK)
    return im


def judged(t):
    n = [sum(v['level'] == k for v in VERDICT.values()) for k in ('ok', 'flaw')]
    im = card(f'補的格子：{n[0]} 個方向可用、{n[1]} 個有瑕疵')
    for i, d in enumerate(ORDER):
        x, y = (X + i % 4 * 430, 270 + i // 4 * 380)
        v = VERDICT[d]
        round_paste(im, tick(d, v['show'], tuple(v['box']), (410, 270)), (x, y), 14)
        tag(im, (x + 10, y + 10), NAMES[d], 34, LEVEL[v['level']], pad=(12, 6))
        text(im, (x + 4, y + 282), v['short'], 38, INK)
    text(im, (X, 1022), 'AI 逐格看圖判讀，只判補的格子，作者尚未驗收。', 32, SUB)
    return im


def answer(t):
    im = card('所以，兩邊的好處留得住嗎？')
    bars(im, [('畫好的手、肩甲、頭都留住了', '原圖的 11 格一個像素都沒動。', TEAL), ('比停著播 8 格連續', '56 個空檔補了 54 個，劍一步最多轉的角度少了一半。', TEAL), ('代價是 93 張補的格子', '放大看有瑕疵：東的臉、北的劍柄、西北前刺的手臂。', CUT)], 300)
    text(im, (X, 950), 'AI 判讀：五個實驗裡，這是最接近能用的一版。', 48, INK, 1)
    return im


def after(t):
    im = card('下一個實驗：誰蓋住誰')
    for i, (f, n) in enumerate(((2, '手和前臂蓋住一部分'), (3, '幾乎全被前臂蓋住'), (4, '只剩一小片'), (5, '整片看得到'))):
        round_paste(im, shot(four.picture('pose', 'E', f), (400, 330, 800, 780), (406, 456)), (X + i * 430, 270), 16)
        text(im, (X + i * 430 + 4, 740), n, 38, INK)
    text(im, (X, 820), '手臂抬起來會擋住肩甲。三張圖的版本要照手臂角度換疊放的順序。', 48, INK, 1)
    text(im, (X, 900), '拿原圖同一個手臂角度露出多少肩甲當答案。', 48, SUB)
    text(im, (X, 990), '作者尚未驗收', 44, CUT, 1)
    put(im, add_cover_logo.prepared_logo(), (W - X - 131, 900))
    return im


def scenes(three, made):
    DIRS.update(three=three, made=made)
    return [(4, opening, 4)] + [(p.seconds, p, p.seconds) for p in clip.m005(three, made)] + [
        (9, timeline, 2.2), (8, cutting, 1.8), (8, broken, 1.6), (9, cover, 0), (9, held, 0), (10, numbers, 2), (8, judged, 0), (9, answer, 0), (9, after, 0)]


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--stills':
        os.makedirs(a[1], exist_ok=True)
        for i, (n, f, still) in enumerate(scenes(*a[2:4])):
            f(min(n, still) if not isinstance(f, clip.Page) else .45).save(f'{a[1]}/{i:02d}.png')
    else:
        s = scenes(*a[1:3])
        print(film(s, a[0]), 'pictures', round(sum(q[0] for q in s), 2), 'seconds')
