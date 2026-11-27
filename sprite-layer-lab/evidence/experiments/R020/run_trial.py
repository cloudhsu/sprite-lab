"""Single frozen local RGB transfer; alpha and geometry remain exact."""
from pathlib import Path
import copy
import hashlib
import json
import sys

import numpy as np
from scipy.ndimage import binary_erosion, label
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sys.path.insert(0, str(APP / 'tools'))
from export_locked_frame import compose_locked
from record_workflow_step import record_event

read = lambda p: json.loads(p.read_text(encoding='utf-8'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rel = lambda p: p.relative_to(APP).as_posix()


def put(file, data):
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def main():
    contract = read(BASE / 'contracts/trial-v1.json')
    for row in read(BASE / 'inputs/source-receipt.json')['sources']:
        assert sha(APP / row['path']) == row['sha256']
    a = np.array(Image.open(APP / contract['baseline']).convert('RGBA'))
    source = np.array(Image.open(APP / contract['source']).convert('RGBA'))
    dx, dy = contract['translation_xy']
    for first, second in zip(contract['observed_source_endpoints'], contract['observed_target_endpoints']):
        assert [second[0] - first[0], second[1] - first[1]] == [dx, dy]
    dark = (source[:, :, 3] >= contract['source_alpha_min']) & (source[:, :, :3].max(2) <= contract['source_dark_rgb_each_channel_max'])
    components, _ = label(dark, np.ones((3, 3)))
    sx, sy = contract['source_arc_component_seed']
    selected_component = int(components[sy, sx])
    assert selected_component != 0
    connected = components == selected_component
    support = a[:, :, 3] >= contract['alpha_support_min']
    band = support & ~binary_erosion(support, np.ones((3, 3)), iterations=2)
    x0, y0, x1, y1 = contract['target_roi_half_open1254']
    roi = np.zeros(support.shape, bool)
    roi[y0:y1, x0:x1] = True
    protect512 = Image.open(APP / 'evidence/experiments/R016/formal-layers/R016-NW-V004/F05/protected-head-mask512.png')
    protect = np.array(protect512.resize((1254, 1254), Image.Resampling.NEAREST)) > 0
    chosen = np.zeros_like(roi)
    mappings = []
    b = a.copy()
    for y, x in np.argwhere(roi & band & ~protect):
        sy, sx = int(y - dy), int(x - dx)
        if not connected[sy, sx]:
            continue
        chosen[y, x] = True
        b[y, x, :3] = source[sy, sx, :3]
        mappings.append({'destination_xy': [int(x), int(y)], 'source_xy': [sx, sy],
                         'source_RGBA': source[sy, sx].tolist(), 'original_RGBA': a[y, x].tolist(),
                         'output_RGBA': b[y, x].tolist()})
    endpoint_checks = [{'source': first, 'target': second, 'selected': bool(chosen[second[1], second[0]])}
                       for first, second in zip(contract['observed_source_endpoints'], contract['observed_target_endpoints'])]
    put(BASE / 'checks/mapping.json', {'translation_xy': [dx, dy], 'endpoints': endpoint_checks, 'mappings': mappings,
        'selection_is_post_observation_not_blind': True})
    assert chosen.any(), 'No eligible ink; stop without tuning'
    assert all(row['selected'] for row in endpoint_checks), 'Endpoint incompatible; stop without tuning'
    assert np.array_equal(a[:, :, 3], b[:, :, 3])
    assert not np.any(a[~chosen] != b[~chosen])
    assert not np.any(a[protect] != b[protect])
    Image.fromarray((chosen * 255).astype('uint8')).save(BASE / 'masks/actual-material-mask1254.png')
    Image.fromarray((band * 255).astype('uint8')).save(BASE / 'masks/alpha-inner-band1254.png')
    outside = a.copy()
    outside[chosen] = 0
    patch = b.copy()
    patch[~chosen] = 0
    for name, pixels in [('original-outside-material', outside), ('same-source-RGB-original-alpha', patch)]:
        Image.fromarray(pixels).save(BASE / 'layers' / (name + '.png'))
    original_recipe = read((APP / contract['baseline']).with_suffix('.json'))
    recipe = copy.deepcopy(original_recipe)
    recipe.update(id='R020-B-NW-F05', version='R020-B', original_layer_lineage=original_recipe['layers'],
                  material_mapping='evidence/experiments/R020/checks/mapping.json', owner_acceptance='NOT_REVIEWED')
    recipe['layers'] = [{'id': name, 'role': 'FORMAL_AI_PATCH', 'source': rel(BASE / 'layers' / (name + '.png')),
        'sha256': sha(BASE / 'layers' / (name + '.png')), 'paste_xy': [0, 0]}
        for name in ['original-outside-material', 'same-source-RGB-original-alpha']]
    final, log = compose_locked(recipe, APP)
    assert np.array_equal(b, np.array(final))
    final.save(BASE / 'composites/B-NW-F05.png')
    put(BASE / 'composites/B-NW-F05.json', recipe)
    font = ImageFont.truetype('C:/Windows/Fonts/msjh.ttc', 21)
    board = Image.new('RGBA', (1200, 950), '#f4f5ef')
    draw = ImageDraw.Draw(board)
    box = [570, 505, 645, 560]
    for column, (name, pixels) in enumerate([('A 原樣', a), ('B 同源RGB／alpha全保留', b)]):
        for row, color in enumerate(['#eef2ef', '#202934', '#007f7f']):
            background = Image.new('RGBA', (1254, 1254), color)
            background.alpha_composite(Image.fromarray(pixels))
            crop = background.crop(tuple(box)).resize((450, 330), Image.Resampling.NEAREST)
            crop = crop.resize((360, 264), Image.Resampling.NEAREST)
            board.alpha_composite(crop, (column * 600 + 90, row * 310 + 40))
            draw.text((column * 600 + 15, row * 310 + 8), name, font=font, fill='#203d43')
    board.save(BASE / 'previews/A-B-three-backgrounds.png')
    normal = Image.new('RGBA', (1536, 570), '#f4f5ef')
    draw = ImageDraw.Draw(normal)
    for column, color in enumerate(['#eef2ef', '#202934', '#007f7f']):
        for index, pixels in enumerate([a, b]):
            background = Image.new('RGBA', (1254, 1254), color)
            background.alpha_composite(Image.fromarray(pixels))
            tile = background.resize((256, 256), Image.Resampling.LANCZOS)
            normal.alpha_composite(tile, (column * 512 + index * 256, 70))
        draw.text((column * 512 + 20, 25), 'A 原樣    ／    B 局部墨色', font=font, fill='#203d43')
    draw.text((20, 380), '256px畫布縮覽：檢查局部線條是否突兀；實際遊戲顯示尺寸尚未指定。', font=font, fill='#203d43')
    normal.save(BASE / 'previews/A-B-small-view.png')
    report = {'status': 'MECHANICAL_PASS_ACTUAL_ART_REVIEW_REQUIRED', 'changed_RGB_pixels': int(np.any(a != b, axis=2).sum()),
        'selected_source_points': len(mappings), 'alpha_changed_pixels': 0, 'outside_mask_RGBA_changes': 0,
        'protected_head_RGBA_changes': 0, 'support_or_silhouette_changes': 0, 'pivot_or_scale_changes': 0,
        'transparent_canvas_replay_difference': 0, 'guide_raster_reads': log['guide_raster_reads'],
        'baseline_sha256': sha(APP / contract['baseline']), 'output_sha256': sha(BASE / 'composites/B-NW-F05.png'),
        'source_sha256': sha(APP / contract['source']), 'translation_xy': [dx, dy], 'endpoint_checks': endpoint_checks,
        'image_generation_calls': 0, 'scope': 'one observed NW/F05 local material composition; not naturally co-fitting full source or a blind trial',
        'owner_acceptance': 'NOT_REVIEWED'}
    put(BASE / 'checks/report.json', report)
    record_event(APP, {'event_id': 'R020-S02-MATERIAL', 'round_id': 'R020', 'actor': 'root', 'action': 'atk01',
        'direction': 'NW', 'frame': 'F05', 'stage': 'compose', 'execution': 'DONE', 'verdict': 'REVIEW',
        'operation': 'One frozen same-source RGB arc translation, all original alpha retained; exact fresh-canvas replay',
        'reason': 'Test local ink while avoiding shape/gap changes demonstrated in R018/R019',
        'inputs': ['evidence/experiments/R020/contracts/trial-v1.json'],
        'outputs': ['evidence/experiments/R020/checks/report.json', 'evidence/experiments/R020/checks/mapping.json',
                    'evidence/experiments/R020/composites/B-NW-F05.png', 'evidence/experiments/R020/previews/A-B-three-backgrounds.png'],
        'checks': [{'name': 'all_alpha_and_outside_scope', 'verdict': 'PASS'}, {'name': 'art_naturalness', 'verdict': 'REVIEW'}],
        'owner_review': {'status': 'NOT_REVIEWED', 'source': None}})
    print(json.dumps(report))


if __name__ == '__main__':
    main()
