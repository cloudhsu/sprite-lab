"""Read current catalogs and actual art; emit an exclusive cross-Lab snapshot.

No generation, original-art edits, acceptance changes, or viewer writes.
Run from any directory with --output pointing to a new JSON file.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image, __version__ as pillow_version

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools'))
from evidence_paths import resolve_lab_reference

FILES = {}
ISSUES = []


def read(p):
    return json.loads(p.read_bytes())


def record(p, expected=None, picture=False):
    p = p.resolve()
    name = p.relative_to(ROOT).as_posix()
    if name not in FILES:
        row = {'path': name, 'exists': p.is_file()}
        if row['exists']:
            data = p.read_bytes()
            row.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
            if picture:
                with Image.open(io.BytesIO(data)) as im:
                    im.load()
                    row.update(size=list(im.size), mode=im.mode,
                               alpha_extrema=list(im.convert('RGBA').getchannel('A').getextrema()))
        else:
            ISSUES.append({'type': 'MISSING_FILE', 'path': name})
        FILES[name] = row
    row = FILES[name]
    if expected and row.get('sha256') != expected:
        ISSUES.append({'type': 'SHA_MISMATCH', 'path': name,
                       'expected': expected, 'observed': row.get('sha256')})
    return row


def reference(app, value, expected=None, picture=False):
    # Viewer refs are relative to viewer/; plan refs also use this legacy form.
    value = value.replace('\\', '/')
    source = app / 'viewer/catalog.json' if value.startswith('../') else None
    return record(resolve_lab_reference(app, value, source), expected, picture)


def animation(p, frames):
    row = dict(record(p))
    if not row['exists']:
        return row
    with Image.open(p) as im:
        row['size'] = list(im.size)
        row['decoded_exposures'] = im.n_frames
        row['loop'] = im.info.get('loop')
        row['durations_ms'] = []
        row['selected_rgba_equal'] = []
        for i in range(im.n_frames):
            im.seek(i)
            row['durations_ms'].append(im.info.get('duration'))
            if i < len(frames):
                with Image.open(ROOT / frames[i]['selected']['path']) as selected:
                    row['selected_rgba_equal'].append(
                        im.convert('RGBA').tobytes() == selected.convert('RGBA').tobytes()
                        if im.size == selected.size else None)
        row['timeline_matches'] = row['durations_ms'] == [f['duration_ms'] for f in frames]
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    if args.output.exists():
        raise FileExistsError('Snapshot must use a new destination')
    registry = read(ROOT / 'lab-registry.json')
    record(ROOT / 'lab-registry.json')
    for name in ('AGENTS.md', 'LAB_GOVERNANCE.md'):
        record(ROOT / name)
    result = {'document_id': 'SPRITE-ACTION-ASSET-INVENTORY-001',
              'observed_at_utc': datetime.now(timezone.utc).isoformat(),
              'source_commit': subprocess.check_output(
                  ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
              'pillow': pillow_version, 'new_image_calls': 0, 'labs': {}}
    layer = ROOT / 'sprite-layer-lab'
    lc = read(layer / 'action-catalog.json')
    lv = read(layer / 'viewer/catalog.json')
    for p in (layer / 'action-catalog.json', layer / 'viewer/catalog.json'):
        record(p)
    version = next(v for v in lv['versions'] if v['id'] == 'R051-INTEGRATED')
    cells = []
    for a in lc['actions']:
        for direction in lc['directions']:
            cell = {'action': a['id'], 'direction': direction, 'frames': [],
                    'selected_version': None, 'production_status': 'NOT_PRODUCED',
                    'owner_review': 'NOT_REVIEWED'}
            if a['id'] == 'atk01':
                q = version['directions'][direction]
                cell.update(selected_version=version['id'],
                            production_status=version['status'], duration_ms=0)
                for f in q['frames']:
                    im = reference(layer, f['image'], picture=True)
                    recipe_row = reference(layer, f['composition_record'])
                    recipe = read(ROOT / recipe_row['path'])
                    record(ROOT / im['path'], recipe['final_sha256'])
                    layers = [reference(layer, x['image'], x.get('sha256'), True)
                              for x in f['layers']]
                    cell['frames'].append({'id': f['id'], 'selected': im,
                                           'recipe': recipe_row, 'layers': layers,
                                           'duration_ms': f['duration_ms']})
                cell['duration_ms'] = sum(f['duration_ms'] for f in cell['frames'])
                cell['distinct_selected_pngs'] = len({f['selected']['sha256'] for f in cell['frames']})
                cell['animation'] = animation(layer / 'research/experiments/R051/previews' /
                                              f'INTEGRATED-{direction}-512-once.apng', cell['frames'])
            cells.append(cell)
    result['labs']['layer'] = {'clips': cells}
    pose = ROOT / 'sprite-pose-lab'
    pc = read(pose / 'action-production.json')
    pv = read(pose / 'viewer/catalog.json')
    qa = read(pose / 'viewer/qa-findings.json')
    for name in ('action-production.json', 'viewer/catalog.json', 'viewer/qa-findings.json'):
        record(pose / name)
    sequences = {s['id']: s for s in pv['sequences']}
    cells = []
    for c in pc['clips']:
        cell = {k: c[k] for k in ('action', 'direction', 'production_status',
                                  'selected_version', 'owner_review')}
        cell['frames'] = []
        guide = c.get('guide_preparation', {})
        cell['prepared_guide_atlases'] = [reference(pose, guide[k], picture=True)
                                         for k in ('volume_atlas', 'line_atlas') if k in guide]
        if c['selected_version']:
            q = sequences[c['selected_version']]['directions'][c['direction']]
            cell['source_round'] = q.get('source_round')
            cell['scope'] = q.get('scope')
            cell['raw_atlas'] = reference(pose, q['raw_atlas'], q.get('atlas_sha256'), True)
            for f in q['frames']:
                cell['frames'].append({'id': f['id'], 'duration_ms': f['duration_ms'],
                                       'selected': reference(pose, f['raw'], f.get('sha256'), True),
                                       'native': reference(pose, f['native_raw'], f.get('native_sha256'), True)})
            cell['duration_ms'] = sum(f['duration_ms'] for f in cell['frames'])
            cell['distinct_selected_pngs'] = len({f['selected']['sha256'] for f in cell['frames']})
            cell['distinct_native_pngs'] = len({f['native']['sha256'] for f in cell['frames']})
            ex = reference(pose, q['extraction']) if q.get('extraction') else None
            cell['extraction'] = ex
            if q.get('animation'):
                ar = reference(pose, q['animation'])
                anim_path = ROOT / ar['path']
            elif ex:
                anim_path = (ROOT / ex['path']).parent / read(ROOT / ex['path'])['animation']['path']
            else:
                raise ValueError('Selected sequence has no animation reference: ' + c['selected_version'])
            cell['animation'] = animation(anim_path, cell['frames'])
            adjacent_animation = (ROOT / cell['frames'][0]['selected']['path']).parent / 'animation.png'
            if adjacent_animation.exists() and adjacent_animation != anim_path:
                cell['adjacent_selected_animation'] = animation(adjacent_animation, cell['frames'])
            cell['qa'] = qa['versions'].get(c['selected_version'], {}).get('directions', {}).get(c['direction'])
        cells.append(cell)
    result['labs']['pose'] = {'clips': cells}
    for lab in registry['labs']:
        if lab['id'] not in result['labs']:
            app = ROOT / lab['path']
            files = sorted(p for p in app.rglob('*') if p.is_file()
                           and not any(part in ('runtime', '__pycache__', 'devlogs') for part in p.parts))
            media = [record(p) for p in files if p.suffix.lower() in
                     ('.png', '.apng', '.jpg', '.jpeg', '.webp', '.gif', '.mp4', '.mov', '.webm')]
            result['labs'][lab['id']] = {'registry_status': lab['status'],
                                        'selected_clips': 0, 'media_files': media}
        record(ROOT / lab['entry'])
        if lab.get('publication_register'):
            ledger_path = ROOT / lab['publication_register']
            record(ledger_path)
            ledger = read(ledger_path)
            published = {}
            for event in ledger['events']:
                if event['reported_status'] == 'published':
                    for n in event['story_numbers']:
                        published.setdefault(n, set()).update(event.get('platforms') or [])
            series_path = ROOT / lab['series']
            record(series_path)
            result['labs'][lab['id']]['journals'] = {
                'total': len(read(series_path)['entries']), 'published': len(published),
                'platforms_by_number': {n: sorted(v) for n, v in published.items()}}
    for lab in ('layer', 'pose'):
        cells = result['labs'][lab]['clips']
        selected = [c for c in cells if c['selected_version']]
        result['labs'][lab]['counts'] = {
            'planned_clips': len(cells), 'selected_clips': len(selected),
            'without_selected_art': len(cells) - len(selected),
            'exposures': sum(len(c['frames']) for c in selected),
            'distinct_selected_pngs_per_clip_sum': sum(c['distinct_selected_pngs'] for c in selected),
            'by_action': dict(Counter(c['action'] for c in selected))}
    result['files'] = sorted(FILES.values(), key=lambda x: x['path'])
    result['collector_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result['issues'] = ISSUES
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({'files': len(FILES), 'issues': ISSUES,
                      'counts': {l: result['labs'][l]['counts'] for l in ('layer', 'pose')}},
                     ensure_ascii=False))


if __name__ == '__main__':
    main()
