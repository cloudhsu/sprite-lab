"""Append this owner comparison event; never edit raw images or old receipts."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[4]
BASE = Path(__file__).resolve().parent
APP = ROOT / 'sprite-pixel-lab'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def row(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path)}


def put(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


target = APP / 'research/experiments/R013/processed/ACCEPTED-B02/final.png'
if sha(target) != '5bb42747e194e9301d0ad221a33edcec48c274342755f15630a0e484db296d9c':
    raise ValueError('The second comparison group, second BOX image changed')
samples = json.loads((APP / 'research/experiments/R013/analysis-index.json').read_bytes())['samples']
index_path = APP / 'research/reviews/index.json'
index = json.loads(index_path.read_bytes())
protected = {r['path']: r for r in json.loads((BASE.parent / 'OWNER-20261216-01/before.json').read_bytes())['protected_files']}
for name in ('R010', 'R011', 'R012', 'R013'):
    for path in (APP / 'research/experiments' / name).rglob('*'):
        if path.is_file():
            protected[row(path)['path']] = row(path)
for path in (APP / 'devlogs').glob('*/*'):
    if path.suffix in ('.txt', '.png'):
        protected[row(path)['path']] = row(path)
put(BASE / 'before.json', {'protected_files': list(protected.values()),
                         'mutable_projection_before': [row(index_path), row(APP / 'viewer/experiment-catalog.json'), row(ROOT / 'tools/build_pixel_experiment_catalog.py'), row(APP / 'viewer/review.js'), row(APP / 'STYLE_TARGET.md')]})
with (BASE / 'index-before.json.snapshot').open('xb') as stream:
    stream.write(index_path.read_bytes())
wording = ['這次第二組第二張感覺比較好', 'box的', '右圖應該是下圖??你網頁格式變成上下排版']
with (BASE / 'user-feedback.txt').open('x', encoding='utf-8', newline='\n') as stream:
    stream.write('\n'.join(wording) + '\n')
unreviewed = []
for sample in samples:
    for key in ('raw_path', 'BOX_path'):
        path = ROOT / sample[key]
        if path != target:
            unreviewed.append({**row(path), 'status': 'NOT_REVIEWED', 'label': '作者尚未驗收'})
decision = {
    'id': 'PIXEL-OWNER-20261216-02', 'date': '2026-12-16',
    'source': 'User conversation; BOX and stacked layout clarified explicitly',
    'source_report': row(BASE / 'user-feedback.txt'), 'original_user_wording': wording,
    'experiment_id': 'R013', 'variant_id': '2-BOX', 'stage': 'final',
    'display': {'layout': 'VERTICAL_USER_CONFIRMED', 'selected_panel_ordinal': 2,
                'selected_position': 'lower', 'zoom': 'UNKNOWN', 'background': 'UNKNOWN'},
    'preferred': [{'id': 'R013_ACCEPTED_B02_BOX', 'label': '第二組比較圖2（上下排版的下圖）／B02 BOX',
                   **row(target), 'acceptance': 'NOT_CONFIRMED',
                   'scope': '作者認為本次第二組第二張BOX比較好；沒有給具體部位原因，也沒有確認可接受。'}],
    'accepted': [], 'rejected': [], 'not_reviewed': unreviewed,
    'scope': 'Only the B02 BOX gets a relative preference. No raw verdict, other-output rejection, global winner, workflow approval, or comparison against the accepted baseline is inferred.',
    'new_image_calls': 0, 'historical_records_rewritten': False,
}
put(BASE / 'decision.json', decision)
put(BASE / 'statistics.json', {'new_owner_relative_preferences': 1, 'new_owner_acceptances': 0,
                              'new_owner_rejections': 0, 'newly_commented_BOX_assets': 1,
                              'R013_other_raw_and_BOX_assets_not_reviewed': 7,
                              'R013_acceptance_unconfirmed_assets': 8, 'new_image_calls': 0})
index['decisions'].append(row(BASE / 'decision.json'))
index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
amendment = APP / 'research/experiments/R013/amendments/OWNER-20261216-02.json'
put(amendment, {'type': 'OWNER_RELATIVE_PREFERENCE', 'decision': row(BASE / 'decision.json'),
                'historical_analysis_and_statistics': 'Preserved as the pre-owner-review snapshot',
                'current_statistics': row(BASE / 'statistics.json'),
                'summary': '第二組下圖B02 BOX較好；尚未確認接受，七個其他raw/BOX仍未驗收。'})
print(json.dumps({'status': 'RECORDED', 'target': row(target), 'protected_files': len(protected)}, ensure_ascii=False))
