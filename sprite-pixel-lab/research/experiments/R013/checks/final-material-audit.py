"""One-time delivery inventory; no model calls or research-artifact mutations."""
from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).with_suffix('.json')


def read(relative):
    return json.loads((ROOT / relative).read_text(encoding='utf-8'))


def verify(rows):
    for row in rows:
        path = (ROOT / row['path']).resolve()
        if not path.is_relative_to(ROOT):
            raise ValueError('Source escapes workspace: ' + row['path'])
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != row['sha256']:
            raise ValueError('Hash mismatch: ' + row['path'])
    return len(rows)


protected = read('sprite-pixel-lab/research/reviews/OWNER-20261216-01/before.json')['protected_files']
protected_count = verify(protected)
candidate_counts = {}
for round_id in ('R011', 'R012', 'R013'):
    candidate = read(f'sprite-pixel-lab/research/experiments/{round_id}/candidate-v2.json' if round_id != 'R011' else f'sprite-pixel-lab/research/experiments/{round_id}/candidate.json')
    candidate_counts[round_id] = verify(candidate['bound_files'])

reviews = {}
for relative in (
    'sprite-pixel-lab/research/publications/PIXEL-SERIES/posts/X008/DIAGNOSIS-A01/astra-review.json',
    'sprite-pixel-lab/research/publications/PIXEL-SERIES/posts/X009/REFERENCE-A03/astra-review.json',
    'sprite-pixel-lab/research/ui/REVIEW-20261216/astra-final.json',
):
    review = read(relative)
    counts = {}
    for field in ('bound_files', 'artifact_hashes', 'research_sources_verified', 'verified_card_inputs'):
        if field in review:
            counts[field] = verify(review[field])
    reviews[relative] = {'status': review['status'], 'verified_hash_counts': counts}

index = read('sprite-pixel-lab/research/experiments/R013/analysis-index.json')
sample_receipts = []
for sample in index['samples']:
    verify([{'path': sample['raw_path'], 'sha256': sample['raw_sha256']},
            {'path': sample['BOX_path'], 'sha256': sample['BOX_sha256']}])
    if sample['owner_review']['status'] != 'NOT_REVIEWED':
        raise ValueError('New sample inherited art acceptance')
    sample_receipts.append({'sample_id': sample['sample_id'], 'raw_sha256': sample['raw_sha256'],
                            'BOX_sha256': sample['BOX_sha256'], 'image_tool_elapsed_ms': sample['image_tool_elapsed_ms']})

catalog = read('sprite-pixel-lab/viewer/experiment-catalog.json')
catalog_hash_rows = []
for case in catalog['cases']:
    groups = [case.get('panels', [])] + [choice.get('panels', []) for choice in case.get('choices', [])]
    for panels in groups:
        for panel in panels:
            if panel.get('sha256'):
                path = (ROOT / 'sprite-pixel-lab/viewer' / panel['path']).resolve()
                catalog_hash_rows.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': panel['sha256']})
verify(catalog_hash_rows)
stats = read('sprite-pixel-lab/research/experiments/R013/statistics.json')
if sum(s['image_tool_elapsed_ms'] for s in index['samples']) != stats['combined_image_tool_elapsed_ms']:
    raise ValueError('Image wait-time denominator mismatch')
if len(index['samples']) != 4 or stats['R013_new_image_calls'] != 3:
    raise ValueError('Unexpected sample/call count')

result = {
    'status': 'PASS', 'at_utc': datetime.now(timezone.utc).isoformat(),
    'scope': 'Delivery integrity only; does not evaluate artistic quality or publish posts',
    'protected_old_files_unchanged': protected_count,
    'frozen_candidate_hashes_verified': candidate_counts,
    'review_bindings': reviews,
    'catalog_panel_hashes_verified': len(catalog_hash_rows),
    'raw_and_BOX_samples_verified': sample_receipts,
    'phase_image_calls': {'R010': 0, 'R011': 0, 'R012': 1, 'R013': 3},
    'image_tool_elapsed_ms': stats['combined_image_tool_elapsed_ms'],
    'new_image_retries': 0,
    'new_owner_reviewed_assets': 0,
    'api_status': 'USER_REPORTED_EXHAUSTED_NOT_PROBED',
    'generation_route': 'Existing Luna session and built-in imagegen skill',
    'provider_returned_model': 'UNKNOWN', 'seed': 'UNKNOWN',
}
with OUT.open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(result, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({'status': result['status'], 'protected_files': protected_count,
                  'candidate_files': candidate_counts, 'panel_hashes': len(catalog_hash_rows)}, ensure_ascii=False))
