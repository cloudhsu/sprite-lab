"""Frozen one-pixel original-ink mask trial; retain rejected candidates."""
from pathlib import Path
import copy
import hashlib
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sys.path.insert(0, str(APP / 'tools'))
from export_locked_frame import compose_locked
from record_workflow_step import record_event

read = lambda p: json.loads(p.read_text(encoding='utf-8'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rel = lambda p: p.relative_to(APP).as_posix()
font = ImageFont.truetype('C:/Windows/Fonts/msjh.ttc', 20)


def put(file, value):
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def png(file, array):
    file.parent.mkdir(parents=True, exist_ok=True)
    if file.exists():
        raise FileExistsError(file)
    image = Image.fromarray(array) if isinstance(array, np.ndarray) else array
    image.save(file)


def main():
    contract = read(BASE / 'contracts/trial-v1.json')
    for source in read(BASE / 'inputs/source-receipt.json')['sources']:
        assert sha(APP / source['path']) == source['sha256']
    rule = contract['rule']
    reports = []
    for frame in ['F04', 'F05', 'F06']:
        source = APP / 'evidence/experiments/R016/formal-layers/R016-NW-V004' / frame
        original = APP / f'evidence/experiments/R016/composites/R016-NW-V004/NW-{frame}.png'
        full = np.array(Image.open(source / 'PAULDRON-and-socket-complete512.png').convert('RGBA'))
        mask = lambda name: np.array(Image.open(source / name)) > 0
        visible = mask('cap-visible-scope-mask512.png')
        metal = mask('PAULDRON-metal-mask512.png')
        protect = mask('protected-head-mask512.png')
        near = np.array(Image.fromarray((visible * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))) > 0
        ink = (full[:, :, 3] >= rule['ink_alpha_min']) & (full[:, :, :3].max(2) <= rule['ink_rgb_each_channel_max'])
        added = ink & near & ~visible & metal & ~protect
        part = full.copy()
        part[~added] = 0
        folder = BASE / 'layers' / frame
        png(folder / 'retained-complete-source512.png', full)
        png(folder / 'candidate-original-ink512.png', part)
        png(BASE / 'masks' / (frame + '-added-original-ink512.png'), (added * 255).astype('uint8'))
        protected1254 = np.array(Image.fromarray((protect * 255).astype('uint8')).resize((1254, 1254), Image.Resampling.NEAREST).filter(ImageFilter.MaxFilter(3))) > 0
        scope = np.array(Image.fromarray((added * 255).astype('uint8')).resize((1254, 1254), Image.Resampling.NEAREST).filter(ImageFilter.MaxFilter(5))) > 0
        scope &= ~protected1254
        upscaled = np.array(Image.fromarray(part).resize((1254, 1254), Image.Resampling.LANCZOS))
        upscaled[~scope] = 0
        layer = folder / 'candidate-original-ink1254.png'
        png(layer, upscaled)
        png(BASE / 'masks' / (frame + '-allowed-scope1254.png'), (scope * 255).astype('uint8'))
        recipe = read(original.with_suffix('.json'))
        replay, log = compose_locked(recipe, APP)
        a = np.array(Image.open(original).convert('RGBA'))
        assert np.array_equal(a, np.array(replay))
        candidate = copy.deepcopy(recipe)
        candidate.update(id='R018-B-NW-' + frame, version='R018-B', original_baseline=rel(original),
                         original_baseline_sha256=sha(original), owner_acceptance='NOT_REVIEWED')
        candidate['layers'].append({'id': 'RESTORED_ORIGINAL_SOURCE_INK', 'role': 'FORMAL_AI_PATCH',
            'source': rel(layer), 'sha256': sha(layer), 'paste_xy': [0, 0]})
        b_image, b_log = compose_locked(candidate, APP)
        b = np.array(b_image)
        changed = np.any(a != b, axis=2)
        assert not changed[~scope].any()
        assert not changed[protected1254].any()
        assert candidate['layers'][:-1] == recipe['layers']
        output = BASE / 'composites/R018-B' / ('NW-' + frame + '.png')
        png(output, b_image)
        put(output.with_suffix('.json'), candidate)
        # Fixed diagnostic bounds around actual far pauldron; same for every group.
        rule_box = read(APP / 'evidence/experiments/R016/contracts/NW-actual-far-cap-v1.json')['frames'][frame]['roi']
        x0, y0, x1, y1 = rule_box
        box = [round((x0 - 10) * 1254 / 512), round((y0 - 10) * 1254 / 512),
               round((x1 + 10) * 1254 / 512), round((y1 + 10) * 1254 / 512)]
        board = Image.new('RGBA', (1200, 850), '#f3f5ee')
        draw = ImageDraw.Draw(board)
        for column, (label, art) in enumerate([('A 原樣', Image.fromarray(a)), ('B 一像素原墨候選', b_image)]):
            for row, color in enumerate(['#eef2ef', '#202934', '#007f7f']):
                back = Image.new('RGBA', (1254, 1254), color)
                back.alpha_composite(art)
                crop = back.crop(tuple(box))
                scale = min(4, 570 / crop.width, 210 / crop.height)
                crop = crop.resize((round(crop.width * scale), round(crop.height * scale)), Image.Resampling.NEAREST)
                board.alpha_composite(crop, (column * 600 + 30, row * 255 + 40))
                draw.text((column * 600 + 20, row * 255 + 8), frame + ' / ' + label, font=font, fill='#203d43')
        draw.text((20, 805), '固定來源、位置與所有原圖層；只改可見墨線mask。候選未選用。', font=font, fill='#203d43')
        png(BASE / 'previews' / (frame + '-A-B.png'), board)
        report = {'frame': frame, 'selected_native512_pixels': int(added.sum()),
            'selected_xy': [[int(x), int(y)] for y, x in np.argwhere(added)],
            'changed_native1254_RGBA_pixels': int(changed.sum()), 'outside_scope_RGBA_difference': 0,
            'protected_head_RGBA_difference': 0, 'old_layer_identity_and_coordinates_unchanged': True,
            'source_replay_RGBA_difference': 0, 'guide_raster_reads': b_log['guide_raster_reads'],
            'baseline_sha256': sha(original), 'candidate_sha256': sha(output),
            'selection': 'KEEP_A_PENDING_ACTUAL_IMAGE_REVIEW',
            'mechanical': 'PASS', 'art': 'REVIEW_NOT_PROMOTED'}
        if frame == 'F05':
            # Pre-output Astra review supplied this validation ROI; no treatment change.
            roi = np.zeros((512, 512), bool)
            roi[215:222, 247:255] = True
            report['validation_outer_arc_roi'] = [247, 215, 255, 222]
            report['selected_pixels_in_target_arc'] = int((added & roi).sum())
            report['source_stage_counts_in_target_arc'] = {
                'original_dark_ink': int((ink & roi).sum()),
                'dark_ink_inside_metal_mask': int((ink & metal & roi).sum()),
                'dark_ink_inside_visible_mask': int((ink & visible & roi).sum()),
                'dark_ink_outside_head_protection': int((ink & ~protect & roi).sum())}
            samples = []
            for y, x in np.argwhere(roi):
                if full[y, x, 3] > 0:
                    samples.append({'xy': [int(x), int(y)], 'rgba': full[y, x].tolist(),
                        'metal': bool(metal[y, x]), 'visible': bool(visible[y, x]), 'protected': bool(protect[y, x])})
            put(BASE / 'checks/F05-outer-arc-stage-samples.json', samples)
        put(BASE / 'checks' / (frame + '-report.json'), report)
        reports.append(report)
        record_event(APP, {'event_id': 'R018-S02-' + frame, 'round_id': 'R018', 'actor': 'root', 'action': 'atk01',
            'direction': 'NW', 'frame': frame, 'stage': 'compose', 'execution': 'DONE', 'verdict': 'REVIEW',
            'operation': 'Execute frozen one-pixel source-ink recovery and exact transparent-canvas composition',
            'reason': 'Keep failed treatments too; no new generation or threshold tuning',
            'inputs': ['evidence/experiments/R018/contracts/trial-v1.json'],
            'outputs': [rel(output), rel(BASE / 'checks' / (frame + '-report.json')), rel(BASE / 'previews' / (frame + '-A-B.png'))],
            'checks': [{'name': 'scope_and_source_invariants', 'verdict': 'PASS'}, {'name': 'art_improvement', 'verdict': 'REVIEW'}],
            'owner_review': {'status': 'NOT_REVIEWED', 'source': None}})
        print(frame, 'selected', int(added.sum()), 'changedRGBA', int(changed.sum()), flush=True)
    put(BASE / 'checks/trial-summary.json', {'status': 'MEASURED_NOT_PROMOTED', 'rows': reports,
        'actual_image_calls': 0, 'threshold_changes_after_observation': 0,
        'actual_art_acceptance': 'NOT_REVIEWED', 'script_sha256': sha(Path(__file__))})


if __name__ == '__main__':
    main()
