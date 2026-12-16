"""R010 display-only raw/BOX part diagnosis. Never writes source images."""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'sprite-pixel-lab/research/experiments/R010'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def local(relative):
    path = (ROOT / relative).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError('Input must remain inside the repository')
    return path


def fresh(relative):
    path = BASE / relative
    if not path.resolve().is_relative_to(BASE.resolve()) or BASE.is_symlink():
        raise ValueError('Output must remain inside R010')
    if path.exists() or path.is_symlink():
        raise FileExistsError('Frozen output already exists: ' + str(path))
    for parent in path.parents:
        if parent == BASE.parent:
            break
        if parent.is_symlink():
            raise ValueError('Symlink output parent is forbidden')
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def put(relative, data):
    path = fresh(relative)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    return path


def png(relative, image):
    path = fresh(relative)
    with path.open('xb') as stream:
        image.save(stream, format='PNG')
    return path


def check_inputs():
    contract = read(BASE / 'contract.json')
    inputs = read(BASE / 'inputs.json')
    for item in inputs['files']:
        if sha(local(item['path'])) != item['sha256']:
            raise ValueError('Input hash mismatch: ' + item['id'])
    for relative, expected in contract['frozen_files'].items():
        if sha(BASE / relative) != expected:
            raise ValueError('Frozen R010 input mismatch: ' + relative)
    if sha(Path(__file__)) != contract['tool_sha256']:
        raise ValueError('Diagnostic script hash mismatch')
    if contract['budget']['image_generation_calls'] != 0:
        raise ValueError('This diagnostic has no generation allowance')
    spec = read(BASE / 'rois.json')
    for case in spec['cases']:
        recorded = read(local(case['receipt_path']))['transform']
        origin = (recorded.get('origin_xy') or recorded.get('translation'))[:2]
        for key in ('source_alpha_bbox', 'resized_size'):
            if case['transform'][key] != recorded[key]:
                raise ValueError('ROI transform differs from its historical receipt')
        if case['transform']['origin_xy'] != origin:
            raise ValueError('ROI origin differs from its historical receipt')
        with Image.open(local(case['raw_path'])) as raw:
            alpha = raw.convert('RGBA').getchannel('A')
            if list(alpha.point(lambda a: 255 if a >= 128 else 0).getbbox()) != recorded['source_alpha_bbox']:
                raise ValueError('Recorded foreground bbox does not match source alpha')
        with Image.open(local(case['box_path'])) as box:
            if box.size != (128, 128):
                raise ValueError('Expected historical 128x128 BOX canvas')
    for part in spec['parts']:
        x0, y0, x1, y1 = part['box_roi_half_open']
        if not (0 <= x0 < x1 <= 128 and 0 <= y0 < y1 <= 128):
            raise ValueError('Invalid half-open BOX ROI')
    return contract, inputs, spec


def inverse_envelope(roi, transform):
    """Map pixel-edge rectangles; crop only, without resampling the raw image."""
    sx0, sy0, sx1, sy1 = transform['source_alpha_bbox']
    width, height = transform['resized_size']
    ox, oy = transform['origin_xy']
    intersection = [max(roi[0], ox), max(roi[1], oy),
                    min(roi[2], ox + width), min(roi[3], oy + height)]
    if intersection[0] >= intersection[2] or intersection[1] >= intersection[3]:
        raise ValueError('ROI does not overlap the fitted source')
    xratio, yratio = (sx1 - sx0) / width, (sy1 - sy0) / height
    envelope = [max(sx0, math.floor(sx0 + (intersection[0] - ox) * xratio)),
                max(sy0, math.floor(sy0 + (intersection[1] - oy) * yratio)),
                min(sx1, math.ceil(sx0 + (intersection[2] - ox) * xratio)),
                min(sy1, math.ceil(sy0 + (intersection[3] - oy) * yratio))]
    return intersection, envelope, [xratio, yratio]


def crop_stats(image):
    visible = [p for p in image.getdata() if p[3] >= 128]
    return {'size': list(image.size), 'visible_alpha_ge_128_pixels': len(visible),
            'visible_rgb_colors': len({p[:3] for p in visible}),
            'semantic_part_mask': False,
            'note': 'Context rectangle; counts are not hair/hand/shoe quality scores'}


def display(image, factor, background):
    if not isinstance(factor, int) or factor < 1:
        raise ValueError('Display enlargement must be an integer')
    enlarged = image.resize((image.width * factor, image.height * factor), Image.Resampling.NEAREST)
    canvas = Image.new('RGBA', enlarged.size, tuple(background) + (255,))
    canvas.alpha_composite(enlarged)
    return canvas.convert('RGB')


def panel_board(part, panels, spec):
    padding, top, bottom = 24, 120, 72
    width = max(image.width for _, image, _, _ in panels) + padding * 2
    height = max(image.height for _, image, _, _ in panels)
    board = Image.new('RGB', (width * len(panels), top + height + bottom), tuple(spec['background_rgb']))
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=18)
    draw.text((padding, 12), 'R010 / ' + part['label_en'] + ' / DISPLAY CROPS ONLY', fill=(25, 32, 40), font=font)
    draw.text((padding, 40), 'Raw 1x and BOX 10x use different display scales; no geometric alignment.', fill=(70, 70, 70), font=font)
    layout = []
    for index, (label, image, source, scale) in enumerate(panels):
        x = index * width + padding
        draw.text((x, 78), label, fill=(25, 32, 40), font=font)
        board.paste(image, (x, top))
        draw.text((x, top + height + 12), str(source.width) + 'x' + str(source.height) + ' px; display ' + str(scale) + 'x', fill=(70, 70, 70), font=font)
        layout.append({'label': label, 'display_scale_integer': scale,
                       'native_crop_size': list(source.size),
                       'panel_rect_half_open': [x, top, x + image.width, top + image.height]})
    return board, layout


def build():
    contract, inputs, spec = check_inputs()
    if (BASE / 'artifacts.json').exists() or (BASE / 'parts').exists() or (BASE / 'boards').exists():
        raise FileExistsError('R010 derived images already exist; use --verify-only')
    started = datetime.now(timezone.utc).isoformat()
    artifacts, crops, images = [], [], {}
    for case in spec['cases']:
        images[case['id']] = (Image.open(local(case['raw_path'])).convert('RGBA'),
                              Image.open(local(case['box_path'])).convert('RGBA'))
    for part in spec['parts']:
        panels = []
        for case in spec['cases']:
            raw, box = images[case['id']]
            roi = part['box_roi_half_open']
            intersection, raw_roi, ratios = inverse_envelope(roi, case['transform'])
            raw_crop, box_crop = raw.crop(raw_roi), box.crop(roi)
            for stage, image, coords, parent in [('raw', raw_crop, raw_roi, raw), ('box', box_crop, roi, box)]:
                path = png('parts/' + case['id'] + '/' + part['id'] + '/' + stage + '.png', image)
                reopened = Image.open(path).convert('RGBA')
                if reopened.size != image.size or reopened.tobytes() != parent.crop(coords).tobytes():
                    raise ValueError('Saved crop differs from its source rectangle')
                row = {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path),
                       'kind': 'display_crop', 'case_id': case['id'], 'part_id': part['id'],
                       'stage': stage, 'roi_half_open': coords,
                       'parent_path': case['raw_path'] if stage == 'raw' else case['box_path'],
                       'pixel_readback_equal_to_parent_crop': True, 'stats': crop_stats(reopened),
                       'owner_review': {'status': 'NOT_REVIEWED', 'label': '診斷裁切作者尚未驗收'}}
                artifacts.append(row)
            crops.append({'case_id': case['id'], 'part_id': part['id'],
                          'box_roi_half_open': roi, 'fitted_rect_intersection_half_open': intersection,
                          'raw_roi_half_open': raw_roi, 'inverse_axis_ratios': ratios,
                          'mapping': 'Pixel-edge inverse envelope; floor left/top, ceil right/bottom; clipped to existing fitted source',
                          'raw_padding_not_extrapolated': True,
                          'geometric_warp': False, 'part_repositioning': False})
            panels.extend([(case['label_en'] + ' raw', display(raw_crop, 1, spec['background_rgb']), raw_crop, 1),
                           (case['label_en'] + ' BOX', display(box_crop, 10, spec['background_rgb']), box_crop, 10)])
        board, layout = panel_board(part, panels, spec)
        path = png('boards/' + part['id'] + '-raw-box.png', board)
        artifacts.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path),
                          'kind': 'comparison_board', 'part_id': part['id'], 'stage': 'diagnostic',
                          'size': list(board.size), 'panels': layout, 'annotations_only': True})
    overview = Image.new('RGB', (1152, 660), tuple(spec['background_rgb']))
    draw = ImageDraw.Draw(overview)
    font = ImageFont.load_default(size=17)
    colors = [(180, 30, 55), (30, 100, 190), (140, 65, 170), (20, 125, 75)]
    for index, case in enumerate(spec['cases']):
        x, y = 24 + index * 576, 80
        overview.paste(display(images[case['id']][1], 4, spec['background_rgb']), (x, y))
        draw.text((x, 18), case['label_en'] + ' BOX 4x / ROI OVERLAY', fill=(25, 32, 40), font=font)
        for part, color in zip(spec['parts'], colors):
            a, b, c, d = part['box_roi_half_open']
            draw.rectangle((x + a * 4, y + b * 4, x + c * 4 - 1, y + d * 4 - 1), outline=color, width=2)
        draw.text((x, 610), 'Hair / weapon hand / empty hand / shoes', fill=(25, 32, 40), font=font)
        draw.text((x, 635), 'Boxes include context; they are not segmentation masks.', fill=(70, 70, 70), font=font)
    path = png('boards/box-roi-overview.png', overview)
    artifacts.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path),
                      'kind': 'roi_overview', 'stage': 'diagnostic', 'size': list(overview.size),
                      'display_scale_integer': 4, 'annotations_only': True})
    put('roi-mappings.json', {'coordinate_convention': 'half-open [x0,y0,x1,y1]', 'mappings': crops})
    put('artifacts.json', {'id': 'PIXEL-R010', 'artifacts': artifacts,
                          'new_image_calls': 0, 'independent_new_candidate_count': 0})
    check_inputs()
    result = verify()
    put('checks/output-readback.json', {**result, 'started_utc': started,
                                       'finished_utc': datetime.now(timezone.utc).isoformat()})
    return result


def verify():
    contract, inputs, spec = check_inputs()
    rows = read(BASE / 'artifacts.json')['artifacts']
    crop_count, board_count = 0, 0
    for row in rows:
        path = local(row['path'])
        if not path.is_relative_to(BASE) or sha(path) != row['sha256']:
            raise ValueError('Derived artifact hash or destination mismatch')
        with Image.open(path) as image:
            if row['kind'] == 'display_crop':
                parent = Image.open(local(row['parent_path'])).convert('RGBA')
                expected = parent.crop(row['roi_half_open'])
                if image.size != expected.size or image.convert('RGBA').tobytes() != expected.tobytes():
                    raise ValueError('Native crop pixel readback mismatch')
                crop_count += 1
            else:
                if list(image.size) != row['size']:
                    raise ValueError('Display board size mismatch')
                board_count += 1
    if crop_count != 16 or board_count != 5:
        raise ValueError('Unexpected diagnostic artifact counts')
    return {'status': 'PASS_TECHNICAL_READBACK', 'input_hashes_checked': len(inputs['files']),
            'native_crops_checked': crop_count, 'display_boards_checked': board_count,
            'raw_display_scale': 1, 'box_part_display_scale_integer': 10,
            'overview_display_scale_integer': 4, 'pillow': PILLOW_VERSION,
            'new_image_calls': 0, 'original_png_writes': 0, 'part_repositioning': False,
            'geometric_warp': False, 'art_quality_status': 'NOT_ASSESSED_BY_THIS_CHECK',
            'owner_review': {'status': 'NOT_REVIEWED', 'label': 'R010診斷成果作者尚未驗收'}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', action='store_true', help='Read and verify existing artifacts without writes')
    args = parser.parse_args()
    print(json.dumps(verify() if args.verify_only else build(), ensure_ascii=False))
