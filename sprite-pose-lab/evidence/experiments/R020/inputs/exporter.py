"""Export explicitly declared motion cells and exposures; never register or resize.

This opt-in exporter does not change historical atk01 exports or generation.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
from PIL import Image


def validate(recipe, size):
    cols, rows = recipe['grid']
    width, height = size
    if not all(type(n) is int and n > 0 for n in [cols, rows]) or width % cols or height % rows:
        raise ValueError('Native canvas must divide exactly into the declared grid')
    cells = recipe['cells']
    ids = [c['id'] for c in cells]
    indices = [c['index'] for c in cells]
    if not cells or len({i.casefold() for i in ids if isinstance(i, str)}) != len(ids) or len(set(indices)) != len(indices):
        raise ValueError('Each source cell needs a unique safe ID and grid index')
    reserved = {'con', 'prn', 'aux', 'nul'} | {f'{p}{n}' for p in ['com', 'lpt'] for n in range(1, 10)}
    if any(not isinstance(i, str) or not i.isascii() or not i.replace('-', '').isalnum()
           or i.casefold().startswith('unused') or i.casefold() in reserved for i in ids):
        raise ValueError('Unsafe source-cell ID')
    if any(type(i) is not int or i < 0 or i >= cols * rows for i in indices):
        raise ValueError('Source-cell index outside grid')
    names = [(next((c['id'] for c in cells if c['index'] == index), f'UNUSED{index + 1:02}') + '.png').casefold()
             for index in range(cols * rows)]
    if len(set(names)) != len(names):
        raise ValueError('Output filenames collide on Windows')
    exposures = recipe['exposures']
    if not exposures or any(e['source'] not in ids or type(e['duration_ms']) is not int or e['duration_ms'] <= 0 for e in exposures):
        raise ValueError('Exposure must reference a declared cell and positive integer duration')
    if recipe['playback'] not in ['once', 'loop']:
        raise ValueError('Playback must explicitly be once or loop')


def export(raw, output, recipe):
    raw, output = Path(raw), Path(output)
    if output.exists():
        raise ValueError('Retain previous exports; output must be fresh')
    with Image.open(raw) as native:
        if native.mode != 'RGBA':
            raise ValueError('Native RGBA required; never fabricate alpha')
        validate(recipe, native.size)
        atlas = native.copy()
    digest = hashlib.sha256(raw.read_bytes()).hexdigest()
    if digest != recipe['raw_sha256']:
        raise ValueError('Raw source SHA mismatch')
    cols, rows = recipe['grid']
    cell_w, cell_h = atlas.width // cols, atlas.height // rows
    source_dir = output / 'native-cells'
    source_dir.mkdir(parents=True)
    source_map = {}
    for index in range(cols * rows):
        image = atlas.crop((index % cols * cell_w, index // cols * cell_h,
                            (index % cols + 1) * cell_w, (index // cols + 1) * cell_h))
        item = next((c for c in recipe['cells'] if c['index'] == index), None)
        name = item['id'] if item else f'UNUSED{index + 1:02}'
        path = source_dir / (name + '.png')
        image.save(path)
        if item:
            source_map[name] = path
    exposure_dir = output / 'frames'
    exposure_dir.mkdir()
    frames = []
    for index, exposure in enumerate(recipe['exposures']):
        path = exposure_dir / f'F{index + 1:02}.png'
        shutil.copyfile(source_map[exposure['source']], path)
        frames.append(Image.open(path).convert('RGBA'))
    durations = [e['duration_ms'] for e in recipe['exposures']]
    animation = output / 'animation.png'
    frames[0].save(animation, save_all=True, append_images=frames[1:], duration=durations,
                   loop=0 if recipe['playback'] == 'loop' else 1, disposal=0, blend=0)
    # Pillow can coalesce identical consecutive frames. Verify the exposure
    # intervals instead of reporting a fabricated decoded-frame count.
    with Image.open(animation) as decoded:
        intervals = []
        for index in range(decoded.n_frames):
            decoded.seek(index)
            intervals.append((decoded.convert('RGBA').tobytes(), int(decoded.info['duration'])))
        if decoded.info['loop'] != (0 if recipe['playback'] == 'loop' else 1):
            raise ValueError('Decoded APNG loop differs from recipe')
    if sum(d for _, d in intervals) != sum(durations):
        raise ValueError('Decoded APNG duration differs from exposures')
    boundary = 0
    for pixels, duration in intervals:
        elapsed = 0
        while elapsed < duration:
            if boundary >= len(frames) or frames[boundary].tobytes() != pixels:
                raise ValueError('Decoded APNG pixels differ from exposure source')
            elapsed += durations[boundary]
            boundary += 1
        if elapsed != duration:
            raise ValueError('Decoded APNG boundaries differ from exposures')
    if boundary != len(frames):
        raise ValueError('Decoded APNG omitted exposures')
    receipt = {'status': 'LOSSLESS_EXPORT_NOT_ART_ACCEPTANCE', 'action': recipe['action'],
               'direction': recipe['direction'], 'raw_sha256': digest,
               'recipe_sha256': hashlib.sha256(json.dumps(recipe, sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
               'exporter_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'grid': recipe['grid'], 'native_canvas': list(atlas.size), 'cell': [cell_w, cell_h],
               'native_candidate_cells': len(recipe['cells']), 'retained_grid_windows': cols * rows,
               'exposures': recipe['exposures'], 'exposure_count': len(frames),
               'selected_source_cells': len({e['source'] for e in recipe['exposures']}),
               'decoded_apng_frames': len(intervals), 'duration_ms': sum(durations),
               'playback': recipe['playback'], 'decoded_exposure_pixels_verified': True,
               'per_frame_transforms': [], 'model_calls': 0, 'owner_review': 'NOT_REVIEWED'}
    (output / 'receipt.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', required=True)
    parser.add_argument('--recipe', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    print(json.dumps(export(args.raw, args.output, json.loads(Path(args.recipe).read_text(encoding='utf-8')))))
