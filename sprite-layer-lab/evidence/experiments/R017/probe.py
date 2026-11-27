"""R017-only calibration experiment; no repair is applied to real sprite art."""
from pathlib import Path
import hashlib
import importlib.util
import json
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
sys.path.insert(0, str(APP / 'tools'))
from export_locked_frame import compose_locked
from record_workflow_step import record_event

CHECKER = Path('D:/Cloud/cloudbox-skills/.agents/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py')
SPEC = importlib.util.spec_from_file_location('shared_crop_checker', CHECKER)
QC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(QC)
FONT = ImageFont.truetype('C:/Windows/Fonts/msjh.ttc', 20)
SMALL = ImageFont.truetype('C:/Windows/Fonts/msjh.ttc', 15)
BACKGROUNDS = {'light': '#eef2ef', 'navy': '#202934', 'teal': '#007f7f'}


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def read(file):
    return json.loads(file.read_text(encoding='utf-8'))


def save(file, value):
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open('x', encoding='utf-8', newline='') as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def png(file, data):
    file.parent.mkdir(parents=True, exist_ok=True)
    if file.exists():
        raise FileExistsError(file)
    image = Image.fromarray(data) if isinstance(data, np.ndarray) else data
    image.save(file)


def flag_mask(a):
    rgb = a[:, :, :3].astype('int16')
    edge = (a[:, :, 3] > 5) & (a[:, :, 3] < 250)
    neutral = (np.abs(rgb[:, :, 0] - rgb[:, :, 1]) < 12) & (np.abs(rgb[:, :, 1] - rgb[:, :, 2]) < 12)
    return edge & neutral & (rgb[:, :, 0] >= 160), edge


def rgb_candidate(a):
    """Frozen B: only copy nearest opaque RGB within3px at flagged pixels."""
    out = a.copy()
    flagged, _ = flag_mask(a)
    core = a[:, :, 3] >= 250
    if not core.any():
        return out, np.zeros(core.shape, bool)
    distance, indices = distance_transform_edt(~core, return_indices=True)
    chosen = flagged & (distance <= 3)
    y, x = np.where(chosen)
    out[y, x, :3] = a[indices[0, y, x], indices[1, y, x], :3]
    assert np.array_equal(out[:, :, 3], a[:, :, 3])
    return out, chosen


def alpha_ablation(a):
    out = a.copy()
    flagged, _ = flag_mask(a)
    out[flagged, 3] = 0
    assert np.array_equal(out[:, :, :3], a[:, :, :3])
    return out


def over(a, color):
    image = Image.new('RGBA', (a.shape[1], a.shape[0]), color)
    image.alpha_composite(Image.fromarray(a))
    return image


def event(number, case, outputs, operation, checks):
    record_event(APP, {'event_id': 'R017-' + number, 'round_id': 'R017', 'actor': 'root',
        'action': 'atk01', 'direction': case['direction'], 'frame': case['frame'],
        'stage': 'frame_review', 'execution': 'DONE', 'verdict': 'REVIEW',
        'operation': operation, 'reason': 'Measure warning scope without changing real art or owner acceptance',
        'inputs': ['evidence/experiments/R017/contracts/trial-v1.json'],
        'outputs': [file.relative_to(APP).as_posix() for file in outputs], 'checks': checks,
        'owner_review': {'status': 'NOT_REVIEWED', 'source': None}})


def actual_cases(contract):
    source = read(APP / 'evidence/experiments/R016/composites/R016-V002/all-frames-manifest.json')
    reports = []
    for case in contract['cases']:
        direction, frame = case['direction'], case['frame']
        key = direction + '-' + frame
        row = next(row for row in source['frames'] if row['direction'] == direction and row['frame'] == frame)
        original = APP / row['image']
        assert sha(original) == row['sha256']
        folder = BASE / 'checks/actual' / key
        folder.mkdir(parents=True)
        raw = np.array(Image.open(original).convert('RGBA'))
        recipe = read(original.with_suffix('.json'))
        replay, log = compose_locked(recipe, APP)
        assert np.array_equal(raw, np.array(replay)) and log['guide_raster_reads'] == 0
        destination = BASE / 'composites/R017-DIAG' / (key + '.png')
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original, destination)
        assert sha(destination) == sha(original)
        flagged, semi = flag_mask(raw)
        distance = distance_transform_edt(raw[:, :, 3] > 5)
        measured = QC.check_edge_fringe(original)
        count = int(flagged.sum())
        assert measured['fringe_pixel_count'] == count and measured['edge_pixel_count'] == int(semi.sum())
        png(folder / 'flag-mask.png', (flagged * 255).astype('uint8'))
        far = flagged & (distance > 3)
        near = flagged & ~far
        overlay = raw.copy()
        overlay[near] = [255, 38, 65, 255]
        overlay[far] = [255, 155, 20, 255]
        png(folder / 'flag-location-overlay.png', overlay)
        # Use source component coordinates, never an independently recentered sprite.
        cap = next((v for v in recipe['layers'] if v['id'] == 'NEW-PAULDRON-above-sleeve'), None)
        if cap:
            component = np.array(Image.open(APP / cap['source']).convert('RGBA'))
            y, x = np.where(component[:, :, 3] > 5)
            box = [max(0, int(x.min()) - 18), max(0, int(y.min()) - 18),
                   min(1254, int(x.max()) + 19), min(1254, int(y.max()) + 19)]
        else:
            box = [460, 400, 740, 680]  # Declared diagnostic crop; actual canvas unchanged.
        crops = Image.new('RGBA', (1200, 600), '#f5f5ef')
        draw = ImageDraw.Draw(crops)
        for i, (label, color) in enumerate(BACKGROUNDS.items()):
            composed = over(raw, color)
            full_file = folder / ('whole-' + label + '.png')
            png(full_file, composed)
            local = composed.crop(tuple(box))
            # Same crop across backgrounds, aspect-preserving diagnostic scaling only.
            local.thumbnail((380, 420), Image.Resampling.NEAREST)
            crops.alpha_composite(local, (i * 400 + (400 - local.width) // 2, 75))
            draw.text((i * 400 + 15, 20), key + ' / ' + label, font=FONT, fill='#203d43')
        draw.text((20, 520), '原圖未改；同座標局部放大。警示位置並非已確認污染。', font=FONT, fill='#203d43')
        png(folder / 'same-crop-three-backgrounds.png', crops)
        report = {**case, 'input': row['image'], 'sha256': sha(original),
            'unchanged_output': destination.relative_to(APP).as_posix(), 'RGBA_changes': 0,
            'guide_raster_reads': 0, 'checker': measured,
            'flagged_near_alpha_support_boundary_le3px': int(near.sum()),
            'flagged_inside_alpha_support_gt3px': int(far.sum()),
            'distance_definition': 'Euclidean distance to alpha<=5, not anatomical/material truth',
            'cap_crop_native1254': box, 'confirmed_halo_count': None,
            'actual_repair_applied': False, 'art_verdict': 'REVIEW_INHERITED_DEFECTS',
            'owner_acceptance': 'NOT_REVIEWED', 'source_replay_RGBA_difference': 0}
        if direction == 'S':
            report['protected_blade'] = {'box': [510, 330, 517, 494],
                'points': [{'xy': [x, 411], 'rgba': raw[411, x].tolist(), 'flagged': bool(flagged[411, x])}
                           for x in [511, 515]],
                'flagged_pixels_in_box': int(flagged[330:494, 510:517].sum()),
                'interpretation': 'Astra observed legitimate blade interior between dark outline rails; RGB flag cannot establish halo'}
        save(folder / 'report.json', report)
        reports.append(report)
        event('S02-' + key, case, [folder / 'report.json', folder / 'flag-mask.png',
              folder / 'same-crop-three-backgrounds.png', destination],
              'Replay exact source, localize original checker flags and retain original art bytes',
              [{'name': 'real_art_RGBA_unchanged', 'verdict': 'PASS'}, {'name': 'true_halo', 'verdict': 'UNKNOWN'}])
    save(BASE / 'checks/actual/report.json', {'scope': 'four diagnostic frames, not56 independent defects', 'rows': reports})
    return reports


def fixtures():
    y, x = np.mgrid[:128, :128]
    radius = np.sqrt((x - 64) ** 2 + (y - 64) ** 2)
    alpha = np.rint(np.clip((39 - radius) / 3, 0, 1) * 255).astype('uint8')
    navy = np.zeros((128, 128, 4), dtype='uint8')
    navy[:, :, :3] = [24, 38, 56]
    navy[:, :, 3] = alpha
    pale = navy.copy()
    pale[:, :, :3] = [210, 210, 218]
    contaminated = navy.copy()
    injected = (alpha > 5) & (alpha < 250)
    contaminated[injected, :3] = np.rint(navy[injected, :3] * .15 + 255 * .85).astype('uint8')
    blade = np.zeros_like(navy)
    blade[:, :, :3] = [203, 203, 211]
    blade[20:108, 59:69, 3] = 242
    return [('navy-clean', navy, navy, np.zeros_like(injected)),
            ('navy-white-mix', contaminated, navy, injected),
            ('pale-clean', pale, pale, np.zeros_like(injected)),
            ('translucent-metal-clean', blade, blade, np.zeros_like(injected))]


def synthetic_cases():
    rows = []
    board = Image.new('RGBA', (1200, 1040), '#f4f5ed')
    draw = ImageDraw.Draw(board)
    labels = ['A 原樣', 'B 只修RGB', 'C 只刪旗標alpha（消旗對照）']
    for fixture_index, (name, observed, truth, injection) in enumerate(fixtures()):
        folder = BASE / 'synthetic' / name
        png(folder / 'truth.png', truth)
        png(folder / 'observed.png', observed)
        png(folder / 'injected-mask.png', (injection * 255).astype('uint8'))
        rgb, selected = rgb_candidate(observed)
        candidates = {'A': observed, 'B': rgb, 'C': alpha_ablation(observed)}
        for group_index, (group, actual) in enumerate(candidates.items()):
            file = folder / (group + '.png')
            png(file, actual)
            qc = QC.check_edge_fringe(file)
            metrics = {}
            roi = (slice(16, 112), slice(16, 112))
            for background, color in BACKGROUNDS.items():
                pixels = np.array(over(actual, color))[:, :, :3].astype('float64')
                expected = np.array(over(truth, color))[:, :, :3].astype('float64')
                delta = (pixels - expected)[roi]
                metrics[background] = {'MAE': float(np.abs(delta).mean()), 'RMSE': float(np.sqrt((delta ** 2).mean()))}
            row = {'fixture': name, 'group': group, 'input_sha256': sha(folder / 'observed.png'),
                'truth_sha256': sha(folder / 'truth.png'), 'output_sha256': sha(file),
                'injected_pixels': int(injection.sum()), 'flagged': qc is not None, 'checker': qc,
                'alpha_changed_pixels_from_observed': int((actual[:, :, 3] != observed[:, :, 3]).sum()),
                'RGB_changed_pixels_from_observed': int(np.any(actual[:, :, :3] != observed[:, :, :3], axis=2).sum()),
                'alpha_absolute_error_vs_truth': int(np.abs(actual[:, :, 3].astype('int16') - truth[:, :, 3]).sum()),
                'support_removed_vs_truth': int(((truth[:, :, 3] > 0) & (actual[:, :, 3] == 0)).sum()),
                'composite_error_fixed_roi_16_16_112_112': metrics,
                'remaining_flag_pixels': int(flag_mask(actual)[0].sum())}
            if group == 'B':
                assert row['alpha_changed_pixels_from_observed'] == 0
                row['nearest_core_eligible_pixels'] = int(selected.sum())
            if group == 'C':
                assert row['RGB_changed_pixels_from_observed'] == 0
            save(folder / (group + '-metrics.json'), row)
            rows.append(row)
            tile = over(actual, '#007f7f').resize((180, 180), Image.Resampling.NEAREST)
            board.alpha_composite(tile, (group_index * 400 + 105, fixture_index * 260 + 65))
            draw.text((group_index * 400 + 12, fixture_index * 260 + 8), name, font=FONT, fill='#203d43')
            draw.text((group_index * 400 + 12, fixture_index * 260 + 37), labels[group_index], font=SMALL, fill='#203d43')
    png(BASE / 'previews/synthetic-A-B-C.png', board)
    save(BASE / 'checks/synthetic-report.json', {'fixture_count': 4, 'groups': 3, 'processing_outputs': 12,
         'bounds': [16, 16, 112, 112], 'rows': rows, 'not_game_art': True,
         'limits': 'Analytical known-answer calibration, not a game-art quality or model-generation success rate.'})
    event('S03-SYNTHETIC', {'direction': 'S', 'frame': 'F02'},
          [BASE / 'checks/synthetic-report.json', BASE / 'previews/synthetic-A-B-C.png'],
          'Execute frozen RGB-only and alpha-only ablations against known clean and corrupted pixel truth',
          [{'name': 'B_alpha_fixed_C_RGB_fixed', 'verdict': 'PASS'}])
    return rows


def main():
    contract = read(BASE / 'contracts/trial-v1.json')
    assert contract['status'] == 'FROZEN_TRIAL'
    before = sha(BASE / 'contracts/trial-v1.json')
    real = actual_cases(contract)
    synthetic = synthetic_cases()
    assert sha(BASE / 'contracts/trial-v1.json') == before
    save(BASE / 'checks/execution-summary.json', {'status': 'MEASURED_ART_REVIEW', 'actual_frames': len(real),
         'real_art_repair_outputs': 0, 'real_art_RGBA_changes': 0, 'known_answer_processing_outputs': len(synthetic),
         'image_generation_calls': 0, 'contract_sha256': before, 'probe_sha256': sha(Path(__file__)),
         'checker_sha256': sha(CHECKER), 'owner_acceptance': 'NOT_REVIEWED'})
    print('R017 measured:4 real unchanged frames,4 known-answer inputs x3 groups,0 generation calls')


if __name__ == '__main__':
    main()
