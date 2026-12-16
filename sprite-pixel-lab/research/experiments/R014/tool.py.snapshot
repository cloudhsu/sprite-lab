"""Bounded R014-R018 front-only postprocessing experiments; no image service calls.

Reuses finish_b_repeat.convert for historical gates and reference_pixels.previews.
Not a production sprite exporter. Never writes sources or replaces existing runs.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont, __version__ as PILLOW_VERSION

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / 'sprite-pixel-lab'
TOOLS = APP / 'tools'
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import finish_b_repeat as historical
from reference_pixels import previews

PAL = APP / 'research/experiments/R005/B/P1/palette.json'
CHECKER = Path('C:/Users/cloud_hsu/.codex/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py').resolve()
OWNER = {'status': 'NOT_REVIEWED', 'label': '本輪新衍生圖作者尚未驗收；不繼承父圖接受'}
SOURCES = [
    {'id': 'original-B', 'label': 'Original accepted B',
     'raw': 'R004/attempts/PIXEL-R004-PIXEL-B01/raw.png',
     'raw_sha256': '1e47753b5ef784991ecd1c8e86a7cd9c0d8a10856c63834a122062353a993104',
     'baseline': 'R006/BOX/final.png',
     'baseline_sha256': 'ae82d49120e941cf851ded76da8309be97532fddca23fda079a4cfeeb9764a1c',
     'receipt': 'R006/BOX/receipt.json', 'raw_owner_status': 'ACCEPTED', 'baseline_owner_status': 'ACCEPTED'},
    {'id': 'repeat-01', 'label': 'R009 repeat1 rejected BOX case',
     'raw': 'R009/attempts/PIXEL-R009-B-REPEAT-01/raw.png',
     'raw_sha256': '00b8fbdce03afc8ad9dc10c918776c3865d8a22acfa452b8239b5c3b48c16b91',
     'baseline': 'R009/processed/PIXEL-R009-B-REPEAT-01/final.png',
     'baseline_sha256': '461b4beb46c54b03d05170adafa24ee015630573a3213bcb94de736ce2c7729c',
     'receipt': 'R009/processed/PIXEL-R009-B-REPEAT-01/receipt.json',
     'raw_owner_status': 'NOT_REVIEWED', 'baseline_owner_status': 'REJECTED_HAIR_SHOES_HANDS'},
    {'id': 'preferred-B02', 'label': 'R013 B02 BOX relative preference only',
     'raw': 'R013/attempts/PIXEL-R013-ACCEPTED-B02/raw.png',
     'raw_sha256': '7a616cb0c05ebdd276fab7a3c6a3d9e561ef207d83458eaaa7ffb755effeac72',
     'baseline': 'R013/processed/ACCEPTED-B02/final.png',
     'baseline_sha256': '5bb42747e194e9301d0ad221a33edcec48c274342755f15630a0e484db296d9c',
     'receipt': 'R013/processed/ACCEPTED-B02/receipt.json',
     'raw_owner_status': 'NOT_REVIEWED', 'baseline_owner_status': 'RELATIVE_PREFERENCE_NOT_ACCEPTED'},
]
BASE_RECIPE = {'filter': 'BOX', 'alpha_threshold': 128, 'prequantize_P1': False,
               'sampling_space': 'PILLOW_RGBA', 'palette': 'P1'}
ROIS = {'hair': [46, 15, 85, 45], 'weapon-hand': [42, 69, 57, 87],
        'empty-hand': [74, 70, 87, 87], 'shoes': [48, 95, 85, 118]}
ROUNDS = {
    'R014': {'title': '縮格濾鏡', 'factor': 'filter',
             'options': [('BOX', {}), ('LANCZOS', {'filter': 'LANCZOS'}),
                         ('HAMMING', {'filter': 'HAMMING'}), ('BICUBIC', {'filter': 'BICUBIC'})]},
    'R015': {'title': '輸出 alpha 門檻', 'factor': 'alpha_threshold',
             'options': [('A128', {}), ('A64', {'alpha_threshold': 64}), ('A192', {'alpha_threshold': 192})]},
    'R016': {'title': '縮格前 P1 RGB 預量化', 'factor': 'prequantize_P1',
             'options': [('POST_ONLY', {}), ('PRE_AND_POST', {'prequantize_P1': True})]},
    'R017': {'title': 'sRGB 與 linear-light 預乘 alpha 平均', 'factor': 'sampling_space',
             'options': [('PILLOW_BRIDGE', {}), ('SRGB_FLOAT', {'sampling_space': 'SRGB_FLOAT'}),
                         ('LINEAR_FLOAT', {'sampling_space': 'LINEAR_FLOAT'})]},
    'R018': {'title': '固定 P1 與每圖自適應32色', 'factor': 'palette',
             'options': [('P1_FIXED', {}), ('ADAPTIVE32', {'palette': 'MEDIANCUT32'})]},
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def relative(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def put(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def write_text(path, text):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(text)


def save(image, path):
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def utc():
    return datetime.now(timezone.utc).isoformat()


def geometry_only(transform):
    return {'source_alpha_bbox': transform['source_alpha_bbox'],
            'uniform_scale': transform.get('uniform_scale', transform.get('scale_nominal')),
            'resized_size': transform['resized_size'],
            'origin_xy': transform.get('origin_xy', transform.get('translation', [])[:2]),
            'canvas_size': [128, 128], 'nominal_anchor': [64, 116], 'nominal_ground': 116,
            'bbox_alpha_threshold': 128, 'body_height': 'UNKNOWN; bbox includes weapon'}


def p1_colors():
    return load(PAL)['palette_rgb']


def fixed_map(rgb, colors):
    """Same flattened visible-RGB Pillow palette mapping as historical.convert."""
    if not len(rgb):
        return np.empty((0, 3), dtype=np.uint8)
    palette = Image.new('P', (1, 1))
    flat = [v for color in colors for v in color]
    palette.putpalette(flat + flat[:3] * (256 - len(colors)))
    strip = Image.fromarray(np.asarray(rgb, dtype=np.uint8).reshape(1, -1, 3))
    return np.asarray(strip.quantize(palette=palette, dither=Image.Dither.NONE).convert('RGB'))[0]


def srgb_decode(rgb):
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)


def srgb_encode(rgb):
    rgb = np.clip(rgb, 0, 1)
    return np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - 0.055)


def float_premultiplied_box(image, size, linear=False):
    """Matched F-mode BOX averages: identical alpha/precision, encoding alone varies.

    Float64 transfer arithmetic, Pillow F-mode float32 BOX channel averages,
    unpremultiply, encoded RGB/alpha half-up rounded to uint8. No matte fill.
    """
    rgba = np.asarray(image.convert('RGBA'), dtype=np.float64) / 255.0
    alpha = rgba[:, :, 3]
    rgb = srgb_decode(rgba[:, :, :3]) if linear else rgba[:, :, :3]
    def average(channel):
        return np.asarray(Image.fromarray(channel.astype(np.float32)).resize(tuple(size), Image.Resampling.BOX), dtype=np.float64)
    a = average(alpha)
    premult = np.stack([average(rgb[:, :, c] * alpha) for c in range(3)], axis=-1)
    straight = np.divide(premult, a[:, :, None], out=np.zeros_like(premult), where=a[:, :, None] > 0)
    if linear:
        straight = srgb_encode(straight)
    result = np.concatenate([straight, a[:, :, None]], axis=2)
    result[a == 0] = 0
    return Image.fromarray(np.floor(np.clip(result, 0, 1) * 255 + 0.5).astype(np.uint8))


def finish_small(small, geometry, threshold=128, palette_mode='P1', colors=None):
    rgba = np.asarray(small.convert('RGBA'))
    visible = rgba[:, :, 3] >= threshold
    rgb = rgba[:, :, :3][visible]
    palette_info = {'mode': palette_mode, 'dither': 'NONE'}
    if palette_mode == 'P1':
        configured = colors if colors is not None else p1_colors()
        mapped = fixed_map(rgb, configured)
        palette_info['configured_palette_rgb'] = configured
    elif palette_mode == 'MEDIANCUT32':
        if not len(rgb):
            raise ValueError('Adaptive palette has no visible samples')
        strip = Image.fromarray(rgb[None, :, :])
        quantized = strip.quantize(colors=32, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        mapped = np.asarray(quantized.convert('RGB'))[0]
        allocated = quantized.getpalette()[:96]
        palette_info['configured_palette_rgb'] = [allocated[i:i + 3] for i in range(0, len(allocated), 3)]
        palette_info['training_samples'] = int(len(rgb))
        palette_info['training_scope'] = 'Only visible post-BOX RGB; no semantic part labels'
    else:
        raise ValueError(palette_mode)
    out = np.zeros_like(rgba)
    out[:, :, :3][visible] = mapped
    out[:, :, 3][visible] = 255
    final = Image.new('RGBA', tuple(geometry['canvas_size']))
    final.paste(Image.fromarray(out), tuple(geometry['origin_xy']))
    palette_info['used_palette_rgb'] = sorted({tuple(int(v) for v in c) for c in mapped})
    palette_info['used_colors'] = len(palette_info['used_palette_rgb'])
    return final, palette_info


def process(raw, geometry, recipe):
    """Uses frozen geometry verbatim; never recomputes alpha bbox/fit/origin."""
    started = time.perf_counter()
    cropped = raw.convert('RGBA').crop(tuple(geometry['source_alpha_bbox']))
    before_resize = None
    if recipe['prequantize_P1']:
        pixels = np.array(cropped)
        pixels[:, :, :3] = fixed_map(pixels[:, :, :3].reshape(-1, 3), p1_colors()).reshape(pixels.shape[:2] + (3,))
        before_resize = Image.fromarray(pixels)
        cropped = before_resize
    if recipe['sampling_space'] == 'PILLOW_RGBA':
        small = cropped.resize(tuple(geometry['resized_size']), getattr(Image.Resampling, recipe['filter']))
    else:
        if recipe['filter'] != 'BOX':
            raise ValueError('Float matched-pair supports BOX only')
        small = float_premultiplied_box(cropped, geometry['resized_size'], recipe['sampling_space'] == 'LINEAR_FLOAT')
    sample_seconds = time.perf_counter() - started
    started = time.perf_counter()
    final, palette = finish_small(small, geometry, recipe['alpha_threshold'], recipe['palette'])
    return final, small, before_resize, palette, {'sampling_seconds': sample_seconds,
            'final_alpha_palette_placement_seconds': time.perf_counter() - started}


def metrics(final, control):
    a, b = np.asarray(control), np.asarray(final)
    changed = np.any(a != b, axis=2)
    av, bv = a[:, :, 3] > 0, b[:, :, 3] > 0
    added, removed = ~av & bv, av & ~bv
    both = av & bv
    data = {'canvas_pixels_denominator': 128 * 128, 'rgba_changed_pixels': int(changed.sum()),
            'rgb_changed_on_common_visible_pixels': int((np.any(a[:, :, :3] != b[:, :, :3], axis=2) & both).sum()),
            'common_visible_pixels_denominator': int(both.sum()), 'alpha_added_pixels': int(added.sum()),
            'alpha_removed_pixels': int(removed.sum()), 'control_visible_pixels': int(av.sum()),
            'output_visible_pixels': int(bv.sum()), 'pixel_equal_to_control': bool(not changed.any()),
            'roi_scope': 'Fixed context rectangles from R010, not semantic masks; subjects/parts may fall outside. Not anatomy/preference scores.',
            'roi_context_differences': {}}
    for name, (x0, y0, x1, y1) in ROIS.items():
        data['roi_context_differences'][name] = {'half_open': ROIS[name], 'pixels_denominator': (x1-x0)*(y1-y0),
                'changed_pixels': int(changed[y0:y1, x0:x1].sum())}
    return data, changed, added, removed


def mechanical(final, geometry):
    pixels = np.asarray(final)
    flags = []
    colors = len({tuple(p) for p in pixels[:, :, :3][pixels[:, :, 3] > 0]})
    if final.size != (128, 128): flags.append('canvas_size')
    if not set(np.unique(pixels[:, :, 3])).issubset({0, 255}): flags.append('non_binary_alpha')
    if np.any(pixels[pixels[:, :, 3] == 0] != 0): flags.append('transparent_RGB')
    if colors > 32: flags.append('palette_exceeded')
    bbox = final.getbbox()
    if not bbox or not (0 < bbox[0] < bbox[2] < 128 and 0 < bbox[1] < bbox[3] < 128): flags.append('unsafe_border')
    return {'status': 'PASS_TECHNICAL' if not flags else 'FAIL_TECHNICAL', 'flags': flags,
            'visible_colors': colors, 'alpha_bbox': list(bbox) if bbox else None,
            'frozen_geometry': geometry, 'owner_review': OWNER}


def source_records():
    records = []
    for source in SOURCES:
        row = deepcopy(source)
        for key in ['raw', 'baseline', 'receipt']:
            row[key + '_path'] = relative(APP / 'research/experiments' / row.pop(key))
        row['transform'] = geometry_only(load(ROOT / row['receipt_path'])['transform'])
        records.append(row)
    return records


def assert_inputs(inputs):
    for item in inputs['files']:
        if sha(item['path']) != item['sha256']:
            raise ValueError('Input hash drift: ' + item['path'])


def gate_baselines(sources):
    rows = []
    for source in sources:
        start = time.perf_counter()
        with Image.open(ROOT / source['raw_path']) as raw:
            replay, transform = historical.convert(raw)
        expected = Image.open(ROOT / source['baseline_path']).convert('RGBA')
        own, _, _, _, _ = process(Image.open(ROOT / source['raw_path']), source['transform'], BASE_RECIPE)
        row = {'source_id': source['id'], 'historical_pixels_equal': replay.tobytes() == expected.tobytes(),
               'new_processor_pixels_equal': own.tobytes() == expected.tobytes(),
               'geometry_equal': geometry_only(transform) == source['transform'],
               'elapsed_seconds': time.perf_counter() - start, 'baseline_sha256': source['baseline_sha256']}
        rows.append(row)
    return {'status': 'PASS' if all(r['historical_pixels_equal'] and r['new_processor_pixels_equal'] and r['geometry_equal'] for r in rows) else 'STOP',
            'sources_denominator': 3, 'rows': rows, 'new_image_calls': 0, 'not_owner_acceptance': True}


def freeze(round_id):
    base = APP / 'research/experiments' / round_id
    base.mkdir(exist_ok=False)
    sources = source_records()
    paths = [Path(__file__).resolve(), TOOLS / 'finish_b_repeat.py', TOOLS / 'reference_pixels.py', PAL, CHECKER,
             ROOT / 'tests/test_front_postprocess_matrix.py', ROOT / 'AGENTS.md', ROOT / 'LAB_GOVERNANCE.md',
             ROOT / 'lab-registry.json', APP / 'METHOD.md', APP / 'STYLE_TARGET.md']
    paths.extend(APP / 'research/reviews' / name / 'decision.json' for name in ['OWNER-20261215-02', 'OWNER-20261216-01', 'OWNER-20261216-02'])
    paths.extend(ROOT / row[key] for row in sources for key in ['raw_path', 'baseline_path', 'receipt_path'])
    files = [{'path': str(p.resolve()), 'project_relative_path': relative(p) if p.is_relative_to(ROOT) else None,
              'sha256': sha(p)} for p in paths]
    for source in sources:
        for prefix in ['raw', 'baseline']:
            if sha(ROOT / source[prefix + '_path']) != source[prefix + '_sha256']:
                raise ValueError('Pinned source hash mismatch')
    inputs = {'id': 'PIXEL-' + round_id + '-INPUTS', 'frozen_utc': utc(), 'sources': sources,
              'files': files, 'runtime': {'python': sys.version, 'pillow': PILLOW_VERSION, 'numpy': np.__version__},
              'existing_tool_interfaces': [
                  {'call': 'finish_b_repeat.convert(PIL.Image)', 'role': 'All-three historical replay and geometry authority', 'path': relative(TOOLS/'finish_b_repeat.py'), 'sha256': sha(TOOLS/'finish_b_repeat.py')},
                  {'call': 'reference_pixels.previews(image, folder, prefix)', 'role': 'Exact existing light/dark 1x/4x NEAREST display previews', 'path': relative(TOOLS/'reference_pixels.py'), 'sha256': sha(TOOLS/'reference_pixels.py')},
                  {'call': 'check_sprite_crop_integrity.py MODE PATHS', 'modes': ['edge-clip','stray-fragment','matte-residue','edge-fringe'], 'role': 'Unmodified shared static QC; stdout/stderr retained', 'path': str(CHECKER), 'sha256': sha(CHECKER)}],
              'uncovered_capability': 'Existing converter has one BOX/alpha128/post-P1 path; previews display only; checker does not compare sampling/alpha/prequantization/color-space/palette. This experiment-only wrapper adds fixed-geometry options, not a replacement production exporter.',
              'maintenance_owner': 'sprite-lab root; pixel_tools_research bounded implementation',
              'limits': ['No anatomy or author-preference inference from mechanical metrics', 'B02 BOX relative preference only; raw NOT_REVIEWED', 'No source/rolling document/hold changes']}
    put(base / 'inputs.json', inputs)
    shutil.copyfile(__file__, base / 'tool.py.snapshot')
    options = []
    for index, (name, overrides) in enumerate(ROUNDS[round_id]['options']):
        recipe = dict(BASE_RECIPE, **overrides)
        options.append({'id': name, 'recipe': recipe, 'role': 'HISTORICAL_REPLAY' if index == 0 else 'NEW_POSTPROCESS_CANDIDATE', 'owner_review': OWNER})
    contract = {'id': 'PIXEL-' + round_id, 'frozen_utc': utc(), 'status': 'FROZEN_BEFORE_VARIANT_EXECUTION',
                'title': ROUNDS[round_id]['title'], 'single_factor': ROUNDS[round_id]['factor'],
                'input_manifest_sha256': sha(base / 'inputs.json'), 'tool_sha256': sha(__file__),
                'options': options, 'sources': sources, 'scope': 'Existing three independent static front raws; no new generation, directions or animation',
                'budget': {'image_calls': 0, 'repair_calls': 0, 'new_raw_candidates': 0, 'source_cases': 3,
                           'historical_replay_outputs': 3, 'new_postprocess_candidates': 3*(len(options)-1),
                           'total_final_outputs': 3*len(options), 'max_display_boards': 6},
                'fixed': ['Source PNG bytes', 'Per-source alpha128 bbox/uniform fit/origin/canvas/ground', 'No recrop, part edits, warp or repositioning',
                          'No dither; post-quantization stays P1 except explicit R018 palette factor', 'No source acceptance inheritance'],
                'criteria': ['All three historical.convert replays and new BOX control equal existing baseline pixels',
                             'Each recipe differs from control only in named factor', 'Saved output readback/geometry and transparent RGB verified',
                             'Raw shared checker output and all flags retained; not an art verdict'],
                'stops': ['Any source/tool/hash drift', 'Any three-source baseline or geometry replay mismatch',
                          'Unexpected existing destination', 'Algorithm outside the frozen factor; preserve failure rather than change criteria'],
                'R017_comparison': 'PILLOW_BRIDGE is historical uint8 precision control. Only SRGB_FLOAT vs LINEAR_FLOAT isolates encoding; float-vs-Pillow precision differences reported separately.' if round_id == 'R017' else None,
                'owner_review': OWNER}
    put(base / 'contract.json', contract)
    put(base / 'workflow-events/01-freeze.json', {'utc': utc(), 'purpose': 'Freeze zero-call inputs, exact interfaces, geometry and single-factor recipe',
            'inputs_sha256': sha(base/'inputs.json'), 'contract_sha256': sha(base/'contract.json'), 'improvement': 'Explicit three-source/one-factor binding', 'insufficient': 'No result or aesthetic verdict yet', 'next': 'Three-source replay gate'})
    return base


def board(round_id, source, rows, destination, background):
    bg = '#eee9df' if background == 'light' else '#252b3a'
    fg = '#202530' if background == 'light' else '#eee9df'
    width, height = 540 * len(rows), 790
    image = Image.new('RGB', (width, height), bg)
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=19)
    draw.text((15, 12), round_id + ' / ' + source['id'] + ' / derived outputs NOT_REVIEWED', fill=fg, font=font)
    draw.text((15, 42), 'Top: native 1x. Bottom: integer NEAREST 4x. No geometry edits.', fill=fg, font=font)
    for index, row in enumerate(rows):
        x = index * 540 + 14
        draw.text((x, 78), row['option_id'], fill=fg, font=font)
        draw.text((x, 108), 'RGBA changed vs replay: ' + str(row['diff']['rgba_changed_pixels']), fill=fg, font=font)
        final = Image.open(ROOT/row['final_path']).convert('RGBA')
        for scale, y in [(1,145),(4,285)]:
            display = Image.new('RGBA', final.size, bg)
            display.alpha_composite(final)
            image.paste(display.resize((128*scale,128*scale), Image.Resampling.NEAREST).convert('RGB'), (x,y))
    save(image, destination)


def palette_overlap(rows):
    result=[]
    methods=sorted({r['option_id'] for r in rows})
    for method in methods:
        selected=[r for r in rows if r['option_id']==method]
        for i,left in enumerate(selected):
            for right in selected[i+1:]:
                for field in ['configured_palette_rgb','used_palette_rgb']:
                    a={tuple(c) for c in left['palette'][field]};b={tuple(c) for c in right['palette'][field]}
                    result.append({'option':method,'sources':[left['source_id'],right['source_id']], 'palette_field':field,
                                   'left_unique_colors':len(a),'right_unique_colors':len(b),'intersection':len(a&b),
                                   'union':len(a|b),'jaccard':len(a&b)/len(a|b) if a|b else None,
                                   'interpretation':'Color-set overlap only; different source content confounds used-color overlap. Not semantic protection, consistency acceptance or quality.'})
    return result


def execute(round_id):
    base=APP/'research/experiments'/round_id
    inputs,contract=load(base/'inputs.json'),load(base/'contract.json')
    assert_inputs(inputs)
    if sha(base/'inputs.json')!=contract['input_manifest_sha256'] or sha(__file__)!=contract['tool_sha256']:
        raise ValueError('Contract binding mismatch')
    frozen_contract_hash=sha(base/'contract.json')
    started=time.perf_counter();started_utc=utc()
    gate=gate_baselines(contract['sources'])
    put(base/'checks/baseline-gate.json',gate)
    if gate['status']!='PASS':
        put(base/'STOP.json',{'utc':utc(),'reason':'Three-source baseline mismatch','gate':gate,'new_image_calls':0})
        return {'round':round_id,'status':'STOP_BASELINE_GATE'}
    put(base/'workflow-events/02-baseline-gate.json',{'utc':utc(),'purpose':'Replay all three historical outputs before variants','status':'PASS_TECHNICAL',
            'improvement':'No historical conversion drift','insufficient':'Replay equality is not new author acceptance','next':'Execute frozen single-factor variants'})
    rows=[]
    for source in contract['sources']:
        raw=Image.open(ROOT/source['raw_path']).convert('RGBA')
        geometry=source['transform']
        parent=base/'sources'/source['id'];parent.mkdir(parents=True,exist_ok=False)
        cropped=raw.crop(tuple(geometry['source_alpha_bbox']))
        save(cropped,parent/'raw-crop.png');save(cropped.getchannel('A'),parent/'raw-crop-alpha.png')
        put(parent/'geometry.json',geometry)
        control=Image.open(ROOT/source['baseline_path']).convert('RGBA')
        per_source=[]
        for option in contract['options']:
            dest=base/'processed'/source['id']/option['id'];dest.mkdir(parents=True,exist_ok=False)
            start=time.perf_counter()
            final,small,prequant,palette,timing=process(raw,geometry,option['recipe'])
            if prequant is not None:
                save(prequant,dest/'prequantized-original-size.png')
                if not np.array_equal(np.asarray(prequant)[:,:,3],np.asarray(cropped)[:,:,3]):raise ValueError('Prequant changed alpha')
            save(small,dest/'small-rgba.png');save(small.getchannel('A'),dest/'small-alpha.png')
            save(final,dest/'final.png');save(final.getchannel('A'),dest/'final-alpha.png')
            previews(final,dest,'final')
            if Image.open(dest/'final.png').convert('RGBA').tobytes()!=final.tobytes():raise ValueError('Output readback mismatch')
            diff,changed,added,removed=metrics(final,control)
            for label,mask in [('diff-mask',changed),('alpha-added',added),('alpha-removed',removed)]:
                save(Image.fromarray(mask.astype(np.uint8)*255),dest/(label+'.png'))
            recipe={'option':option, 'source_raw_path':source['raw_path'],'source_raw_sha256':source['raw_sha256'],
                    'frozen_geometry':geometry, 'controls':{'bbox_alpha_threshold':128,'post_alpha_threshold':option['recipe']['alpha_threshold'],
                    'transparent_RGB':'zero', 'adaptive_training':'visible post-BOX only' if round_id=='R018' else 'N/A'},
                    'float_arithmetic':'float64 transfer; Pillow F float32 BOX; round-half-up uint8' if 'FLOAT' in option['recipe']['sampling_space'] else 'Pillow RGBA resize (internal 8-bit premultiplication)',
                    'no_geometry_recompute':True,'no_manual_pixel_edits':True,'owner_review':OWNER}
            put(dest/'recipe.json',recipe);put(dest/'palette.json',palette)
            check=mechanical(final,geometry);put(dest/'mechanical.json',check)
            row={'source_id':source['id'],'option_id':option['id'],'role':option['role'],'final_path':relative(dest/'final.png'),
                 'final_sha256':sha(dest/'final.png'),'transform':geometry,'palette':palette,'diff':diff,'mechanical':check,
                 'receipt_path':relative(dest/'receipt.json'),'recipe_path':relative(dest/'recipe.json'),
                 'processing_seconds':time.perf_counter()-start,'stage_timing':timing,'owner_review':OWNER}
            put(dest/'receipt.json',row);rows.append(row);per_source.append(row)
        for background in ['light','dark']:
            board(round_id,source,per_source,base/'boards'/(source['id']+'-'+background+'.png'),background)
    if round_id=='R017':
        pairs=[]
        for source in contract['sources']:
            selected={r['option_id']:r for r in rows if r['source_id']==source['id']}
            for control_name,variant_name,meaning in [('PILLOW_BRIDGE','SRGB_FLOAT','precision/implementation bridge; NOT encoding effect'),
                                                      ('SRGB_FLOAT','LINEAR_FLOAT','Matched-float encoding comparison')]:
                left,right=selected[control_name],selected[variant_name]
                pair,mask,added,removed=metrics(Image.open(ROOT/right['final_path']).convert('RGBA'),Image.open(ROOT/left['final_path']).convert('RGBA'))
                path=base/'comparisons'/source['id']/(control_name+'-vs-'+variant_name+'-mask.png');save(Image.fromarray(mask.astype(np.uint8)*255),path)
                pairs.append({'source_id':source['id'],'control':control_name,'variant':variant_name,'meaning':meaning,'diff':pair,'mask_path':relative(path)})
        put(base/'checks/float-pair-comparisons.json',{'pairs':pairs,'art_verdict':'NOT_REVIEWED','scope':'Only matched-float pair isolates sampling encoding; bridge includes uint8-vs-float precision.'})
    if round_id=='R018':put(base/'checks/palette-cross-source.json',{'rows':palette_overlap(rows),'semantic_part_protection':False})
    put(base/'workflow-events/03-variants.json',{'utc':utc(),'purpose':'Execute only the frozen factor with the same per-source geometry','outputs':len(rows),
        'improvement':'All options can be directly traced to the same raw/geometry','insufficient':'Mechanical differences do not rank art quality','next':'Shared checker, source rehash, final readback'})
    shared=[]
    for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe']:
        command=[sys.executable,'-B',str(CHECKER),mode]+[str(ROOT/r['final_path']) for r in rows]
        t=time.perf_counter();call=subprocess.run(command,capture_output=True,text=True,encoding='utf-8')
        shared.append({'mode':mode,'command':command,'exit_code':call.returncode,'stdout':call.stdout,'stderr':call.stderr,'elapsed_seconds':time.perf_counter()-t})
    put(base/'checks/shared-qc.json',{'checker_path':str(CHECKER),'checker_sha256':sha(CHECKER),'calls':shared,
        'file_mode_inspections':len(rows)*4,'limits':'Flags retained including replay controls; machine QC is not art acceptance. No animation/handedness/style checks.'})
    assert_inputs(inputs)
    if sha(base/'contract.json')!=frozen_contract_hash:raise ValueError('Contract modified during run')
    for row in rows:
        if sha(ROOT/row['final_path'])!=row['final_sha256']:raise ValueError('Final hash mismatch')
        if row['transform']!=next(s['transform'] for s in contract['sources'] if s['id']==row['source_id']):raise ValueError('Geometry changed')
    statistics={'round':round_id,'new_image_calls':0,'new_raw_candidates':0,'source_raws_reused':3,'source_cases_denominator':3,
                'historical_replay_outputs':3,'new_postprocess_candidate_outputs':len(rows)-3,'total_final_outputs':len(rows),
                'changed_new_candidate_outputs':sum(r['role']!='HISTORICAL_REPLAY' and not r['diff']['pixel_equal_to_control'] for r in rows),
                'mechanical_pngs_checked':len(rows),'mechanical_pngs_passed':sum(not r['mechanical']['flags'] for r in rows),
                'shared_checker_invocations':4,'shared_checker_flagged_invocations':sum(c['exit_code']==1 for c in shared),
                'shared_checker_error_invocations':sum(c['exit_code'] not in [0,1] for c in shared),'shared_file_mode_inspections':len(rows)*4,
                'owner_reviewed_new_outputs':0,'owner_acceptance_rate':'NOT_REVIEWED; 0 reviewed new outputs, no art success denominator',
                'ai_art_reviews':0,'generation_elapsed_ms':'NOT_APPLICABLE; zero generation calls',
                'local_started_utc':started_utc,'local_finished_utc':utc(),'local_elapsed_seconds':time.perf_counter()-started,
                'processing_seconds_sum':sum(r['processing_seconds'] for r in rows),'shared_checker_seconds_sum':sum(c['elapsed_seconds'] for c in shared),
                'timing_scope':'Monotonic local processing/serialization/QC; excludes prior generation and later documentation finalization',
                'owner_review':OWNER,'rows':rows}
    put(base/'statistics.json',statistics)
    viewer={'id':'PIXEL-'+round_id+'-VIEWER-PROPOSAL','integration_status':'PROPOSAL_ONLY_NO_VIEWER_FILES_CHANGED','experiment_id':round_id,
            'title':contract['title'],'default_source':'original-B','default_option':contract['options'][0]['id'],'sources':[],'variants':[],
            'methods':[{'id':o['id'],'label':o['id'],'recipe':o['recipe'],'role':o['role']} for o in contract['options']],
            'result_path':relative(base/'RESULTS.md'),'workflow_path':relative(base/'WORKFLOW.md'),'statistics_path':relative(base/'statistics.json'),
            'contract_path':relative(base/'contract.json'),'check_path':relative(base/'checks/shared-qc.json'),'owner_review':OWNER}
    for source in contract['sources']:
        item=deepcopy(source);item['options']=[]
        item['raw']={'path':source['raw_path'],'sha256':source['raw_sha256'],'parent_owner_status':source['raw_owner_status']}
        selected={r['option_id']:r for r in rows if r['source_id']==source['id']}
        replay=selected[contract['options'][0]['id']]
        item['control']={'path':replay['final_path'],'sha256':replay['final_sha256'],'owner_review':OWNER}
        for row in [r for r in rows if r['source_id']==source['id']]:
            item['options'].append({'id':row['option_id'],'label':row['option_id'],'final_path':row['final_path'],'final_sha256':row['final_sha256'],
                'native_size':[128,128],'transform':row['transform'],'receipt_path':row['receipt_path'],'recipe_path':row['recipe_path'],
                'check_path':row['final_path'].replace('final.png','mechanical.json'),'diff_mask_path':row['final_path'].replace('final.png','diff-mask.png'),
                'raw_intermediate_path':relative(base/'sources'/source['id']/'raw-crop.png'),'small_path':row['final_path'].replace('final.png','small-rgba.png'),
                'palette_path':row['final_path'].replace('final.png','palette.json'),'owner_review':OWNER})
            if row['role']!='HISTORICAL_REPLAY':
                pair_control=selected['SRGB_FLOAT'] if round_id=='R017' and row['option_id']=='LINEAR_FLOAT' else replay
                note='Single declared postprocessing factor; fixed source geometry; new derived images NOT_REVIEWED.'
                if round_id=='R017':
                    note='Matched float sRGB/linear encoding comparison.' if row['option_id']=='LINEAR_FLOAT' else 'Pillow uint8 versus float precision/implementation bridge; not an encoding effect.'
                viewer['variants'].append({'source_id':source['id'],'id':source['id']+'-'+row['option_id'],'label':source['label']+' / '+row['option_id'],
                    'control_path':pair_control['final_path'],'control_sha256':pair_control['final_sha256'],
                    'candidate_path':row['final_path'],'candidate_sha256':row['final_sha256'],'receipt_path':row['receipt_path'],
                    'control_option_id':pair_control['option_id'],'candidate_option_id':row['option_id'],'note':note,'owner_review':OWNER})
        viewer['sources'].append(item)
    viewer['board_paths']=[relative(p) for p in sorted((base/'boards').glob('*.png'))]
    put(base/'viewer-integration.json',viewer)
    lines=['# '+round_id+'：'+contract['title'],'','狀態：零產圖對照完成；所有本輪衍生圖作者尚未驗收。','',
           '本輪只觀察固定正面 raw 經指定後製因素產生的像素差異，沒有評定哪張比較好。三張來源分別為：已接受原 B、BOX 被否決的 R009 重產1、只有 BOX 相對偏好的 R013 B02；B02 raw 尚未驗收。所有重播／衍生圖均不自動繼承父圖接受。','',
           '## 數量及判準','',f'- 0產圖呼叫、0新 raw；3張既有 raw。3張歷史對照重播，{len(rows)-3}張新後製候選，共{len(rows)}張 final。',
           '- 三來源的既有 convert 與本輪 BOX 控制皆逐像素重播相同，才執行所有變體。幾何只從原 alpha128 bbox／uniform fit／origin 凍結一次。',
           f'- 機械檢查 {statistics["mechanical_pngs_passed"]}/{len(rows)}；共享 checker 4次呼叫，{statistics["shared_checker_flagged_invocations"]}次有旗標、{statistics["shared_checker_error_invocations"]}次錯誤。呼叫分母與逐檔模式分母分開；旗標原樣保留，不自動修掉。','',
           '| 來源 | 選項 | RGBA差異像素／16384 | 透明新增 | 透明移除 | 可見色數 |','| --- | --- | ---: | ---: | ---: | ---: |']
    lines.extend('| '+r['source_id']+' | '+r['option_id']+' | '+str(r['diff']['rgba_changed_pixels'])+' | '+str(r['diff']['alpha_added_pixels'])+' | '+str(r['diff']['alpha_removed_pixels'])+' | '+str(r['palette']['used_colors'])+' |' for r in rows)
    lines+=['','## 改善、仍不足及下一步','',
            '改善的是可追溯的因素比較：同來源所有選項固定 bbox／尺寸／起點，保留原尺寸裁切、縮格RGBA、alpha、色盤、配方、差異mask、深淺1×/4×與6張原生顯示板。沒有手工修像素、分件重放、重畫或動畫逐格置中。',
            '不足：三個來源內容不同且各僅一張，差異不是可靠性或美術成功率；色數與ROI變動不代表手、頭髮或鞋正確。固定ROI只是脈絡矩形，人物部位可能落出，不能當語意mask。生成造型差異仍在，後製不能保證解剖修正。',
            'R017只有 SRGB_FLOAT／LINEAR_FLOAT 同精度配對可歸為色彩空間比較；PILLOW_BRIDGE／SRGB_FLOAT另記數值實作精度差。R018自適應色盤只由該圖可見色訓練，沒有語意部位保護；跨來源色盤重疊是集合統計。',
            '下一步：作者在同來源比較1×與深淺底，分別判讀原B／否決案例／偏好B02的新選項；確認偏好後再設相鄰來源複驗，不能由程式差異自動選勝者或恢復已否決NEAREST／空白重畫。','',
            '## 入口','', '- [工作流程](WORKFLOW.md)', '- [契約](contract.json)／[來源與工具hash](inputs.json)',
            '- [統計及耗時](statistics.json)／[共享checker原始結果](checks/shared-qc.json)', '- [檢視器接入提案](viewer-integration.json)','']
    lines.extend('- [原生對照板 '+p.stem+']('+p.relative_to(base).as_posix()+')' for p in sorted((base/'boards').glob('*.png')))
    write_text(base/'RESULTS.md','\n'.join(lines)+'\n')
    write_text(base/'WORKFLOW.md','\n'.join(['# '+round_id+' 工作流程','',
        '1. 讀治理、METHOD、STYLE_TARGET及三份作者判定。凍結來源／歷史final／receipt／P1／convert／previews／checker／本工具與標準unittest hash。目的：限定相對偏好和接受範圍；不足：尚無候選結果。',
        '2. 凍結0呼叫契約與每來源alpha128 bbox／uniform fit／origin；all-three歷史convert和本工具BOX逐像素重播，任一不符即STOP。改善：避免在不同底線上比較；不足：重播不等於新圖驗收。',
        '3. 依契約只改'+contract['single_factor']+'，其餘幾何、後製與無抖色規則固定。保存裁切、縮格/alpha、prequant中間（若適用）、final及實際色盤。改善：控制因素可重現；不足：不處理生成造型或語意部位。',
        '4. 與各自BOX重播比較RGBA、共同可見RGB、透明新增／移除、粗ROI。R017另比同浮點sRGB／linear並保留精度bridge；R018記每來源色盤及集合漂移。改善：分開輪廓與顏色差異；不足：不構成美術分數。',
        '5. 重用reference_pixels.previews產1×／4×深淺底；6張對照板只用真實候選整數放大，無合成重畫。機械檢查及四個共享checker模式保留原始stdout/stderr/exit code。改善：留下可核對結果；不足：旗標不代替作者或Astra判定。',
        '6. 單調時鐘量本地處理與checker耗時，0image calls另列。最後重核輸入、契約、輸出hash/尺寸；列artifact index及讀回。作者尚未驗收，待root接入既有viewer／整合驗證；本工具不改viewer、日誌、hold、Git或舊研究。','']))
    put(base/'workflow-events/04-checks-and-summary.json',{'utc':utc(),'purpose':'Retain raw QC and bounded results with separate denominators','improvement':'Source hashes and frozen geometry verified again',
        'insufficient':'No AI art review or new author acceptance; local static results only','next':'Root integration/Astra and owner visual review'})
    put(base/'checks/final-readback.json',{'status':'PASS_TECHNICAL_READBACK','input_hashes_checked':len(inputs['files']),
        'contract_sha256_unchanged':frozen_contract_hash,'final_outputs_checked':len(rows),'three_historical_baselines_equal':True,
        'same_source_geometry_fixed':True,'new_image_calls':0,'owner_review':OWNER,
        'shared_checker_errors':statistics['shared_checker_error_invocations'],'full_project_tests_or_build':'NOT_RUN; root owns authoritative integration'})
    artifacts=[]
    for path in sorted(base.rglob('*')):
        if path.is_file():
            item={'path':relative(path),'sha256':sha(path),'bytes':path.stat().st_size}
            if path.suffix.lower()=='.png':
                with Image.open(path) as im:item['native_size']=list(im.size);item['mode']=im.mode
            artifacts.append(item)
    put(base/'artifact-index.json',{'round':round_id,'files':artifacts,'index_excludes_itself_and_later_checksum_list':True,'owner_review':OWNER})
    write_text(base/'SHA256SUMS',''.join(sha(p)+'  '+p.relative_to(base).as_posix()+'\n' for p in sorted(base.rglob('*')) if p.is_file()))
    return {'round':round_id,'status':'COMPLETE_NOT_REVIEWED','finals':len(rows),'replays':3,'new_postprocess_candidates':len(rows)-3,
            'mechanical_passed':statistics['mechanical_pngs_passed'],'shared_flagged_calls':statistics['shared_checker_flagged_invocations'],
            'shared_error_calls':statistics['shared_checker_error_invocations'],'elapsed_seconds':statistics['local_elapsed_seconds']}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('command',choices=['freeze','execute','replay-gate'])
    parser.add_argument('--round',choices=list(ROUNDS))
    args=parser.parse_args()
    if args.command=='replay-gate':print(json.dumps(gate_baselines(source_records()),ensure_ascii=False,indent=2));return
    if not args.round:parser.error('--round required')
    result={'round':args.round,'frozen_path':str(freeze(args.round))} if args.command=='freeze' else execute(args.round)
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
