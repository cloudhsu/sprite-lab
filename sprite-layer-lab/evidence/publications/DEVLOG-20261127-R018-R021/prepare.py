"""One-time L035 authoring from verified R018–R021 records; fail on existing copy."""
from pathlib import Path
import hashlib
import json
import shutil

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(file, data):
    with file.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def main():
    reports = {n: read(APP / f'evidence/experiments/R{n:03}/outcome.json') for n in range(18, 22)}
    assert all(row['image_calls'] == 0 and row['selection' if n != 18 else 'root_selection'] == 'KEEP_A'
               for n, row in reports.items())
    r18 = read(APP / 'evidence/experiments/R018/checks/F05-report.json')
    r19 = read(APP / 'evidence/experiments/R019/checks/report.json')
    r20 = read(APP / 'evidence/experiments/R020/checks/report.json')
    r21 = read(APP / 'evidence/experiments/R021/checks/report.json')
    assert r18['changed_native1254_RGBA_pixels'] == 180 and r18['selected_pixels_in_target_arc'] == 0
    assert r19['groups']['B-candidate']['opaque_to_transparent'] == 7
    assert r20['changed_RGB_pixels'] == 37 and r20['alpha_changed_pixels'] == 0
    assert r21['permitted_points'] == 37 and r21['actual_changed_RGB_pixels'] == 35
    series = read(APP / 'devlogs/series.json')
    assert max(int(row['post_id'][1:]) for row in series['entries']) == 34
    title = '肩甲的線接回來了為什麼還是退回原版'
    folder = APP / 'devlogs' / ('L035_' + title)
    metadata = APP / 'evidence/publications/LAYER-SERIES/posts/L035'
    assert not folder.exists() and not metadata.exists(), 'Retain existing owner copy'
    folder.mkdir()
    metadata.mkdir()
    assets = BASE / 'assets'
    assets.mkdir()
    (BASE / 'reviews').mkdir()
    font = ImageFont.truetype('C:/Windows/Fonts/msjh.ttc', 26)
    inputs = {
        'A-original': APP / 'evidence/experiments/R016/composites/R016-NW-V004/NW-F05.png',
        'B-full-cap': APP / 'evidence/experiments/R019/composites/B-NW-F05.png',
        'C-hard-ink': APP / 'evidence/experiments/R020/composites/B-NW-F05.png',
        'D-soft-ink': APP / 'evidence/experiments/R021/composites/C-NW-F05.png'}
    for name, path in inputs.items():
        image = Image.open(path).convert('RGBA')
        background = Image.new('RGBA', image.size, '#007f7f')
        background.alpha_composite(image)
        # Identical coordinates and integer diagnostic zoom, no source art writes.
        crop = background.crop((570, 505, 660, 575)).resize((720, 560), Image.Resampling.NEAREST)
        crop.save(assets / (name + '.png'))
    hero = Image.new('RGBA', (1500, 680), '#f3f5ee')
    draw = ImageDraw.Draw(hero)
    for i, (name, label) in enumerate([('A-original', '保留原版 A'), ('B-full-cap', '墨線接回，但甲體擴張／退回')]):
        image = Image.open(assets / (name + '.png')).resize((660, 514), Image.Resampling.NEAREST)
        hero.alpha_composite(image, (i * 750 + 45, 100))
        draw.text((i * 750 + 35, 30), label, font=font, fill='#203d43')
    draw.text((35, 625), '實際同一格開發圖、同座標比較；候選皆未採用。', font=font, fill='#203d43')
    hero.save(assets / 'case-overview.png')
    theme = series['theme']
    heading = '【' + theme + '】'
    body = '''分圖層的好處，是一個部位有問題時，可以保留其他部件，只調整來源或合成。可是調得動，不代表修得好。

這次查左上視角的遠側肩甲，完整來源明明有深色墨線，合成後的外弧卻偏亮。Codex 先固定來源和位置，只補一圈很小的遮罩；Astra 對照實圖後，發現改動沒有落在原本要修的那段，反而多了孤點和短尾。

接著讓完整肩甲露出來，線確實接回了，甲也跟著變厚、向袖外伸出。再把原本的可見區挖空，領側和袖口又出現細縫。這幾版都有保存，但沒有取代原圖。

後來改成鎖住整張透明度，只從同一片肩甲取墨色。37 個色點讓弧線更深，起筆卻像突然貼上去的一小段黑線。最後固定同一批位置，只把兩端漸淡，實際改了 35 點；起筆較柔，收筆也提早淡去，縮覽仍沒有可辨的整體改善。

所以這幾輪最後保留原版，也結束這格的權重試驗。檢查多補了一層：除了確認沒有改壞別處，還要確認修到原來的病灶，再看線條、份量和接縫能不能自然接回。

這是同一格肩甲的局部合成研究，全部沿用已保存的圖層，沒有新的模型產圖。失敗圖、遮罩和每個色點的來源都留下，供下一個問題比較。'''
    fb = heading + '\n\n' + title + '\n\n' + body + '\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    threads = ['1/3 ' + heading + '\n\n' + title + '\n\n這次和 AI 查左上視角的遠側肩甲。Codex 固定來源做局部合成、Astra 對照實圖：墨線接回來，甲體卻變大；換挖孔，又多了領側與袖口細縫。這些候選最後都沒有取代原圖。',
        '2/3 後來鎖住整張透明度，只取同一片肩甲的墨色。37 點硬取色出現突兀起筆；固定同一批位置做兩端漸淡，實改 35 點，起筆較柔、收筆也提早消失，縮覽仍沒有可辨的整體改善。',
        '3/3 這幾輪保留原版，結束這格權重試驗。局部修補除了不改壞別處，也要修到原本的問題，再看線條與接縫是否自然。這是同一格的合成研究，沒有新產人物圖；失敗與來源都留下。 #精靈圖']
    assert all(len(t) <= 420 for t in threads)
    text = fb + '\n\n' + '═' * 22 + '\nThreads：主文與依序回覆\n' + '═' * 22 + '\n\n' + '\n\n'.join(threads) + '\n'
    (folder / '發文內容.txt').write_bytes(b'\xef\xbb\xbf' + text.encode())
    asset = lambda name: {'path': (assets / name).relative_to(APP).as_posix(), 'kind': 'REAL_EXPERIMENT_DIAGNOSTIC'}
    story = {'number': 35, 'post_id': 'L035', 'lab_id': 'layer', 'series_theme': theme, 'title': title,
        'folder': folder.relative_to(APP).as_posix(), 'facebook': fb, 'threads': threads, 'status': 'draft',
        'production': 'COPY_READY_IMAGES_PENDING', 'published_platforms': [], 'images': [], 'concept': 'layers',
        'source_job': BASE.relative_to(APP).as_posix(), 'publication_authority': 'evidence/publications/DEVLOG-20261126/publication-status.json',
        'problem': '完整來源有墨，局部合成卻未必接得自然；原版與所有候選都保留。',
        'change': '分開檢查修到哪裡、輪廓有沒有變，以及線條和接縫是否自然。',
        'remaining': '這幾輪是同一格肩甲的合成研究，候選未採用，沒有新模型產圖或新整套動畫。',
        'steps': [['固定原圖與病灶', '來源、位置與對照先鎖定，改動要確實落在要修的地方。'],
                  ['拆開變因比較', '顯露完整甲、挖孔、硬取色與端部漸淡，各有獨立契約。'],
                  ['看實圖再去留', '同座標三底、1:1與縮覽都看；起筆、份量、接縫有新問題就退回。']],
        'lesson': ['不改壞別處，還要確定修到原病灶。', '墨線接回，也要看甲的份量與袖口接合。', '同一格試驗到停止條件，就保留原版與失敗。'],
        'evidence': [asset('A-original.png')], 'cover_evidence': asset('case-overview.png'),
        'cover_caption': '同一格實際開發圖／候選未採用',
        'pair_evidence': [asset('A-original.png'), asset('B-full-cap.png')],
        'pair_labels': ['A：原版保留', '顯露完整甲：變大、出現細縫／未採用'],
        'comparison_caption': '同一來源、同座標；接回深墨也可能帶出新的外形與接縫問題。',
        'flow_evidence': asset('D-soft-ink.png'), 'flow_caption': '最後的端部漸淡候選／仍未採用',
        'result_rows': [['局部遮罩', 'F05改了180個輸出像素，原病灶框卻沒有命中。'],
                        ['顯露完整甲', '墨線接回，甲體變厚並伸出袖外；挖孔又失去部分承托。'],
                        ['鎖透明度取色', '硬取色37點；漸淡實改35點，仍未取得可替代原版的輪廓。'],
                        ['本輪去留', '原版保留，所有候選、遮罩與逐點來源可追溯。']]}
    save(metadata / 'post.json', story)
    save(BASE / 'stories.json', {'id': 'DEVLOG-20261127-R018-R021', 'series_theme': theme, 'stories': [story]})
    sources = [APP / f'evidence/experiments/R{n:03}/outcome.json' for n in range(18, 22)] + [
        APP / 'evidence/experiments/R018/checks/F05-report.json', APP / 'evidence/experiments/R019/checks/report.json',
        APP / 'evidence/experiments/R020/checks/report.json', APP / 'evidence/experiments/R021/checks/report.json', *inputs.values()]
    receipt = {'id': 'L035-FACTS', 'status': 'DRAFT_PENDING_INDEPENDENT_REVIEW',
        'sources': [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p)} for p in sources],
        'audience': '正在用圖層修精靈圖的獨立開發者', 'promise': '局部安全、病灶覆蓋與畫面自然度要分開驗證',
        'structure': '同一病灶四輪實驗演化，具體退回理由', 'voice_basis': '現有layer日誌與作者修訂',
        'observed': {'rounds': 4, 'image_calls': 0, 'R018_F05_changed': 180, 'target_hits': 0, 'R020_changed': 37, 'R021_allowed': 37, 'R021_changed': 35},
        'roles': {'Codex': 'frozen experiment code, measurement, draft and native card layout', 'Astra': 'existing independent actual-image review'},
        'limits': ['No candidate replaced originalA', 'One NW/F05 diagnostic focus;R018alsoF04/F06', 'No new generation or full animation', 'Game display size unspecified']}
    save(BASE / 'source-receipt.json', receipt)
    save(metadata / 'sources.json', receipt)
    previous = APP / 'evidence/publications/DEVLOG-20261127-R017'
    shutil.copyfile(previous / 'render.html', BASE / 'render.html')
    renderer = (previous / 'render-cards.mjs').read_text(encoding='utf-8').replace('DEVLOG-20261127-R017', 'DEVLOG-20261127-R018-R021')
    (BASE / 'render-cards.mjs').write_bytes(renderer.encode())
    print('L035 authored from four actual rejected trials; six final cards pending')


if __name__ == '__main__':
    main()
