"""The video diary of M002, the key actions of eight directions (R003). usage: python build_diary.py <out.mp4> | --stills <dir>"""
import os
import sys

POST = os.path.dirname(os.path.abspath(__file__))
LAB_ = os.path.abspath(os.path.join(POST, '..', '..', '..', '..', '..'))
R3 = os.path.join(LAB_, 'research/experiments/R003')
sys.path[:0] = [os.path.join(LAB_, 'tools'), R3]
from cards import *
import pose_source as ps
from build_overview import ORDER, SEL, cell, clear

MEASURED = json.load(open(os.path.join(R3, 'measurements.json'), encoding='utf-8'))
card = lambda title: sheet(title, 2)


def appear(im, pic, xy, t, at, r=18):
    if t >= at:
        k = ease((t - at) / .3)
        old = im.copy()
        round_paste(im, pic, xy, r)
        if k < 1:
            im.paste(Image.blend(old, im, k))


def opening(t):
    im = card('')
    put(im, add_cover_logo.prepared_logo(), (X, 170))
    text(im, (X, 372), '八個方向的關鍵動作，\n現成的圖夠不夠用？', 80, INK, 2, gap=1.35)
    text(im, (X, 690), 'R003｜2026-12-28', 42, SUB)
    text(im, (X, 752), '這支影片就是這一篇日誌。', 42, SUB)
    tag(im, (X, 850), '作者尚未驗收', 42, NAVY, pad=(24, 12))
    for i in range(3):
        appear(im, cell('SE', SEL['directions']['SE']['picks'][i], (270, 400), 250, 40), (1010 + i * 280, 360), t, .5 + i * .5)
        if t >= .5 + i * .5:
            text(im, (1010 + i * 280 + 135, 782), SEL['poses'][i], 44, INK, 1, 'ma')
    return im


def why(t):
    im = card('上一輪，一張圖不夠')
    for i, (d, s) in enumerate((('SE', '弓步比 Layer 淺'), ('W', '西向的圖沒畫右手和劍柄'))):
        f = frame('mesh', d, 5 if d == 'SE' else 1)
        a = np.asarray(f)[..., 3] > 100
        xs, ys = (np.where(a.any(0))[0], np.where(a.any(1))[0])
        round_paste(im, window(f, ((xs[0] + xs[-1]) / 2, ys[-1] - 250), .92, (520, 560)), (770 + i * 530, 300))
        text(im, (770 + i * 530 + 260, 880), s, 42, INK, 1, 'ma')
    text(im, (770 + 260, 936), 'R002 東南', 34, SUB, 0, 'ma')
    text(im, (1300 + 260, 936), 'R002 西向的來源圖', 34, SUB, 0, 'ma')
    text(im, (X, 330), 'R002 每個方向只用\n一張待機圖，剪開來揮。', 48, INK, gap=1.45)
    if t > 1.2:
        text(im, (X, 520), '這輪改成：\n每個方向拿三張整張圖，\n準備、主斬、收招。', 48, TEAL, 1, gap=1.45)
    if t > 2.0:
        text(im, (X, 790), '先看現成的圖夠不夠，\n再決定怎麼剪。', 44, SUB, gap=1.45)
    return im


def strip(im, d, x, y, w, h, picked=True):
    for i, f in enumerate(ps.FRAMES):
        round_paste(im, cell(d, f, (w, h), h * .58, 10), (x + i * (w + 8), y), 10)
        if picked and f in SEL['directions'][d]['picks']:
            ImageDraw.Draw(im).rounded_rectangle([x + i * (w + 8) - 3, y - 3, x + i * (w + 8) + w + 2, y + h + 2], 12, outline=CUT, width=6)
        text(im, (x + i * (w + 8) + w / 2, y + h + 8), f, 26, CUT if picked and f in SEL['directions'][d]['picks'] else SUB, 1 if picked else 0, 'ma')


def where(t):
    im = card('圖從哪裡來')
    strip(im, 'SE', X, 330, 204, 290, t > 1.5)
    text(im, (X, 720), 'Pose 實驗室已經有同一段主斬，八個方向各 8 格，共 64 張整張圖。', 46, INK)
    text(im, (X, 800), '每個方向從自己的 8 格裡挑三張（紅框），不混用別段。', 46, INK)
    text(im, (X, 880), '西向用後來補過的版本 P011，因為原本那版的主斬劍尖被切掉。', 46, SUB)
    text(im, (X, 950), '沒有呼叫圖片模型，也沒有改圖。', 46, SUB)
    return im


def rules(t):
    im = card('怎麼挑、怎麼判')
    for i, (a, b) in enumerate((('手和劍柄', '看得到'), ('劍身', '完整，沒被切掉'), ('臉', '沒被手擋住'), ('輪廓', '一看就懂在做什麼'))):
        x, y = (X + (i % 2) * 860, 330 + i // 2 * 200)
        ImageDraw.Draw(im).ellipse([x, y, x + 72, y + 72], fill=TEAL)
        text(im, (x + 36, y + 9), str(i + 1), 46, (255, 255, 255), 1, 'ma')
        text(im, (x + 104, y - 6), a, 56, INK, 1)
        text(im, (x + 104, y + 74), b, 44, SUB)
    text(im, (X, 780), '四項都過是「可用」，有一項不過是「有瑕疵」，寫明是哪一項。', 46, INK)
    text(im, (X, 860), '挑之前先寫好這四項，再開始挑。這是 AI 看圖的判讀。', 46, SUB)
    return im


def direction(d):
    def f(t):
        s = SEL['directions'][d]
        im = card(f'{NAMES[d]} {d}')
        for i in range(3):
            x = X + i * 420
            if t >= .1 + i * .6:
                appear(im, cell(d, s['picks'][i], (400, 520), 318, 36), (x, 300), t, .1 + i * .6)
                text(im, (x + 14, 312), SEL['poses'][i], 44, INK, 1)
                tag(im, (x, 838), SEL['scale'][s['level'][i]], 36, LEVEL[s['level'][i]], pad=(16, 7))
                text(im, (x + 4, 902), s['note'][i], 38, INK)
        text(im, (1400, 300), '全部 8 格', 40, SUB)
        for i, q in enumerate(ps.FRAMES):
            x, y = (1400 + (i % 4) * 104, 360 + i // 4 * 226)
            on = q in s['picks'] and t >= .1 + s['picks'].index(q) * .6
            round_paste(im, cell(d, q, (96, 180), 106, 8), (x, y), 8)
            if on:
                ImageDraw.Draw(im).rounded_rectangle([x - 3, y - 3, x + 98, y + 182], 10, outline=CUT, width=5)
            text(im, (x + 48, y + 184), q, 24, CUT if on else SUB, 0, 'ma')
        if 'why_not_default' in s and t >= 1.9:
            a, b = s['why_not_default'].split('：')
            text(im, (X, 978), a + '：' + b, 38, CUT, 0)
        return im
    return f


def result(t):
    n = [sum(l == k for d in ORDER for l in SEL['directions'][d]['level']) for k in ('ok', 'flaw', 'no')]
    im = card(f'24 張：{n[0]} 張可用、{n[1]} 張有瑕疵')
    for c, d in enumerate(ORDER):
        x = X + c * 213
        text(im, (x + 102, 290), f'{NAMES[d]} {d}', 34, TEAL, 1, 'ma')
        for r in range(3):
            y = 340 + r * 212
            round_paste(im, cell(d, SEL['directions'][d]['picks'][r], (204, 204), 122, 8), (x, y), 12)
            ImageDraw.Draw(im).rounded_rectangle([x + 8, y + 176, x + 70, y + 196], 8, fill=LEVEL[SEL['directions'][d]['level'][r]])
    text(im, (X, 990), '綠：可用　橘：有瑕疵。東南、東、東北、西南整組可用。', 38, SUB)
    return im


def measured(t):
    im = card('換圖會不會跳，先量一下')
    v = {d: [MEASURED[d][k]['size'] for k in MEASURED[d] if 'against' in k] for d in ORDER}
    for i, d in enumerate(ORDER):
        x = X + 60 + i * 210
        m = max(abs(s - 1) for s in v[d])
        ImageDraw.Draw(im).rounded_rectangle([x, 640 - max(6, m * 4200), x + 110, 640], 8, fill=LEVEL['flaw'] if m > .04 else LEVEL['ok'])
        text(im, (x + 55, 590 - max(6, m * 4200)), f'{m * 100:.0f}%', 40, INK, 1, 'ma')
        text(im, (x + 55, 654), NAMES[d], 40, INK, 0, 'ma')
    text(im, (X, 310), '頭的大小，跟準備那張差多少', 44, SUB)
    text(im, (X, 760), '最多差 6%，所以同一方向三張用同一個比例，不逐張縮放。', 46, INK)
    text(im, (X, 840), '腳底高度最多差 27 像素（西北），靠平移對齊。', 46, INK)
    text(im, (X, 920), '這只量了大小，還不知道連起來會不會跳。', 46, SUB)
    return im


def after(t):
    im = card('下一步')
    bars(im, [('每張圖各自剪開', '零件只在自己那張圖裡動，不同圖不混著拼。', TEAL), ('在劍最快的那一瞬間換圖', '量那一格跳多少，照實寫。', CUT), ('跟原本 8 格直接播放比', '剪開如果沒有比較好，就寫沒有比較好。', TEAL)])
    text(im, (X, 960), '作者尚未驗收', 46, CUT, 1)
    put(im, add_cover_logo.prepared_logo(), (W - X - 131, 860))
    return im


SCENES = [(5, opening, 1.9), (8, why, 2.2), (9, where, 1.6), (7, rules, 0)] + [(5 if 'why_not_default' in SEL['directions'][d] else 4, direction(d), 2.0) for d in ORDER] + [(8, result, 0), (8, measured, 0), (8, after, 0)]

if __name__ == '__main__':
    if sys.argv[1] == '--stills':
        stills(SCENES, sys.argv[2])
    else:
        print(film(SCENES, sys.argv[1]), 'pictures')
