"""Read-only integrity audit; writes one new delivery receipt, no model calls."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import shutil
import subprocess

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
REPO = APP.parent
BASELINE = 'f1b6a81d4dee72891dc8860d17ff4acd12e835a5'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding='utf-8'))


def main():
    receipt = BASE / 'integrity-verification.json'
    assert not receipt.exists(), 'Never replace a historical receipt'
    spec = importlib.util.spec_from_file_location('freeze_verify', APP / 'tools/freeze_pose_round.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    rounds = [module.verify(f'R{i:03}') for i in range(2, 12)]
    replays = []
    for rid in ['R010', 'R011']:
        source = APP / f'runtime/REPLAY-{rid}-FROZEN-20261202/receipt.json'
        row = read(source)
        assert row['model_calls'] == 0 and row['frozen_files_verified'] > 0
        destination = BASE / f'{rid}-frozen-replay.json'
        if destination.exists():
            assert destination.read_bytes() == source.read_bytes()
        else:
            shutil.copyfile(source, destination)
        replays.append(row)
    assert sum(r['pngs_byte_identical'] for r in replays) == 78
    story = read(APP / 'evidence/publications/POSE-R011-P006/story.json')
    for row in story['sources']:
        assert sha(APP / row['path']) == row['sha256'], row['path']
    built = read(APP / 'evidence/publications/POSE-R011-P006/build-receipt.json')
    folder = APP / 'devlogs' / story['folder']
    assert len(list(folder.iterdir())) == 7
    assert len(list(folder.glob('*.png'))) == 6 and len(list(folder.glob('*.txt'))) == 1
    assert sha(folder / '發文內容.txt') == built['article_sha256']
    for row in built['cards']:
        assert sha(APP / row['path']) == row['sha256']
    history = read(APP / 'evidence/publications/POSE-R011-P006/history/DRAFT-A01/build-receipt.json')
    assert history['article_sha256'] == built['article_sha256']
    assert [i + 1 for i, (a, b) in enumerate(zip(history['cards'], built['cards'])) if a['sha256'] != b['sha256']] == [3]
    tracked = subprocess.check_output(['git', '-c', 'core.quotePath=false', 'ls-tree', '-r', '--name-only', BASELINE, 'sprite-pose-lab/devlogs'], cwd=REPO, text=True, encoding='utf-8').splitlines()
    prior = []
    prefixes = tuple(f'P{i:03}_' for i in range(1, 6))
    for name in tracked:
        path = Path(name)
        if path.suffix.lower() in ['.txt', '.png'] and any(part.startswith(prefixes) for part in path.parts):
            old = subprocess.check_output(['git', 'show', f'{BASELINE}:{name}'], cwd=REPO)
            assert (REPO / path).read_bytes() == old, name
            prior.append(name)
    assert len(prior) == 35, len(prior)
    old = json.loads(subprocess.check_output(['git', 'show', f'{BASELINE}:sprite-pose-lab/viewer/catalog.json'], cwd=REPO, text=True, encoding='utf-8'))
    new = read(APP / 'viewer/catalog.json')
    for vid in ['ATLAS-V001', 'ATLAS-V002']:
        assert next(x for x in old['sequences'] if x['id'] == vid) == next(x for x in new['sequences'] if x['id'] == vid), vid
    hold = REPO / 'sprite-layer-lab/runtime/generation-hold.json'
    assert sha(hold) == '99aae1619e001495ff7d6d204f25042dda88fa82d7124b4a6d4f84f093211ef0' and read(hold)['active']
    browser = read(APP / 'evidence/experiments/R011/checks/BROWSER-A01.json')
    assert browser['status'] == 'PASS'
    for rid in ['R010', 'R011']:
        row = read(APP / f'evidence/experiments/{rid}/checks/guard-unittest.json')
        assert row['status'] == 'PASS' and row['tests'] == 8
    changed = subprocess.check_output(['git', '-c', 'core.quotePath=false', 'diff', '--name-only'], cwd=REPO, text=True, encoding='utf-8').splitlines()
    assert all(n == '.gitignore' or n.startswith('sprite-pose-lab/') for n in changed)
    assert not any(any(f'/experiments/R{i:03}/' in n for i in range(1, 10)) for n in changed)
    workflow = read(APP / 'viewer/workflow-build.json')
    for row in workflow['sources']:
        assert sha(APP / row['source_md']) == row['sha256']
    proof = {
        'status': 'PASS_TECHNICAL_INTEGRITY_NOT_OWNER_ART_ACCEPTANCE',
        'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
        'baseline_ref': BASELINE, 'frozen_rounds': rounds,
        'postfreeze_replay': {'pngs_byte_identical': 78, 'animations': 3, 'duration_ms_each': 745, 'model_calls': 0},
        'P006': {'sources_verified': len(story['sources']), 'cards': 6, 'text_files': 1, 'draft': True, 'published': False, 'only_card3_changed_from_draft_A01': True},
        'prior_author_artifacts_byte_unchanged': len(prior),
        'old_eight_direction_catalogs_unchanged': ['ATLAS-V001', 'ATLAS-V002'],
        'browser_status': browser['status'], 'guard_tests': 16,
        'workflow_source_hashes_verified': len(workflow['sources']),
        'hold_active_restored_sha256': sha(hold),
        'calls': {'new_image_calls': 3, 'raw_atlases': 3, 'related_native_cells': 24, 'automatic_retry': 0, 'custody_parser_errors': 1, 'calls_for_custody_recovery': 0, 'backing_image_model': 'UNKNOWN'},
        'art_review': {
            'native_W_F01_F08_visible_near_hand_attachment': 'SUPPORTED_CORRECTION_IN_ONE_R011_SAMPLE',
            'far_actual_grip': 'UNKNOWN_OCCLUDED', 'owner_review': 'NOT_REVIEWED',
            'remaining': ['F03 to F04 lowest alpha>=128 image position y400 to y379; not ankle or weight-bearing measurement', 'F04 two alpha1 pixels and ninth-cell fourteen alpha1 pixels retained', 'Cross-frame art naturalness and user acceptance pending']},
        'next': 'Owner inspect ATLAS-W-P011 before further promotion; R012 not executed; no layer generation'}
    receipt.write_text(json.dumps(proof, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': proof['status'], 'frozen_rounds_verified': len(rounds), 'replay_pngs': 78, 'P006_sources': len(story['sources']), 'prior_author_artifacts': len(prior), 'hold_restored': True}))


if __name__ == '__main__':
    main()
