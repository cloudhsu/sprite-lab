"""The six 1080x1350 pictures of M001, from saved frames of R002 and Layer Lab R051. No image model.
usage: python build_pictures.py [out-dir]      then add the logo: python tools/add_cover_logo.py (or apply() below does it at once)"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(LAB, 'tools'), os.path.join(LAB, '..', 'tools')]
from story_art import *
import add_cover_logo

W, H, M = (1080, 1350, 58)
OUT = os.path.join(LAB, 'devlogs', 'M001_一張現成的圖剪開就能揮砍嗎')
NAMES6 = ['01_主題封面', '02_當時問題', '03_對照觀察', '04_處理流程', '05_結果與限制', '06_這次心得']
AWAY = dict(head=(30, -120), plate=(-215, -95), upper=(-262, 25), fore=(-300, 95), hand=(-300, 165), sword=(-300, 218),
            farm=(190, 25), torso=(0, 0), legB=(-70, 105), legF=(95, 105))
CLOSE = {'E': (5, .55), 'S': (2, .55), 'NE': (2, .55)}


def page(n, foot, dark=False):
    bg, ink, line, mark = ((26, 36, 58), (238, 236, 226), (72, 84, 108), (150, 205, 192)) if dark else (PAPER, INK, LINE, TEAL)
    im = Image.new('RGB', (W, H), bg)
    g = ImageDraw.Draw(im)
    text(im, (M, 54), 'AI 精靈圖實驗日誌', 26, mark)
    text(im, (W - M, 54), f'{n:02d} / 06', 26, mark, anchor='ra')
    g.line([M, 108, W - M, 108], fill=line, width=2)
    g.line([M, 1262, W - M, 1262], fill=line, width=2)
    sub = (170, 178, 190) if dark else SUB
    text(im, (M, 1280), foot, 25, sub)
    text(im, (W - M, 1280), 'Mesh Lab · M001', 25, sub, anchor='ra')
    return im


def put(im, fig, xy=(0, 0)):
    im.paste(fig, xy, fig)


def close(kind, d, size, scale):
    """close-up of shoulder and elbow; the Layer figure is looked at where its hair says the same spot is"""
    i, k = CLOSE[d]
    j = Puppet(d).seq['exposures'][i - 1]['joints']
    c = np.array(j['S']) * k + np.array(j['E']) * (1 - k)
    L, S = (frame('layer', d, i), frame('mesh', d, i))
    return window(L, c + hair(L) - hair(S), scale, size) if kind == 'layer' else window(S, c, scale, size)


def cover():
    im = page(1, 'R002 實際畫面，作者尚未驗收')
    text(im, (M, 134), '2D 精靈圖研究', 32, TEAL)
    text(im, (M, 182), '單張原圖拆件動畫實驗', 64, TEAL, 1)
    text(im, (M, 292), '一張現成的圖，\n剪開就能揮砍嗎？', 84, INK, 2, gap=1.26)
    p = Puppet('SE')
    put(im, p.apart(1, (W, H), .5, (332, 848), AWAY, sticker=6))
    g = ImageDraw.Draw(im)
    dashes(im, (556, 992), (614, 992), w=6)
    g.polygon([(612, 974), (644, 992), (612, 1010)], fill=CUT)
    put(im, p.draw(415, (W, H), .365, (712, 860)))
    text(im, (790, 1118), '同一張圖，自己揮砍', 34, INK, anchor='ma')
    text(im, (790, 1168), '沒有再產一張圖', 30, SUB, anchor='ma')
    return Image.fromarray(np.asarray(add_cover_logo.apply(im.convert('RGBA')).convert('RGB')))


def problem():
    im = page(2, 'Layer 實驗室 R051 的實際畫面')
    text(im, (M, 140), '接縫卡在哪裡？', 76, INK, 2)
    text(im, (M, 252), '手臂、肩甲和身體是分開產的圖，再疊在一起。\n每張圖的顏色和線條都差一點，疊起來就看得到補丁。', 35, SUB)
    a = close('layer', 'E', (964, 470), 3.3)
    round_paste(im, a, (M, 368))
    b = close('layer', 'S', (964, 366), 2.75)
    round_paste(im, b, (M, 862))
    tag(im, (M + 20, 388), '東　主斬', 28, NAVY)
    tag(im, (M + 20, 882), '南　抬肘', 28, NAVY)
    ring(im, (560, 640), 112)
    ring(im, (668, 1034), 88)
    tag(im, (W - M - 20, 778), '邊緣發紫、線斷掉', 34, CUT, 'r')
    tag(im, (W - M - 20, 1168), '袖子比身體藍', 34, CUT, 'r')
    return im


def compare():
    im = page(3, '兩邊同一格、同樣放大倍率')
    n = numbers()['E']
    text(im, (M, 140), '同一格放在一起看', 76, INK, 2)
    w = 470
    text(im, (M + w / 2, 262), 'Layer 分開產圖', 34, SUB, 1, 'ma')
    text(im, (W - M - w / 2, 262), 'Mesh 同一張圖剪開', 34, TEAL, 1, 'ma')
    for r, (d, s, name) in enumerate((('E', 2.25, '東'), ('S', 2.05, '南'))):
        y = 318 + r * 322
        round_paste(im, close('layer', d, (w, 306), s), (M, y))
        round_paste(im, close('mesh', d, (w, 306), s), (W - M - w, y))
        tag(im, (M + 14, y + 14), name, 26, NAVY)
        tag(im, (W - M - w + 14, y + 14), name, 26, NAVY)
    g = ImageDraw.Draw(im)
    y = 980
    c, r = (n['sleeve_body_colour_difference_deltaE76'], n['purple_rim_pixels_8_exposures'])
    for i, (name, a, b, note) in enumerate((('東向紫色邊', r['layer'], r['mesh'], '像素，8 格合計'), ('東向袖子和身體的色差', c['layer'], c['mesh'], 'ΔE，越小越接近'))):
        x = M + i * (w + 24)
        g.rounded_rectangle([x, y, x + w, y + 196], 20, fill=(255, 255, 251), outline=LINE, width=2)
        text(im, (x + 26, y + 20), name, 30, SUB)
        x1 = x + 26
        text(im, (x1, y + 62), str(a), 66, INK, 1)
        x1 += width(str(a), 66, 1) + 18
        dashes(im, (x1, y + 104), (x1 + 44, y + 104), w=5, on=12, off=8)
        g.polygon([(x1 + 46, y + 92), (x1 + 66, y + 104), (x1 + 46, y + 116)], fill=CUT)
        text(im, (x1 + 82, y + 62), str(b), 66, TEAL, 2)
        text(im, (x + 26, y + 146), note, 27, SUB)
    text(im, (M, 1196), '西南和西的色差沒有明顯變好，不是每個方向都一樣。', 32, SUB)
    return im


def steps():
    im = page(4, 'R002 實際零件與畫面，補畫由程式完成')
    text(im, (M, 140), '這次怎麼做', 76, INK, 2)
    p, cw, ch = (Puppet('SE'), 470, 482)
    src = Image.open(os.path.join(ROOT, p.R.spec['source'])).convert('RGBA')
    names = ['挑一張現成的待機圖', '剪成 10 塊', '補上被擋住的地方', '繞著關節轉']
    notes = ['每個方向各一張，不再產圖', '輪廓壓著黑線剪', '紅色是程式補的，另存遮罩', '劍和手臂不縮短']
    for i in range(4):
        x, y = (M + (i % 2) * (cw + 24), 252 + (i // 2) * (ch + 20))
        box = Image.new('RGB', (cw, ch), (255, 255, 251))
        if i == 0:
            bb = src.getchannel('A').point(lambda v: 255 * (v > 60)).getbbox()
            f = src.crop(bb)
            k = 330 / f.height
            f = premultiplied(f, (round(f.width * k), 330))
            put(box, f, (cw // 2 - f.width // 2, 24))
        elif i == 1:
            put(box, p.apart(1, (cw, ch), .222, (258, 158), AWAY, sticker=3))
        elif i == 2:
            put(box, p.apart(1, (cw, ch), .222, (258, 158), AWAY, sticker=3))
            put(box, p.filled((cw, ch), .222, (258, 158), away=AWAY, k=1))
        else:
            for t, al in ((225, 60), (365, 95), (415, 255)):
                f = p.draw(t, (cw, ch), .262, (190, 204))
                f.putalpha(f.getchannel('A').point(lambda v, al=al: v * al // 255))
                put(box, f)
        g = ImageDraw.Draw(box)
        g.rectangle([0, ch - 122, cw, ch], fill=(238, 235, 222))
        g.ellipse([20, ch - 106, 66, ch - 60], fill=CUT)
        text(box, (43, ch - 101), str(i + 1), 32, (255, 255, 255), 1, 'ma')
        text(box, (80, ch - 106), names[i], 36, INK, 1)
        text(box, (80, ch - 54), notes[i], 27, SUB)
        round_paste(im, box, (x, y))
    return im


def results():
    im = page(5, 'AI 看圖判讀，作者尚未驗收')
    text(im, (M, 140), '八個方向的結果', 76, INK, 2)
    v = verdicts()
    say = {'SE': '接縫看不出來', 'E': '側面最適合', 'NE': '肩甲接得住', 'N': '手臂被身體擋住', 'NW': '手臂藏在頭後面', 'SW': '上臂是補畫的', 'S': '不能朝鏡頭砍', 'W': '沒畫右手和劍柄'}
    cw, ch = (232, 402)
    for i, d in enumerate(['SE', 'E', 'NE', 'N', 'NW', 'SW', 'S', 'W']):
        x, y = (M + (i % 4) * (cw + 12), 256 + (i // 4) * (ch + 14))
        f = frame('mesh', d, 5)
        a = np.asarray(f)[..., 3]
        xs, ys = (np.where((a > 100).any(0))[0], np.where((a > 100).any(1))[0])
        s = .4
        box = window(f, ((xs[0] + xs[-1]) / 2, ys[-1] - 128 / s), s, (cw, 286))
        cell = Image.new('RGB', (cw, ch), (255, 255, 251))
        cell.paste(box, (0, 0))
        tag(cell, (10, 10), f'{NAMES[d]} {d}', 24, NAVY, pad=(12, 6))
        c = LEVEL[v[d]['level']]
        ImageDraw.Draw(cell).rectangle([0, 286, cw, 342], fill=c)
        text(cell, (cw / 2, 296), {'ok': '可用', 'flaw': '有瑕疵', 'no': '單張圖做不到'}[v[d]['level']], 32, (255, 255, 255), 1, 'ma')
        text(cell, (cw / 2, 354), say[d], 27, INK, 0, 'ma')
        round_paste(im, cell, (x, y), 18)
    y = 1096
    text(im, (M, y), '西向畫面裡的手臂和劍，是從西南那張圖借來的。', 32, INK)
    text(im, (M, y + 48), '弓步比 Layer 淺，臉和手的細節也比較少。', 32, INK)
    text(im, (M, y + 96), '每張圖只能在畫面平面上轉，轉不出新的角度。', 32, INK)
    return im


def lesson():
    im = page(6, 'AI 整理自這輪量測，作者尚未驗收', dark=True)
    n = numbers()
    light, dim, mint = ((244, 242, 233), (176, 184, 198), (150, 205, 192))
    text(im, (M, 140), '這次學到的事', 76, light, 2)
    good = [d for d in n if n[d]['sleeve_body_colour_difference_deltaE76']['mesh'] < 4]
    lo = [n[d]['sleeve_body_colour_difference_deltaE76'] for d in good]
    items = [('零件來自同一張圖，顏色就接得上', f'{len(good)} 個方向的袖子和身體色差，\n從 {min(q["layer"] for q in lo)}～{max(q["layer"] for q in lo)} 降到 {min(q["mesh"] for q in lo)}～{max(q["mesh"] for q in lo)}。'),
             ('原圖沒畫的，剪不出來', '西向只看得到劍尖，\n沒有右手和劍柄，單張圖做不到。'),
             ('平面轉動，轉不出深度', '弓步比較淺，\n也做不出朝鏡頭砍過來的劍。')]
    y = 274
    g = ImageDraw.Draw(im)
    for i, (a, b) in enumerate(items):
        text(im, (M, y), f'{i + 1}', 76, CUT, 2)
        text(im, (M + 78, y + 6), a, 46, light, 1)
        y2 = text(im, (M + 78, y + 78), b, 35, dim)
        y = y2 + 34
        g.line([M, y - 14, W - M, y - 14], fill=(72, 84, 108), width=2)
        y += 12
    p = Puppet('SE')
    for i, t in enumerate((0, 140, 270, 365, 415, 490)):
        put(im, p.draw(t, (W, H), .2, (112 + i * 154, 1118)))
    return im


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(out, exist_ok=True)
    for n, f in zip(NAMES6, (cover, problem, compare, steps, results, lesson)):
        f().save(os.path.join(out, n + '.png'), optimize=True)


if __name__ == '__main__':
    main()
