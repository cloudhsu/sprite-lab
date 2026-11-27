"""R017 readable same-coordinate evidence; retain first-pass small boards."""
from pathlib import Path
import copy
import hashlib
import json
import sys

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sys.path.insert(0, str(APP / 'tools'))
from record_workflow_step import record_event

read = lambda p: json.loads(p.read_text(encoding='utf-8'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
font = ImageFont.truetype('C:/Windows/Fonts/msjh.ttc', 22)
small = ImageFont.truetype('C:/Windows/Fonts/msjh.ttc', 17)
colors = [('淺灰白', '#eef2ef'), ('深藍', '#202934'), ('青綠', '#007f7f')]


def save_image(file, image):
    assert not file.exists(), file
    image.save(file)


def crop_board(image, box, title, file):
    board = Image.new('RGBA', (1200, 800), '#f4f5ee')
    draw = ImageDraw.Draw(board)
    crop = image.crop(tuple(box))
    scale = min(4, 370 / crop.width, 620 / crop.height)
    for i, (name, color) in enumerate(colors):
        back = Image.new('RGBA', crop.size, color)
        back.alpha_composite(crop)
        back = back.resize((round(crop.width * scale), round(crop.height * scale)), Image.Resampling.NEAREST)
        board.alpha_composite(back, (i * 400 + (400 - back.width) // 2, 80))
        draw.text((i * 400 + 14, 30), name + ' / 同座標', font=font, fill='#203e43')
    draw.text((20, 720), title, font=font, fill='#203e43')
    draw.text((20, 759), '原生裁窗 ' + str(box) + '；檢視倍率 ' + f'{scale:.2f}x；原圖像素未修改', font=small, fill='#526a70')
    save_image(file, board)


def publish_catalog(rows):
    viewer_file = APP / 'viewer/catalog.json'
    before = viewer_file.read_bytes()
    catalog = json.loads(before)
    assert not any(v['id'] == 'R017-DIAG' for v in catalog['versions'])
    baseline = next(v for v in catalog['versions'] if v['id'] == 'R016-V002')
    entry = copy.deepcopy(baseline)
    entry.update(id='R017-DIAG', label='R017 · 邊緣警示定位／原圖未修',
        status='DIAGNOSTIC_NOT_ART_REPAIR', artifact_kind='MODEL_ART_DIAGNOSTIC',
        record='../evidence/experiments/R017/WORKFLOW.md', review_ready=False,
        note='沿用R016全部八方向原圖與745ms時間；本輪僅四格新診斷，沒有新人物或64格修復。',
        owner_acceptance='NOT_REVIEWED')
    for direction, value in entry['directions'].items():
        value['status'] = 'BASELINE_RETAINED_NOT_REPAIRED'
        value['note'] = '本輪沿用原始逐格與連播；只有標示的四格新增診斷。'
        for frame in value['frames']:
            row = next((r for r in rows if r['direction'] == direction and r['frame'] == frame['id']), None)
            if row:
                folder = BASE / 'checks/actual' / (direction + '-' + frame['id'])
                diag = lambda id, label, path: {'id': id, 'label': label, 'image': '../' + path.relative_to(APP).as_posix()}
                frame['diagnostics'] = [diag('R017-flags', '近灰警示位置：橙色在alpha支撐內部／非缺陷真值', folder / 'flag-location-overlay.png'),
                    diag('R017-backgrounds', '同座標三種底色／原圖未改', folder / 'same-crop-three-backgrounds-v2.png'),
                    diag('R017-known-answer', '已知答案A/B/C／合成測試不是人物成品', BASE / 'previews/synthetic-A-B-C.png')] + frame.get('diagnostics', [])
                if direction in ['S', 'W']:
                    name = 'S-F02-blade-protection-v2.png' if direction == 'S' else 'W-F05-tip-protection-v2.png'
                    frame['diagnostics'].insert(0, diag('R017-protection', '刀面／細刀尖保護對照：原像素保留', BASE / 'previews' / name))
                frame['sources'] = [{'label': 'R017四格實測與限制', 'path': '../evidence/experiments/R017/checks/actual/report.json'}] + frame.get('sources', [])
    (BASE / 'history/catalog-before-R017.json').write_bytes(before)
    catalog['versions'].append(entry)
    (BASE / 'composites/R017-DIAG/index.json').write_bytes((json.dumps(entry, ensure_ascii=False, indent=2) + '\n').encode())
    viewer_file.write_bytes((json.dumps(catalog, ensure_ascii=False, indent=2) + '\n').encode())


def main():
    rows = read(BASE / 'checks/actual/report.json')['rows']
    for row in rows:
        key = row['direction'] + '-' + row['frame']
        image = Image.open(APP / row['input']).convert('RGBA')
        folder = BASE / 'checks/actual' / key
        crop_board(image, row['cap_crop_native1254'], key + ' / 局部接合與輪廓', folder / 'same-crop-three-backgrounds-v2.png')
    s = Image.open(APP / rows[0]['input']).convert('RGBA')
    crop_board(s, [495, 320, 541, 500], 'S-F02 刀面：兩個查核點位於深色墨線之間', BASE / 'previews/S-F02-blade-protection-v2.png')
    w = Image.open(APP / rows[3]['input']).convert('RGBA')
    crop_board(w, [65, 495, 160, 555], 'W-F05 細刀尖：原始像素完整保留', BASE / 'previews/W-F05-tip-protection-v2.png')
    locator = Image.new('RGBA', (1254, 1254), '#007f7f')
    locator.alpha_composite(s)
    draw = ImageDraw.Draw(locator)
    draw.rectangle((495, 320, 541, 500), outline='#ff9b14', width=4)
    draw.rectangle((510, 330, 517, 494), outline='#f52c48', width=2)
    draw.text((555, 350), '刀面保護對照', font=font, fill='white')
    save_image(BASE / 'previews/S-F02-blade-location-v2.png', locator)
    actual = Image.new('RGBA', (1200, 900), '#f4f5ee')
    draw = ImageDraw.Draw(actual)
    crop = Image.new('RGBA', (100, 200), '#007f7f')
    crop.alpha_composite(s, (-470, -310))
    crop = crop.resize((300, 600), Image.Resampling.NEAREST)
    actual.alpha_composite(crop, (70, 180))
    draw.text((430, 180), 'S/F02：警示不等於白暈', font=font, fill='#203e43')
    for i, text in enumerate(['刀面盒內有 1,008 個命中像素', '兩個查核點在刀面內部', '這不代表逐點確認 1,008 個誤報', '先定位，再判斷是否修圖', '人物原圖：0 像素變更']):
        draw.text((430, 260 + i * 88), text, font=font, fill='#203e43')
    save_image(BASE / 'previews/blade-warning-explainer.png', actual)
    # Publication-safe individual fixture comparisons; code-native, not game art.
    for stem, suffix in [('pale-clean', 'clean-metal'), ('translucent-metal-clean', 'translucent-metal')]:
        for group in ['B', 'C']:
            part = Image.open(BASE / 'synthetic' / stem / (group + '.png')).convert('RGBA')
            panel = Image.new('RGBA', (128, 128), '#007f7f')
            panel.alpha_composite(part)
            save_image(BASE / 'previews' / (suffix + '-' + group + '.png'), panel.resize((640, 640), Image.Resampling.NEAREST))
    publish_catalog(rows)
    report = {'presentation_v1': 'Retained; thumbnail did not enlarge and two crops omitted intended blade/tip examples',
        'presentation_v2': 'Explicit blade and tip ROIs plus aspect-preserving up-to4x same-coordinate views',
        'deviations': ['Contract called first background white; actual inherited palette is light gray-white #eef2ef. Metrics retain actual color.'],
        'source_art_changed': False, 'viewer_existing_64_final_images_changed': False,
        'RGB_candidate_limits': 'alpha>=250 includes250..254; nearest core has no material/connected-component check; clean uniform controls do not establish cross-material safety'}
    (BASE / 'checks/presentation-and-deviations.json').write_bytes((json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode())
    record_event(APP, {'event_id': 'R017-S04-PRESENTATION', 'round_id': 'R017', 'actor': 'root', 'action': 'atk01',
        'direction': 'S', 'frame': 'F02', 'stage': 'frame_review', 'execution': 'DONE', 'verdict': 'REVIEW',
        'operation': 'Improve readable same-coordinate crops and add diagnostic views to existing viewer',
        'reason': 'Astra found blade/tip absent from first crop and root found lack of enlargement; retain v1 and measured results',
        'inputs': ['evidence/experiments/R017/checks/actual/report.json'],
        'outputs': ['evidence/experiments/R017/previews/S-F02-blade-protection-v2.png',
            'evidence/experiments/R017/previews/W-F05-tip-protection-v2.png',
            'evidence/experiments/R017/checks/presentation-and-deviations.json'],
        'checks': [{'name': 'source_art_RGBA_change', 'verdict': 'PASS', 'value': 0}],
        'owner_review': {'status': 'NOT_REVIEWED', 'source': None}})
    print('Published R017-DIAG:64 original frames retained;4 newly measured diagnostics;v2 blade/tip crops')


if __name__ == '__main__':
    main()
