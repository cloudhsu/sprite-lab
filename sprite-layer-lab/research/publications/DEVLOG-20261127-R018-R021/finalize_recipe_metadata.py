"""Phase-only metadata correction: preserve old copies, declare actual reads/hash.

Experimental constructors copied the R016 recipe before adding new layers;
their inherited final hash/scope/read-list must not describe new candidates.
No PNG or frozen experiment is written.
"""
from pathlib import Path
import hashlib
import json
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sys.path.insert(0, str(APP / 'tools'))
from export_locked_frame import compose_locked
import numpy as np
from PIL import Image

read = lambda p: json.loads(p.read_text(encoding='utf-8'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rel = lambda p: p.relative_to(APP).as_posix()


def main():
    receipt = BASE / 'recipe-metadata-correction.json'
    assert not receipt.exists(), 'Retain existing correction receipt'
    rows = []
    jobs = [(18, f'composites/R018-B/NW-{f}.png', f) for f in ['F04', 'F05', 'F06']]
    jobs += [(19, 'composites/X-intermediate.png', 'F05'), (19, 'composites/B-NW-F05.png', 'F05'),
             (20, 'composites/B-NW-F05.png', 'F05'), (21, 'composites/C-NW-F05.png', 'F05')]
    for number, name, frame in jobs:
        round_dir = APP / f'evidence/experiments/R{number:03}'
        assert not (round_dir / 'checkpoints/C001/inventory.json').exists()
        image = round_dir / name
        file = image.with_suffix('.json')
        original = read(file)
        replay, _ = compose_locked(original, APP)
        assert np.array_equal(np.array(replay), np.array(Image.open(image).convert('RGBA')))
        snapshot = round_dir / 'history' / (image.stem + '-before-metadata-correction.json')
        snapshot.parent.mkdir(exist_ok=True)
        assert not snapshot.exists()
        snapshot.write_bytes(file.read_bytes())
        baseline = APP / f'evidence/experiments/R016/composites/R016-NW-V004/NW-{frame}.png'
        variant = 'X' if image.stem == 'X-intermediate' else ('C' if number == 21 else 'B')
        fixed = {'schema': 'sprite-layer-trial-recipe-1', 'id': f'R{number:03}-{variant}-NW-{frame}',
            'version': f'R{number:03}-{variant}', 'direction': 'NW', 'frame': frame,
            'canvas': original['canvas'], 'pivot': original['pivot'], 'layers': original['layers'],
            'forbidden_guide_raster_sha256': original.get('forbidden_guide_raster_sha256', []),
            'final_sha256': sha(image), 'owner_acceptance': 'NOT_REVIEWED',
            'baseline': {'image': rel(baseline), 'sha256': sha(baseline),
                         'recipe': rel(baseline.with_suffix('.json')), 'recipe_sha256': sha(baseline.with_suffix('.json'))},
            'operation_contract': rel(round_dir / 'contracts/trial-v1.json'),
            'operation_contract_sha256': sha(round_dir / 'contracts/trial-v1.json'),
            'previous_recipe_retained': {'path': rel(snapshot), 'sha256': sha(snapshot),
                'reason': 'Copied R016 fields described baseline; inherited final hash/scope/read list was stale for this candidate'},
            'validation_report': rel(round_dir / ('checks/' + frame + '-report.json' if number == 18 else 'checks/report.json')),
            'world_displacement': 'RUNTIME_OWNED_NOT_BAKED', 'handedness': 'INHERITED_UNKNOWN_NOT_REEVALUATED'}
        if number in [20, 21]:
            fixed['material_mapping'] = rel(round_dir / ('checks/mapping.json' if number == 20 else 'checks/weighted-mapping.json'))
        replay, log = compose_locked(fixed, APP)
        assert np.array_equal(np.array(replay), np.array(Image.open(image).convert('RGBA')))
        fixed['actual_raster_reads'] = log['raster_reads']
        fixed['guide_raster_reads'] = log['guide_raster_reads']
        file.write_bytes((json.dumps(fixed, ensure_ascii=False, indent=2) + '\n').encode())
        rows.append({'recipe': rel(file), 'before_sha256': sha(snapshot), 'after_sha256': sha(file),
            'actual_output_sha256': sha(image), 'RGBA_changed': False, 'replay_difference': 0})
    receipt.write_bytes((json.dumps({'status': 'CORRECTED_BEFORE_FREEZE', 'files': rows,
        'no_PNG_changes': True, 'R000_R017_unchanged': True,
        'scope': 'Current derived metadata only; old recipe bytes retained, original contracts/results unchanged.'}, ensure_ascii=False, indent=2) + '\n').encode())
    print('Corrected seven recipe identities/output hashes/read evidence; zero PNG changes')


if __name__ == '__main__':
    main()
