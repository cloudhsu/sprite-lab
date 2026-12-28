"""The video diary of M003, does the change of picture jump (R004). usage: python build_diary.py <out.mp4> <smooth dir first cut> <smooth dir final> | --stills <dir> <…> <…>"""
import os
import sys

POST = os.path.dirname(os.path.abspath(__file__))
LAB_ = os.path.abspath(os.path.join(POST, '..', '..', '..', '..', '..'))
R4 = os.path.join(LAB_, 'research/experiments/R004')
sys.path[:0] = [os.path.join(LAB_, 'tools')]
from cards import *
import clip
import four
from multi import Slash

read = lambda p: json.load(open(os.path.join(R4, p), encoding='utf-8'))
FIRST, FINAL, WHOLE = (read('attempts/A07-first-measure/measurements.json')['directions'], read('measurements.json')['directions'], read('measurements-picture.json')['directions'])
VERDICT = read('verdicts.json')['directions']
CHANGES = ('收招換準備', '準備換主斬', '主斬換收招')
ORDER = four.ORDER
OLD = 'attempts/A07-first-measure/motion.json'
card = lambda title: sheet(title, 3)
_pair = {}


def pair(d, g, motion='motion.json'):
    """both pictures of change g, drawn for the same moment"""
    if (d, g, motion) not in _pair:
        s = Slash(R4, d, motion).place()
        c = s.change[g]
        _pair[d, g, motion] = [Image.fromarray(s.draw(c, g + k)[0]) for k in (0, 1)]
    return _pair[d, g, motion]


def blink(im, d, g, xy, size, scale, t, motion='motion.json', beat=.5):
    a, b = pair(d, g, motion)
    ba, bb = (q.getchannel('A').point(lambda v: 255 * (v > 60)).getbbox() for q in (a, b))
    c = ((min(ba[0], bb[0]) + max(ba[2], bb[2])) / 2, (min(ba[1], bb[1]) + max(ba[3], bb[3])) / 2)
    n = int(t / beat) % 2
    round_paste(im, window((a, b)[n], c, scale, size), xy, 14)
    tag(im, (xy[0] + 14, xy[1] + 14), '換圖後' if n else '換圖前', 32, CUT if n else NAVY, pad=(12, 6))


def opening(t):
    im = card('')
    put(im, add_cover_logo.prepared_logo(), (X, 170))
    text(im, (X, 372), '換圖的那一格，\n會不會跳？', 96, INK, 2, gap=1.35)
    text(im, (X, 690), 'R004｜2026-12-28', 42, SUB)
    text(im, (X, 752), '這支影片就是這一篇日誌。', 42, SUB)
    tag(im, (X, 850), '作者尚未驗收', 42, NAVY, pad=(24, 12))
    blink(im, 'W', 1, (1010, 220), (800, 700), .95, t, OLD)
    text(im, (1410, 940), '西向第一次剪開：同一瞬間，兩張圖的頭差 6.5% 身高', 32, SUB, 0, 'ma')
    return im


def why(t):
    im = card('三張圖，中間靠零件轉動補')
    from pose_source import picture as whole
    for i, (f, n, c) in enumerate((('F03', '準備', NAVY), ('F05', '主斬', CUT), ('F07', '收招', TEAL))):
        q = four.cell('pose', 'SE', int(f[2]), 500, 430, (300, 240, 1190, 1005))
        round_paste(im, q, (X + i * 540, 290), 16)
        tag(im, (X + i * 540 + 14, 304), n, 36, c, pad=(14, 7))
    y, w = (790, W - 2 * X)
    for a, b, n, c in ((0, 130, '收招', TEAL), (130, 398, '準備', NAVY), (398, 610, '主斬', CUT), (610, 745, '收招', TEAL)):
        ImageDraw.Draw(im).rectangle([X + w * a / 745, y, X + w * b / 745 - 4, y + 76], fill=c)
        text(im, (X + w * (a + b) / 2 / 745, y + 14), n, 40, (255, 255, 255), 1, 'ma')
    m = min(745, t / 4 * 745)
    ImageDraw.Draw(im).line([X + w * m / 745, y - 18, X + w * m / 745, y + 94], fill=INK, width=7)
    text(im, (X, 900), '一刀 0.745 秒，換三次圖，換在劍最快的瞬間。', 46, INK)
    text(im, (X, 966), '每張圖的零件只在自己那張裡動，不混著拼，不疊化。', 46, INK)
    return im


AWAY = {'body': (0, 0), 'leg2': (150, 40), 'upper': (-210, -40), 'fore': (-330, -120), 'sword': (-150, -260), 'over_plate': (-40, -330)}


def parts(t):
    im = card('每張圖各自剪開')
    k = ease(min(1, t / 1.4))
    s = 'SW-1'
    m = json.load(open(f'{R4}/layers/{s}/layers.json'))['layers']
    r = json.load(open(f'{R4}/rigs/{s}.json', encoding='utf-8'))
    c = Image.new('RGBA', (900, 780), STAGE + (255,))
    f, move = (.40, {'body': (130, 0), 'leg2': (420, -20), 'upper': (-160, 60), 'fore': (-330, -20), 'sword': (-440, 0)})
    for q in r['order']:
        l = Image.open(f'{R4}/layers/{s}/{q}.png').convert('RGBa')
        v = move[q]
        c.alpha_composite(l.resize((round(l.width * f), round(l.height * f)), Image.LANCZOS).convert('RGBA'), (round((m[q]['at'][0] - 577) * f + 350 + v[0] * k * f * 1.3), round((m[q]['at'][1] - 16) * f + 70 + v[1] * k * f)))
    round_paste(im, c.convert('RGB'), (X, 270), 18)
    text(im, (1070, 300), '四塊：', 50, INK, 1)
    text(im, (1070, 376), '身體（連頭和腿，用網格軟彎）\n上臂\n前臂\n手和劍', 46, INK, gap=1.5)
    text(im, (1070, 690), '兩腳交疊的圖多剪一條後腿：\n西南三張、西兩張。', 44, TEAL, 1, gap=1.45)
    text(im, (1070, 850), '被擋住、原圖沒畫的地方，\n用程式照形狀補色，另存遮罩。', 44, SUB, gap=1.45)
    return im


def crop(p, col, row, w, h, size):
    q = Image.open(os.path.join(R4, 'attempts', p)).convert('RGB').crop((col * w, row * h + 32, (col + 1) * w, (row + 1) * h))
    k = max(size[0] / q.width, size[1] / q.height)
    q = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS)
    return q.crop(((q.width - size[0]) // 2, q.height - size[1], (q.width - size[0]) // 2 + size[0], q.height))


def trials(t):
    im = card('試壞的也留著')
    for i, (a, n, s) in enumerate((((('A03-fixes/strip-E.png', 3, 0, 280, 359)), 'A03 東', '後腦補成\n兩顆頭'), (('A04-NW-W-SW/strip-SW.png', 3, 1, 280, 344), 'A04 西南', '兩腳交疊，\n後腿被扯爛'),
                                   (('A08-meet-half-way/strip-SE.png', 4, 0, 218, 272), 'A08 東南', '硬讓手碰到，\n手縮在胸口'), (('A08-meet-half-way/strip-S.png', 4, 1, 218, 302), 'A08 南', '手舉到臉前，\n底下補色露出來'))):
        if t >= i * .7:
            x = X + i * 430
            round_paste(im, crop(*a, (406, 500)), (x, 290), 16)
            tag(im, (x + 12, 302), n, 34, CUT, pad=(12, 6))
            text(im, (x + 6, 812), s, 44, INK, gap=1.4)
    text(im, (X, 966), '每次試做的設定和截圖都存在 R004 的 attempts 裡。', 42, SUB)
    return im


def grid(title, data, note, lines):
    def f(t):
        im = card(title)
        for r, n in enumerate(CHANGES):
            text(im, (X + 210, 386 + r * 146), n, 40, INK, 0, 'ra')
        for c, d in enumerate(ORDER):
            x = X + 240 + c * 184
            text(im, (x + 86, 286), NAMES[d], 42, TEAL, 1, 'ma')
            for r, n in enumerate(CHANGES):
                v = data[d]['changes'][n]
                on = t >= .2 + r * .5
                ImageDraw.Draw(im).rounded_rectangle([x, 348 + r * 146, x + 172, 482 + r * 146], 14, fill=(LEVEL['no'] if v['jumps'] else LEVEL['ok']) if on else LINE)
                if on:
                    text(im, (x + 86, 364 + r * 146), f"{v['head_move']:.1f}%", 46, (255, 255, 255), 1, 'ma')
                    text(im, (x + 86, 426 + r * 146), f"大小 {v['head_size_percent']:+.0f}%", 28, (255, 255, 255), 0, 'ma')
        text(im, (X, 806), note, 40, SUB)
        for i, (s, c) in enumerate(lines):
            text(im, (X, 872 + i * 68), s, 48, c, 1)
        return im
    return f


def seen(t):
    im = card('同一瞬間，前後兩張各畫一次')
    blink(im, 'W', 1, (X, 270), (840, 620), .9, t, OLD)
    blink(im, 'W', 1, (X + 860, 270), (840, 620), .9, t)
    text(im, (X + 420, 910), '對齊前：整個人跳一段', 46, CUT, 1, 'ma')
    text(im, (X + 1280, 910), '對齊後：頭和手留在原位', 46, TEAL, 1, 'ma')
    text(im, (W / 2, 984), '西，準備換主斬。身形還是兩張不同的圖。', 38, SUB, 0, 'ma')
    return im


def how(t):
    im = card('怎麼對齊')
    bars(im, [('前後兩張各讓一半', '靠近換圖時慢慢偏過去，換完再慢慢回到原本的姿勢。', TEAL), ('先對頭，再對手', '頭靠背和骨盆的角度，手靠上臂和前臂的角度。大小不改。', TEAL), ('手臂有上限，也不能擋臉', '硬要碰到，手臂會折壞，或橫在臉上。', CUT)])
    text(im, (X, 966), '差太多的就留著，把剩下的距離寫出來。', 46, INK)
    return im


def left(t):
    im = card('對齊後還會跳的地方')
    for i, (d, g, a, b) in enumerate((('S', 1, '南：手差 15.9%', '劍朝鏡頭砍，手臂畫得短'), ('N', 2, '北：手差 12%', '手臂朝畫面裡面，也畫得短'), ('NE', 1, '東北：前腳換位 35%', '兩張圖的腳站在不同地方'))):
        blink(im, d, g, (X + i * 575, 270), (550, 560), .72, t)
        text(im, (X + i * 575 + 275, 856), a, 48, CUT, 1, 'ma')
        text(im, (X + i * 575 + 275, 928), b, 38, SUB, 0, 'ma')
    a, b = (FINAL[d]['changes']['準備換主斬']['hand_move'] for d in ('SE', 'E'))
    text(im, (W / 2, 996), f'東南和東的手也差 {a:.0f}% 和 {b:.0f}%：再對齊，手臂就會擋住臉，所以留著。', 40, INK, 0, 'ma')
    return im


def worth(t):
    im = card('剪開有沒有比原本 8 格好？')
    text(im, (X, 280), '相鄰兩格，頭最多移多少（占身高）', 40, SUB)
    for c, d in enumerate(ORDER):
        x = X + 20 + c * 212
        for k, (q, col) in enumerate((('pose_8_pictures', NAVY), ('mesh_R004', CUT))):
            v = FINAL[d]['neighbours'][q]['largest_head_move']
            ImageDraw.Draw(im).rounded_rectangle([x + k * 84, 640 - v * 13, x + k * 84 + 74, 640], 6, fill=col)
            text(im, (x + k * 84 + 37, 594 - v * 13), f'{v:.0f}%', 32, INK, 1, 'ma')
        text(im, (x + 80, 654), NAMES[d], 40, INK, 0, 'ma')
    tag(im, (1230, 276), 'Pose 原本 8 格', 32, NAVY)
    tag(im, (1500, 276), '三張剪開 R004', 32, CUT)
    if t > .8:
        text(im, (X, 760), '只看 8 格：沒有比較好。', 60, CUT, 1)
        text(im, (X, 846), '原本每格都是整張畫的，手、肩甲、後腦都自然。', 46, INK)
    if t > 1.8:
        text(im, (X, 926), '剪開多出來的是中間格：每秒 30 格，劍走得連續。', 46, TEAL, 1)
    return im


def judged(t):
    im = card('八個方向：1 個可用、7 個有瑕疵')
    for i, d in enumerate(ORDER):
        x, y = (X + i % 4 * 430, 270 + i // 4 * 380)
        round_paste(im, four.cell('three', d, 5, 410, 270, (170, 300, 170 + 910, 300 + 600)), (x, y), 14)
        v = VERDICT[d]
        tag(im, (x + 10, y + 10), NAMES[d], 34, LEVEL[v['level']], pad=(12, 6))
        text(im, (x + 4, y + 282), v['short'], 40, INK)
    text(im, (X, 1022), 'AI 看圖判讀，作者尚未驗收。', 32, SUB)
    return im


def after(t):
    im = card('下一個實驗：肩甲')
    for i, (k, n) in enumerate((('three', '現在：肩甲留在胸前'), ('pose', '原本畫的：肩甲跟著抬'))):
        q = four.picture(k, 'SE', 4)
        j = read('frames/SE/sequence.json')['exposures'][3]['joints']['S'] if k == 'three' else None
        c = j or list(hair(q) + np.array(read('frames/SE/sequence.json')['exposures'][3]['joints']['S']) - hair(four.picture('three', 'SE', 4)))
        round_paste(im, window(q, c, 2.1, (560, 560)), (X + i * 580, 280), 16)
        text(im, (X + i * 580 + 280, 856), n, 42, CUT if i == 0 else TEAL, 1, 'ma')
    text(im, (1300, 310), '手臂轉了，\n肩甲沒有貼著\n身體轉。', 56, INK, 1, gap=1.45)
    text(im, (1300, 590), 'M004 只改肩甲的規則，\n動作和圖都不變，\n拿畫好的肩甲來比。', 44, SUB, gap=1.5)
    text(im, (X, 960), '作者尚未驗收', 46, CUT, 1)
    put(im, add_cover_logo.prepared_logo(), (W - X - 131, 860))
    return im


def scenes(first, final):
    return [(4, opening, 4)] + [(p.seconds, p, p.seconds) for p in clip.m003(first, final)] + [
        (8, why, 4.2), (7, parts, 1.5), (8, trials, 2.3),
        (8, grid('第一次剪開：24 次換圖，16 次會跳', FIRST, '同一瞬間前後兩張的頭移多少。超過身高 2%，或大小差超過 4%，就算會跳。', [('紅色是會跳。弓步夠深了，但身體在換圖時抖一下。', CUT)]), 1.4),
        (7, seen, 7), (8, how, 0),
        (8, grid('對齊後：24 次剩 1 次', FINAL, '頭都對到 0.2% 以內。西北兩張圖的頭大小差 5%，固定比例下不能改。', [('全身還是有 39% 到 55% 的像素不同，', INK), ('跟動作最快的那 1/30 秒差不多，藏在動作裡。', INK)]), 1.4),
        (8, left, 8)] + [(p.seconds, p, p.seconds) for p in clip.four(2, 1)] + [(9, worth, 2), (9, judged, 0), (8, after, 0)]


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--stills':
        os.makedirs(a[1], exist_ok=True)
        for i, (n, f, still) in enumerate(scenes(*a[2:4])):
            f(min(n, still) if not isinstance(f, clip.Page) else .45).save(f'{a[1]}/{i:02d}.png')
    else:
        s = scenes(*a[1:3])
        print(film(s, a[0]), 'pictures', round(sum(q[0] for q in s), 2), 'seconds')
