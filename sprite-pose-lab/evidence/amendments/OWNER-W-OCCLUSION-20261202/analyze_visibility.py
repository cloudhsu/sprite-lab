"""Scoped numerical diagnosis; reuses retained renderer, never edits image assets."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys
from datetime import datetime, timezone

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SOURCES = {}


def read_bytes(path):
    path = path.resolve()
    data = path.read_bytes()
    SOURCES[path.relative_to(ROOT).as_posix()] = {
        'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)
    }
    return data


def read_json(path):
    return json.loads(read_bytes(path).decode('utf-8-sig'))


def run():
    destination = HERE / 'model-visibility.json'
    if destination.exists():
        raise FileExistsError('Keep previous receipt; use a separately reviewed revision')
    read_json(HERE / 'contract.json')
    read_bytes(Path(__file__))
    raw = ROOT / 'sprite-pose-lab/evidence/experiments/R006/attempts/POSE-R006-W-ATLAS-A01/raw.png'
    raw_sha = hashlib.sha256(read_bytes(raw)).hexdigest()
    gui = read_json(raw.with_name('gui-result.json'))
    assert raw_sha in json.dumps(gui), 'Raw not bound to exact GUI SHA'
    read_bytes(raw.with_name('prompt.txt'))
    read_json(raw.with_name('tool-packet.json'))
    read_json(raw.with_name('inputs.json'))
    read_bytes(ROOT / 'sprite-pose-lab/evidence/experiments/R006/guides/W-action-atlas.png')
    producer = ROOT / 'sprite-pose-lab/evidence/experiments/R006/inputs/generator.py.snapshot'
    text = read_bytes(producer).decode('utf-8-sig')
    assert "draw.line([q(a),q(b)]" in text and "('guard','tip')" in text
    catalog = read_json(ROOT / 'sprite-pose-lab/viewer/catalog.json')
    for version in ('ATLAS-V001', 'ATLAS-V002'):
        seq = next(s for s in catalog['sequences'] if s['id'] == version)
        assert seq['directions']['W']['atlas_sha256'] == raw_sha
    baseline = ROOT / 'sprite-layer-lab/evidence/experiments/R015'
    camera = read_json(baseline / 'model/camera.json')
    renderer_path = ROOT / 'sprite-layer-lab/evidence/experiments/R004/pose3d_renderer.py'
    read_bytes(renderer_path)
    spec = importlib.util.spec_from_file_location('retained_pose_renderer', renderer_path)
    renderer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(renderer)
    results = []
    for frame in ('F01', 'F02', 'F03', 'F05', 'F07', 'F08'):
        # The actual R006 input mapping reused F01 for its F08 guide.
        source_frame = 'F01' if frame == 'F08' else frame
        guide = baseline / f'guides/W/{source_frame}'
        inp = ROOT / f'sprite-pose-lab/evidence/experiments/R006/inputs/W/{frame}'
        assert read_bytes(inp.with_name(frame + '-volume.png')) == read_bytes(guide / 'color-shading.png')
        assert read_bytes(inp.with_name(frame + '-joints.json')) == read_bytes(guide / 'landmarks.json')
        parts = read_json(baseline / f'model/shared/{source_frame}-mesh.json')['parts']
        names = {part['id']: part['name'] for part in parts}
        path = guide / 'depth-ids.npz'
        read_bytes(path)
        with np.load(path) as saved:
            projector = lambda v: renderer.camera_project(v, camera['views']['W'], camera['pitch_degrees'])
            _, bz, bi = renderer.render_triangles(parts, projector, 512, camera['scale_px_per_unit'], camera['origin'], 'BODY')
            _, az, ai = renderer.render_triangles(parts, projector, 512, camera['scale_px_per_unit'], camera['origin'], 'RIGHT_ARM_SWORD')
            front = (ai > 0) & (bi > 0) & (az > bz + 1e-8)
            assert np.array_equal(bi, saved['body_ids']) and np.array_equal(ai, saved['right_ids'])
            assert np.array_equal(front, saved['front'])
            assert np.array_equal(bz.astype('float32'), saved['body_depth'])
            assert np.array_equal(az.astype('float32'), saved['right_depth'])
        isolated = ai > 0
        hidden = isolated & (bi > 0) & ~front
        visible = isolated & ~hidden
        rows = []
        for part_id in np.unique(ai):
            if not part_id:
                continue
            mask = ai == part_id
            occluders, counts = np.unique(bi[mask & hidden], return_counts=True)
            rows.append({'id': int(part_id), 'name': names[int(part_id)],
                         'isolated_pixels': int(mask.sum()),
                         'hidden_pixels': int((mask & hidden).sum()),
                         'visible_pixels': int((mask & visible).sum()),
                         'occluders': [{'id': int(i), 'name': names[int(i)], 'pixels': int(c)}
                                       for i, c in zip(occluders, counts)]})
        results.append({'frame': frame, 'source_phase': source_frame,
                        'replayed_depth_ids_and_front_exact': True,
                        'isolated_pixels': int(isolated.sum()), 'hidden_pixels': int(hidden.sum()),
                        'visible_pixels': int(visible.sum()),
                        'hidden_fraction': float(hidden.sum() / isolated.sum()), 'parts': rows})
    result = {'id': 'POSE-W-VISIBILITY-DIAGNOSIS-20261202-A01',
              'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
              'status': 'SOURCE_AND_GEOMETRY_REPLAY_VERIFIED_NOT_ART_PASS',
              'camera': {'type': camera['type'], 'yaw': camera['views']['W'], 'pitch': camera['pitch_degrees'],
                         'depth_convention': 'Larger camera-z wins, from retained renderer'},
              'raw_sha256': raw_sha, 'actual_image_calls': 0,
              'denominator': '512x512 isolated right-group visible-surface raster, before BODY occlusion; not final sprite pixels, length or surface area',
              'guide_conflict': 'Producer overlays complete right chain and blade lines after color volume, with no depth mask for these lines',
              'causal_attribution': 'UNTESTED_HYPOTHESIS', 'owner_acceptance': 'NO_NEW_ACCEPTANCE',
              'frames': results, 'sources': SOURCES}
    with destination.open('x', encoding='utf-8') as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({'status': result['status'], 'frames': len(results), 'sources': len(SOURCES), 'image_calls': 0}))


if __name__ == '__main__':
    run()
