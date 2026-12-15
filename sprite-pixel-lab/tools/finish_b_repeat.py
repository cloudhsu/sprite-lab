"""R009 fixed BOX processing; no image calls or manual pixel repairs."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import time
import numpy as np
from PIL import Image
from reference_pixels import previews

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / 'sprite-pixel-lab'
BASE = APP / 'research/experiments/R009'
PAL = APP / 'research/experiments/R005/B/P1/palette.json'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def put(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def convert(raw):
    """Static uniform whole-foreground fit, same rule as accepted B BOX."""
    im = raw.convert('RGBA')
    box = im.getchannel('A').point(lambda a: 255 if a >= 128 else 0).getbbox()
    if not box:
        raise ValueError('No visible foreground')
    w, h = box[2] - box[0], box[3] - box[1]
    factor = min(104 / w, 100 / h)
    size = (max(1, round(w * factor)), max(1, round(h * factor)))
    origin = ((128 - size[0]) // 2, 116 - size[1])
    small = np.array(im.crop(box).resize(size, Image.Resampling.BOX))
    visible = small[:, :, 3] >= 128
    colors = json.loads(PAL.read_bytes())['palette_rgb']
    palette = Image.new('P', (1, 1))
    flat = [v for c in colors for v in c]
    palette.putpalette(flat + flat[:3] * (256 - len(colors)))
    strip = Image.fromarray(small[:, :, :3][visible][None, :, :])
    mapped = np.array(strip.quantize(palette=palette, dither=Image.Dither.NONE).convert('RGB'))[0]
    pixels = np.zeros_like(small)
    pixels[:, :, :3][visible] = mapped
    pixels[:, :, 3][visible] = 255
    final = Image.new('RGBA', (128, 128))
    final.paste(Image.fromarray(pixels), origin)
    return final, {'source_alpha_bbox': list(box), 'uniform_scale': factor,
                   'resized_size': list(size), 'origin_xy': list(origin),
                   'resampling': 'BOX', 'alpha_threshold': 128, 'dither': 'NONE',
                   'nominal_ground': 116, 'nominal_anchor': [64, 116],
                   'height_basis': 'whole foreground including weapon; body height UNKNOWN',
                   'scope': 'independent static trials only; never per-frame recenter/resize animation'}


def main():
    baseline = APP / 'research/experiments/R004/attempts/PIXEL-R004-PIXEL-B01/raw.png'
    replay, transform = convert(Image.open(baseline))
    accepted = APP / 'research/experiments/R006/BOX/final.png'
    if replay.tobytes() != Image.open(accepted).convert('RGBA').tobytes():
        raise ValueError('Cannot reproduce accepted BOX baseline')
    put(BASE / 'checks/processing-baseline.json', {
        'source_sha256': sha(baseline), 'accepted_BOX_sha256': sha(accepted),
        'replayed_pixels_equal': True, 'transform': transform,
        'processor_sha256': sha(__file__), 'palette_sha256': sha(PAL)})
    rows = []
    for job_id in json.loads((BASE / 'contract.json').read_bytes())['jobs']:
        attempt = BASE / 'attempts' / job_id
        result = json.loads((attempt / 'gui-result.json').read_bytes())
        raw = attempt / 'raw.png'
        if sha(raw) != result['raw_sha256'] or not result['byte_identical_copy']:
            raise ValueError('Invalid original raw provenance')
        out = BASE / 'processed' / job_id
        out.mkdir(parents=True, exist_ok=False)
        start = time.perf_counter()
        final, transform = convert(Image.open(raw))
        final.save(out / 'final.png')
        previews(final, out, 'final')
        rgba = np.array(final)
        colors = len({tuple(p) for p in rgba.reshape(-1, 4) if p[3]})
        bbox = final.getbbox()
        flags = []
        if list(np.unique(rgba[:, :, 3])) != [0, 255]: flags.append('alpha_not_binary')
        if colors > 32: flags.append('palette_exceeded')
        if not bbox or not (0 < bbox[0] < bbox[2] < 128 and 0 < bbox[1] < bbox[3] < 128): flags.append('unsafe_border')
        if np.any(rgba[rgba[:, :, 3] == 0] != 0): flags.append('transparent_RGB')
        record = {'job_id': job_id, 'source_sha256': sha(raw), 'palette_sha256': sha(PAL),
                  'output_sha256': sha(out / 'final.png'), 'transform': transform,
                  'processing_seconds': time.perf_counter() - start,
                  'image_tool_elapsed_ms': result['image_tool_elapsed_ms'],
                  'visible_colors': colors, 'alpha_bbox': list(bbox), 'mechanical_flags': flags,
                  'mechanical_status': 'PASS' if not flags else 'FAIL',
                  'manual_pixel_edits': 0, 'owner_review': {'status': 'NOT_REVIEWED', 'label': '作者尚未驗收'}}
        put(out / 'receipt.json', record)
        rows.append(record)
    checker = Path('C:/Users/cloud_hsu/.codex/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py')
    calls = []
    for mode in ['edge-clip', 'stray-fragment', 'matte-residue', 'edge-fringe']:
        cmd = [sys.executable, str(checker), mode, *[str(BASE / 'processed' / r['job_id'] / 'final.png') for r in rows]]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
        calls.append({'mode': mode, 'command': cmd, 'exit_code': r.returncode, 'stdout': r.stdout, 'stderr': r.stderr})
    put(BASE / 'checks/shared-qc.json', {'checker_sha256': sha(checker), 'calls': calls,
        'file_mode_inspections': len(rows) * 4, 'limits': 'Mechanical flags are not art acceptance.'})
    put(BASE / 'statistics.json', {'image_calls': len(rows), 'raw_candidates': len(rows),
        'derived_BOX_outputs': len(rows), 'retries': 0, 'repair_calls': 0,
        'timed_image_calls': len(rows), 'total_image_tool_elapsed_ms': sum(r['image_tool_elapsed_ms'] for r in rows),
        'mechanical_pngs_checked': len(rows), 'mechanical_pngs_passed': sum(not r['mechanical_flags'] for r in rows),
        'shared_checker_invocations': len(calls), 'shared_checker_flags': sum(c['exit_code'] == 1 for c in calls),
        'shared_checker_errors': sum(c['exit_code'] > 1 for c in calls),
        'new_owner_reviews': 0, 'owner_acceptance_rate': 'NOT_REVIEWED; denominator 0 reviewed new candidates',
        'seed': 'UNKNOWN', 'backing_image_model': 'UNKNOWN', 'rows': rows})
    print(json.dumps({'processed': len(rows), 'baseline_replayed': True,
                      'mechanical_flags': [r['mechanical_flags'] for r in rows]}))


if __name__ == '__main__':
    main()
