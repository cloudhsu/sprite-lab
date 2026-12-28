"""The video diary of M004, how the shoulder plate follows the arm (R005).
usage: python build_diary.py <out.mp4> <trials of R002> <smooth dir R004> <smooth dir R005> | --stills <dir> <…> <…> <…>"""
import os
import sys

POST = os.path.dirname(os.path.abspath(__file__))
LAB_ = os.path.abspath(os.path.join(POST, '..', '..', '..', '..', '..'))
R5 = os.path.join(LAB_, 'research/experiments/R005')
sys.path[:0] = [os.path.join(LAB_, 'tools')]
from cards import *
import clip
import four

read = lambda p: json.load(open(os.path.join(LAB_, 'research/experiments', p), encoding='utf-8'))
EXAM, VERDICT, DRAWN = (read('R005/exam.json')['totals'], read('R005/verdicts.json')['directions'], read('R005/drawn.json'))
S2 = {d: read(f'R002/frames/{d}/sequence.json')['smooth'] for d in ('SE', 'E', 'NE', 'S')}
S4 = {d: read(f'R004/frames/{d}/sequence.json')['smooth'] for d in ('SE', 'E', 'NE', 'N', 'S')}
ORDER = four.ORDER
GREY = (92, 100, 108)
card = lambda title: sheet(title, 4)
DIRS = {}


def near(folder, d, k, joints, half, size, dy=0):
    """the shoulder at 1/30 s number k"""
    im = Image.new('RGBA', (1254, 1254), STAGE + (255,))
    im.alpha_composite(Image.open(f'{folder}/{d}/{k:02d}.png').convert('RGBA'))
    x, y = joints[d][k]['joints']['S']
    q = half * size[1] / size[0]
    return im.resize(size, Image.LANCZOS, box=(x - half, y - q + dy, x + half, y + q + dy)).convert('RGB')


def trial(rule, d, k, size, half=100):
    return near(f'{DIRS["trials"]}/{d}', rule, k, {rule: S2[d]}, half, size)


def drawn(d, f, size, half=110):
    im = four.ps.picture(d, f)
    v = DRAWN[d][f]['middle']
    k = four.pose_place(d)[0]      # one body height with the other figures
    r = half / k
    c = Image.new('RGBA', im.size, STAGE + (255,))
    c.alpha_composite(im.convert('RGBA'))
    x, y = (q / 4 for q in v)
    return c.resize(size, Image.LANCZOS, box=(x - r, y - r * size[1] / size[0], x + r, y + r * size[1] / size[0])).convert('RGB')


def opening(t):
    im = card('')
    put(im, add_cover_logo.prepared_logo(), (X, 170))
    text(im, (X, 372), '肩甲怎麼\n貼著身體轉？', 100, INK, 2, gap=1.35)
    text(im, (X, 690), 'R005｜2026-12-28', 42, SUB)
    text(im, (X, 752), '這支影片就是這一篇日誌。', 42, SUB)
    tag(im, (X, 850), '作者尚未驗收', 42, NAVY, pad=(24, 12))
    n = int(t / .8) % 2
    round_paste(im, trial('P4b' if n else 'P0', 'SE', 6, (780, 700), 110), (1030, 220), 16)
    tag(im, (1050, 240), '新規則' if n else '原本', 40, TEAL if n else CUT, pad=(16, 8))
    text(im, (1420, 940), '同一張圖、同一個動作，只差肩甲的規則', 34, SUB, 0, 'ma')
    return im


def wrong(t):
    im = card('手抬起來，肩甲停在胸前')
    for i, (k, f, a, b) in enumerate(((6, 'F03', '舉劍', 0), (12, 'F05', '前刺', 1))):
        x = X + i * 860
        round_paste(im, trial('P0', 'SE', k, (410, 500)), (x, 290), 16)
        round_paste(im, drawn('SE', f, (410, 500), 100), (x + 420, 290), 16)
        tag(im, (x + 12, 302), f'{a}：剪開的', 34, CUT, pad=(12, 6))
        tag(im, (x + 432, 302), f'{a}：原本畫的', 34, TEAL, pad=(12, 6))
    text(im, (X, 840), '剪開的肩甲是一整塊硬片，只跟手臂轉 35%。', 50, INK, 1)
    text(im, (X, 920), '畫好的肩甲會轉、會變窄，一直蓋住肩頭。拿它當答案。', 50, TEAL, 1)
    return im


def measured(t):
    im = card('先量畫好的肩甲')
    sheet_ = Image.open(f'{R5}/drawn/SE.png')
    for i, k in enumerate((1, 2, 3, 5, 6)):
        q = sheet_.crop((k % 5 * 260, k // 5 * 260, k % 5 * 260 + 260, k // 5 * 260 + 260)).resize((330, 330), Image.LANCZOS)
        if t >= i * .35:
            round_paste(im, q, (X + i * 342, 280), 14)
    text(im, (X, 640), '紅框是肩甲，紅線是開口的方向，藍線是上臂。五個方向、33 格。', 38, SUB)
    bars(im, [('跟著手臂轉大約八成', '原本的做法只有 35%。', TEAL)], 712, 0)
    bars(im, [('舉高時變窄', '東南和南剩七成。', TEAL)], 712, 0, X + 680)
    bars(im, [('一直蓋住肩頭', '是肩頭自己在動。', TEAL)], 712, 0, X + 1180)
    text(im, (X, 920), '所以要改的是：蓋在手臂根部，照這個角度轉，照這個比例變窄。', 48, INK, 1)
    return im


def exam(t):
    im = card('考試：同一塊肩甲，貼得上幾格？')
    text(im, (X, 270), '一張圖擺成畫好的 21 種手臂角度，位置、方向、寬窄都過才算貼。考哪一格，就不先看那一格。', 38, SUB)
    rows = (('現在：硬片，跟 35%', 'P0 硬片繞手臂 35%', CUT), ('硬片，繞領口轉', 'P1b 硬片繞領口 60%', GREY), ('用網格軟彎', 'P2b 軟彎 100%', GREY), ('照畫好的走，從領口算', 'P4a 照畫好的走，從領口算', TEAL), ('照畫好的走，蓋住肩頭', 'P4b 照畫好的走，蓋在手臂根部', TEAL))
    text(im, (X + 1010, 344), '從領口量', 36, SUB, 1, 'ma')
    text(im, (X + 1470, 344), '從手臂根部量', 36, SUB, 1, 'ma')
    for i, (n, k, c) in enumerate(rows):
        y = 404 + i * 98
        text(im, (X, y + 8), n, 46, INK, 1 if c == TEAL else 0)
        for j, q in enumerate(('fits', 'fits_from_arm_root')):
            x = X + 830 + j * 460
            v = EXAM[k][q] if t >= .3 + i * .3 else 0
            ImageDraw.Draw(im).rounded_rectangle([x, y, x + 330, y + 70], 12, fill=LINE)
            if v:
                ImageDraw.Draw(im).rounded_rectangle([x, y, x + 330 * v / 21, y + 70], 12, fill=c)
                text(im, (x + 346, y + 8), str(v), 48, INK, 1)
    text(im, (X, 916), '兩種量法各有一個贏家。剪開的圖裡，肩頭不會自己抬，', 44, INK)
    text(im, (X, 976), '所以從領口量準的，動起來反而滑到胸口。選蓋住肩頭的。', 44, INK, 1)
    return im


def broken(t):
    im = card('試壞的也留著')
    for i, (r, k, n, s) in enumerate((('P1', 7, '繞領口轉', '手一舉高，\n整片甩到手臂外面'), ('P2', 8, '用網格軟彎', '亮邊捲成鉤子'), ('P3', 9, '手臂壓在上面', '肩甲只剩一圈邊'), ('P4a', 14, '從領口算', '前刺時滑到胸口，\n袖子圓頭露出來'))):
        if t >= i * .6:
            x = X + i * 430
            round_paste(im, trial(r, 'SE', k, (406, 480)), (x, 290), 16)
            tag(im, (x + 12, 302), n, 34, CUT, pad=(12, 6))
            text(im, (x + 6, 792), s, 44, INK, gap=1.4)
    text(im, (X, 966), '軟彎的分數比原本好，但看圖就是壞的，所以不選。', 44, INK, 1)
    return im


def cutting(t):
    im = card('三張圖的版本：把肩甲單獨剪出來')
    k = ease(min(1, max(0, t - .3) / 1.2))
    for i, p in enumerate(('SE-3', 'E-2', 'NE-1')):
        m = read('R005/plates/plates.json')['pictures'][p]['layers']
        s = read(f'R004/rigs/{p}.json')['joints']['S']
        c = Image.new('RGBA', (900, 900), STAGE + (255,))
        for n in ('body', 'plate'):
            a = Image.open(f'{R5}/plates/{p}/{n}.png').convert('RGBA')
            o = (m[n]['at'][0] - s[0] + 450 + (round(-150 * k) if n == 'plate' else 0), m[n]['at'][1] - s[1] + 420 + (round(-150 * k) if n == 'plate' else 0))
            q = Image.new('RGBA', c.size)
            q.paste(a, (round(o[0]), round(o[1])))
            c.alpha_composite(q)
        q = c.crop((170, 130, 730, 690)).resize((550, 550), Image.LANCZOS).convert('RGB')
        round_paste(im, q, (X + i * 575, 280), 16)
        tag(im, (X + i * 575 + 14, 294), ('東南 收招', '東 主斬', '東北 準備')[i], 34, NAVY, pad=(12, 6))
    text(im, (X, 866), '13 張圖有整片肩甲，剪出來之後，底下用程式補成衣服的顏色。', 46, INK)
    text(im, (X, 936), '東的準備圖只露半片，北的收招圖只露一條邊，沒有改。', 46, SUB)
    return im


def pairs(t):
    im = card('同一格，原本和新規則')
    for i, (d, k) in enumerate((('SE', 19), ('E', 15), ('NE', 14), ('N', 5), ('S', 4))):
        x = X + i * 344
        for r, (f, c) in enumerate(((DIRS['before'], CUT), (DIRS['after'], TEAL))):
            round_paste(im, near(f, d, k, S4, 84, (330, 330)), (x, 270 + r * 342), 14)
            tag(im, (x + 10, 280 + r * 342), NAMES[d] + ('　新' if r else '　原本'), 32, c, pad=(12, 6))
    text(im, (X, 976), '原本的邊緣會疊成兩片或裂開，現在是一片。', 46, INK, 1)
    return im


def left(t):
    im = card('還沒解決的')
    bars(im, [('換圖那一瞬間，肩甲方向還是會跳', '東南換主斬差 126 度：兩張圖的上臂本來就朝不同方向。', CUT), ('手臂直直舉過頭，沒有畫好的可以量', '肩甲停在最後量到的角度，手過正上方時換邊。', CUT), ('北的袖子圓頭會露出來', '肩頭被肩甲蓋住，點不準位置，只改了角度和寬窄。', CUT)], 300, 200)
    text(im, (X, 930), '11 次換圖平均：肩甲方向差 46 度降到 36 度，沒有歸零。', 46, INK)
    return im


def judged(t):
    im = card('肩甲：2 個可用、3 個有瑕疵、3 個看不到')
    for i, d in enumerate(ORDER):
        x, y = (X + i % 4 * 430, 270 + i // 4 * 380)
        q = Image.new('RGBA', (1254, 1254), STAGE + (255,))
        q.alpha_composite(Image.open(f'{R5}/frames/{d}/F05.png').convert('RGBA'))
        round_paste(im, q.crop((170, 300, 1080, 900)).resize((410, 270), Image.LANCZOS).convert('RGB'), (x, y), 14)
        v = VERDICT[d]
        tag(im, (x + 10, y + 10), NAMES[d], 34, LEVEL[v['level']] if v['level'] in LEVEL else GREY, pad=(12, 6))
        text(im, (x + 4, y + 282), v['short'], 40, INK)
    text(im, (X, 1022), 'AI 看圖判讀，作者尚未驗收。', 32, SUB)
    return im


def after(t):
    im = card('下一個實驗：原本 8 格當關鍵圖')
    for i, f in enumerate(four.ps.FRAMES):
        q = four.cell('pose', 'SE', i + 1, 206, 250, (330, 200, 1130, 1171))
        round_paste(im, q, (X + i * 214, 290), 12)
        tag(im, (X + i * 214 + 8, 298), f'{i + 1}', 30, NAVY, pad=(10, 4))
    text(im, (X, 600), '每個手臂角度都有自己畫好的肩甲、手和頭，', 50, INK)
    text(im, (X, 676), '零件只補中間那幾格。兩邊的好處能不能都留住？', 50, INK, 1)
    text(im, (X, 800), '另外畫一片舉過頭的肩甲，往後排，需要才做。', 44, SUB)
    text(im, (X, 960), '作者尚未驗收', 46, CUT, 1)
    put(im, add_cover_logo.prepared_logo(), (W - X - 131, 860))
    return im


def scenes(trials, before, final):
    DIRS.update(trials=trials, before=before, after=final)
    return [(4, opening, 4)] + [(p.seconds, p, p.seconds) for p in clip.m004(trials, before, final)] + [
        (8, wrong, 0), (10, measured, 1.8), (11, exam, 2), (8, broken, 2.1), (8, cutting, 1.8), (8, pairs, 0), (9, left, 0), (8, judged, 0), (8, after, 0)]


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--stills':
        os.makedirs(a[1], exist_ok=True)
        for i, (n, f, still) in enumerate(scenes(*a[2:5])):
            f(min(n, still) if not isinstance(f, clip.Page) else .45).save(f'{a[1]}/{i:02d}.png')
    else:
        s = scenes(*a[1:4])
        print(film(s, a[0]), 'pictures', round(sum(q[0] for q in s), 2), 'seconds')
