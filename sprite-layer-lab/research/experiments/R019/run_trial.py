"""One frozen full-layer/foreground-occlusion candidate and its intermediate."""
from pathlib import Path
import copy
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


def save(file, value):
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def main():
    for row in read(BASE / 'inputs/source-receipt.json')['sources']:
        assert sha(APP / row['path']) == row['sha256']
    source = APP / 'evidence/experiments/R016/formal-layers/R016-NW-V004/F05'
    original = APP / 'evidence/experiments/R016/composites/R016-NW-V004/NW-F05.png'
    a = np.array(Image.open(original).convert('RGBA'))
    recipe = read(original.with_suffix('.json'))
    replay, _ = compose_locked(recipe, APP)
    assert np.array_equal(a, np.array(replay))
    mask512 = lambda name: np.array(Image.open(source / name)) > 0
    upmask = lambda mask: np.array(Image.fromarray((mask * 255).astype('uint8')).resize((1254, 1254), Image.Resampling.NEAREST)) > 0
    protect = upmask(mask512('protected-head-mask512.png'))
    aperture = upmask(mask512('actual-far-cap-visible-aperture512.png')) & ~protect
    full = np.array(Image.open(source / 'PAULDRON-and-socket-complete512.png').convert('RGBA'))
    full[~mask512('PAULDRON-metal-mask512.png')] = 0
    cap = np.array(Image.fromarray(full).resize((1254, 1254), Image.Resampling.LANCZOS))
    cap[protect] = 0
    foreground = a.copy()
    foreground[aperture] = 0
    images = {'complete-metal1254': cap, 'original-foreground1254': a,
              'aperture-foreground1254': foreground}
    for name, pixels in images.items():
        Image.fromarray(pixels).save(BASE / 'layers' / (name + '.png'))
    layer = lambda name: {'id': name, 'role': 'FORMAL_AI_PATCH',
        'source': rel(BASE / 'layers' / (name + '.png')), 'sha256': sha(BASE / 'layers' / (name + '.png')), 'paste_xy': [0, 0]}
    intermediate = copy.deepcopy(recipe)
    intermediate['layers'] = [layer('complete-metal1254'), layer('original-foreground1254')]
    b_recipe = copy.deepcopy(recipe)
    b_recipe.update(id='R019-B-NW-F05', version='R019-B', owner_acceptance='NOT_REVIEWED',
                    original_baseline=rel(original), original_baseline_sha256=sha(original),
                    original_layer_lineage=recipe['layers'])
    b_recipe['layers'] = [layer('complete-metal1254'), layer('aperture-foreground1254')]
    x_image, x_log = compose_locked(intermediate, APP)
    b_image, b_log = compose_locked(b_recipe, APP)
    x = np.array(x_image)
    b = np.array(b_image)
    x_image.save(BASE / 'composites/X-intermediate.png')
    b_image.save(BASE / 'composites/B-NW-F05.png')
    save(BASE / 'composites/X-intermediate.json', intermediate)
    save(BASE / 'composites/B-NW-F05.json', b_recipe)
    scope = (cap[:, :, 3] > 0) | aperture
    changed = np.any(a != b, axis=2)
    assert not changed[~scope].any() and not changed[protect].any()
    Image.fromarray((scope * 255).astype('uint8')).save(BASE / 'masks/declared-scope1254.png')
    Image.fromarray((aperture * 255).astype('uint8')).save(BASE / 'masks/aperture1254.png')
    stats = {}
    for name, pixels in [('X-intermediate', x), ('B-candidate', b)]:
        stats[name] = {'changed_RGBA_pixels': int(np.any(a != pixels, axis=2).sum()),
            'opaque_to_transparent': int(((a[:, :, 3] == 255) & (pixels[:, :, 3] == 0)).sum()),
            'opaque_to_lower_alpha': int(((a[:, :, 3] == 255) & (pixels[:, :, 3] < 255)).sum()),
            'transparent_to_visible': int(((a[:, :, 3] == 0) & (pixels[:, :, 3] > 0)).sum()),
            'alpha_loss_inside_aperture': int(np.maximum(a[:, :, 3].astype('int16') - pixels[:, :, 3].astype('int16'), 0)[aperture].sum()),
            'protected_head_RGBA_difference': int(np.any(a != pixels, axis=2)[protect].sum())}
    board = Image.new('RGBA', (1500, 1000), '#f3f5ee')
    draw = ImageDraw.Draw(board)
    font = ImageFont.truetype('C:/Windows/Fonts/msjh.ttc', 21)
    box = [545, 485, 665, 605]
    for column, (name, pixels) in enumerate([('A 原樣', a), ('X 完整甲在後／原圖全保留', x), ('B 前景挖舊可見孔', b)]):
        for row, color in enumerate(['#eef2ef', '#202934', '#007f7f']):
            background = Image.new('RGBA', (1254, 1254), color)
            background.alpha_composite(Image.fromarray(pixels))
            crop = background.crop(tuple(box)).resize((420, 420), Image.Resampling.NEAREST)
            # 3x3 compact view, uniformly2x diagnostic pixels with no source art resize.
            crop = crop.resize((270, 270), Image.Resampling.NEAREST)
            board.alpha_composite(crop, (column * 500 + 95, row * 320 + 45))
            draw.text((column * 500 + 15, row * 320 + 12), name, font=font, fill='#203d43')
    board.save(BASE / 'previews/A-X-B-three-backgrounds.png')
    report = {'status': 'MEASURED_NOT_PROMOTED', 'baseline_sha256': sha(original), 'candidate_sha256': sha(BASE / 'composites/B-NW-F05.png'),
        'sampling': 'RGBA512 to1254 Pillow LANCZOS;binary masks NEAREST;compose_locked straight RGBA',
        'outside_scope_RGBA_difference': 0, 'protected_head_RGBA_difference': 0, 'guide_raster_reads': b_log['guide_raster_reads'],
        'groups': stats, 'image_generation_calls': 0, 'owner_acceptance': 'NOT_REVIEWED',
        'limits': 'X is a retained intermediate, not another promoted candidate; full component size/joins require actual image review.'}
    save(BASE / 'checks/report.json', report)
    record_event(APP, {'event_id': 'R019-S02-COMPOSE', 'round_id': 'R019', 'actor': 'root', 'action': 'atk01',
        'direction': 'NW', 'frame': 'F05', 'stage': 'compose', 'execution': 'DONE', 'verdict': 'REVIEW',
        'operation': 'Retain X intermediate and single B candidate with full metal behind masked original foreground',
        'reason': 'Separate external contour exposure from foreground-aperture support loss without changing source or alignment',
        'inputs': ['evidence/experiments/R019/contracts/trial-v1.json'],
        'outputs': ['evidence/experiments/R019/checks/report.json', 'evidence/experiments/R019/previews/A-X-B-three-backgrounds.png', 'evidence/experiments/R019/composites/B-NW-F05.png'],
        'checks': [{'name': 'outside_scope_and_head_protection', 'verdict': 'PASS'}, {'name': 'art_improvement', 'verdict': 'REVIEW'}],
        'owner_review': {'status': 'NOT_REVIEWED', 'source': None}})
    print(json.dumps(report))


if __name__ == '__main__':
    main()
