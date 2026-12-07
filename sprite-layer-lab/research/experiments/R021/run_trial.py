"""Single endpoint-weight ablation over the frozen R020 pixel mapping."""
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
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
    with file.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def main():
    contract = read(BASE / 'contracts/trial-v1.json')
    for row in read(BASE / 'inputs/source-receipt.json')['sources']:
        assert sha(APP / row['path']) == row['sha256']
    mappings = read(APP / contract['mapping_source'])['mappings']
    assert len(mappings) == 37
    a = np.array(Image.open(APP / contract['original']).convert('RGBA'))
    b = np.array(Image.open(APP / 'evidence/experiments/R020/composites/B-NW-F05.png').convert('RGBA'))
    c = a.copy()
    allowed = np.zeros(a.shape[:2], bool)
    start = np.array(contract['start'], float)
    end = np.array(contract['end'], float)
    axis = end - start
    rows = []
    def smooth(value):
        u = float(np.clip(value / .25, 0, 1))
        return u * u * (3 - 2 * u)
    for item in mappings:
        x, y = item['destination_xy']
        allowed[y, x] = True
        t = float(np.clip(np.dot(np.array([x, y]) - start, axis) / np.dot(axis, axis), 0, 1))
        weight = smooth(t) * smooth(1 - t)
        original = a[y, x, :3].astype(float)
        source = np.array(item['source_RGBA'][:3], float)
        c[y, x, :3] = np.rint((1 - weight) * original + weight * source).astype('uint8')
        rows.append({**item, 't': t, 'weight': weight, 'output_RGBA': c[y, x].tolist()})
    changed = np.any(a != c, axis=2)
    assert not changed[~allowed].any()
    assert np.array_equal(a[:, :, 3], c[:, :, 3])
    for x, y in [contract['start'], contract['end']]:
        assert np.array_equal(c[y, x], a[y, x])
    outside, patch = a.copy(), c.copy()
    outside[changed] = 0
    patch[~changed] = 0
    for name, pixels in [('original-outside-RGB', outside), ('weighted-source-original-alpha', patch)]:
        Image.fromarray(pixels).save(BASE / 'layers' / (name + '.png'))
    Image.fromarray((allowed * 255).astype('uint8')).save(BASE / 'masks/37-permitted-points.png')
    Image.fromarray((changed * 255).astype('uint8')).save(BASE / 'masks/actual-RGB-changes.png')
    recipe = read(APP / 'evidence/experiments/R020/composites/B-NW-F05.json')
    recipe.update(id='R021-C-NW-F05', version='R021-C', owner_acceptance='NOT_REVIEWED')
    recipe['layers'] = [{'id': name, 'role': 'FORMAL_AI_PATCH', 'source': rel(BASE / 'layers' / (name + '.png')),
        'sha256': sha(BASE / 'layers' / (name + '.png')), 'paste_xy': [0, 0]}
        for name in ['original-outside-RGB', 'weighted-source-original-alpha']]
    recipe['material_mapping'] = rel(BASE / 'checks/weighted-mapping.json')
    final, log = compose_locked(recipe, APP)
    assert np.array_equal(c, np.array(final))
    final.save(BASE / 'composites/C-NW-F05.png')
    put(BASE / 'composites/C-NW-F05.json', recipe)
    put(BASE / 'checks/weighted-mapping.json', {'original_mapping': contract['mapping_source'], 'rows': rows})
    board = Image.new('RGBA', (1500, 1080), '#f3f5ee')
    draw = ImageDraw.Draw(board)
    font = ImageFont.truetype('C:/Windows/Fonts/msjh.ttc', 21)
    box = [570, 505, 645, 560]
    for column, (name, pixels) in enumerate([('A 原樣', a), ('B R020硬取色', b), ('C R021兩端漸淡', c)]):
        for row, color in enumerate(['#eef2ef', '#202934', '#007f7f']):
            background = Image.new('RGBA', (1254, 1254), color)
            background.alpha_composite(Image.fromarray(pixels))
            crop = background.crop(tuple(box)).resize((450, 330), Image.Resampling.NEAREST)
            board.alpha_composite(crop, (column * 500 + 25, row * 355 + 25))
            draw.text((column * 500 + 15, row * 355 + 2), name, font=font, fill='#203d43')
    board.save(BASE / 'previews/A-B-C-three-backgrounds.png')
    normal = Image.new('RGBA', (1536, 600), '#f3f5ee')
    draw = ImageDraw.Draw(normal)
    for index, (name, pixels) in enumerate([('A 原樣', a), ('B 硬取色', b), ('C 兩端漸淡', c)]):
        background = Image.new('RGBA', (1254, 1254), '#007f7f')
        background.alpha_composite(Image.fromarray(pixels))
        normal.alpha_composite(background.resize((512, 512), Image.Resampling.LANCZOS), (index * 512, 55))
        draw.text((index * 512 + 20, 12), name, font=font, fill='#203d43')
    normal.save(BASE / 'previews/A-B-C-512-view.png')
    report = {'status': 'MECHANICAL_PASS_ART_REVIEW', 'permitted_points': 37, 'actual_changed_RGB_pixels': int(changed.sum()),
        'point_weights_equal_zero': sum(row['weight'] == 0 for row in rows), 'whole_image_alpha_changes': 0,
        'outside_permitted_domain_changes': 0, 'endpoint_pixel_changes': 0, 'source_colors_or_mapping_changed': False,
        'transparent_canvas_replay_RGBA_difference': 0, 'guide_raster_reads': log['guide_raster_reads'],
        'image_calls': 0, 'new_candidates': 1, 'owner_acceptance': 'NOT_REVIEWED',
        'limits': 'Both ends feathered,37-point outside stairs unchanged; observed same case, not blind or cross-frame proof.'}
    put(BASE / 'checks/report.json', report)
    record_event(APP, {'event_id': 'R021-S02-WEIGHTED-RGB', 'round_id': 'R021', 'actor': 'root', 'action': 'atk01',
        'direction': 'NW', 'frame': 'F05', 'stage': 'compose', 'execution': 'DONE', 'verdict': 'REVIEW',
        'operation': 'Execute one frozen endpoint-weight change over the original37 source mappings, all alpha exact',
        'reason': 'Compare endpoint readability directly with rejected hard RGB transfer; originalA remains selection reference',
        'inputs': ['evidence/experiments/R021/contracts/trial-v1.json'],
        'outputs': ['evidence/experiments/R021/checks/report.json', 'evidence/experiments/R021/checks/weighted-mapping.json',
            'evidence/experiments/R021/composites/C-NW-F05.png', 'evidence/experiments/R021/previews/A-B-C-three-backgrounds.png'],
        'checks': [{'name': 'alpha_outside_and_endpoints', 'verdict': 'PASS'}, {'name': 'art_selection', 'verdict': 'REVIEW'}],
        'owner_review': {'status': 'NOT_REVIEWED', 'source': None}})
    print(json.dumps(report))


if __name__ == '__main__':
    main()
