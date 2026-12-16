"""Delivery audit and aggregate for the frozen seven-round front workflow sweep."""
from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'sprite-pixel-lab'
BASE = APP / 'research/plans/FRONT-SWEEP-20261216'


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(rows):
    for row in rows:
        path = Path(row['path'])
        if not path.is_absolute(): path = ROOT / path
        if sha(path) != row['sha256']:
            raise ValueError('Changed source: ' + str(path))
    return len(rows)


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


protected_count = verify(read(BASE / 'before.json')['protected_files'])
local = []
generated = []
inputs_verified = {}
final_paths = []
review_paths = []
for number in range(14, 21):
    rid = f'R{number:03}'
    exp = APP / 'research/experiments' / rid
    stats = read(exp / 'statistics.json')
    if number <= 18:
        inputs_verified[rid] = verify(read(exp / 'inputs.json')['files'])
        local.append({'round': rid, **{k: stats[k] for k in ('historical_replay_outputs', 'new_postprocess_candidate_outputs', 'total_final_outputs', 'mechanical_pngs_checked', 'mechanical_pngs_passed', 'shared_checker_invocations', 'shared_checker_flagged_invocations', 'shared_checker_error_invocations', 'shared_file_mode_inspections', 'local_elapsed_seconds')}})
        for item in stats['rows']:
            verify([{'path': item['final_path'], 'sha256': item['final_sha256']}])
            final_paths.append(item['final_path'])
    else:
        inputs_verified[rid] = verify(read(exp / 'candidate-v2.json')['bound_files'])
        generated.append({'round': rid, **stats})
        for item in read(exp / 'analysis-index.json')['samples']:
            verify([item['raw'], item['final'], item['call_receipt'], item['prompt'], item['processing_receipt']])
            final_paths.append(item['final']['path'])
        closed = read(exp / 'checks/close.json')
        if closed['restored_hold_sha256'] != '99aae1619e001495ff7d6d204f25042dda88fa82d7124b4a6d4f84f093211ef0':
            raise ValueError('Unexpected restored hold')
    review_path = exp / 'reviews/astra-results.json'
    if not review_path.exists(): raise ValueError('Missing original Astra result review')
    review_paths.append({'path': review_path.relative_to(ROOT).as_posix(), 'sha256': sha(review_path)})

drafts = []
for number in range(10, 15):
    metadata = read(APP / f'research/publications/PIXEL-SERIES/posts/X{number:03}/post.json')
    post = (ROOT / metadata['source_record']).parent
    story = read(post / 'story.json')
    receipt = read(post / 'build-receipt.json')
    verify(story['sources'])
    verify(receipt['artifacts'])
    review_path = post / 'astra-review.json'
    review = read(review_path)
    if review['status'] != 'APPROVED_LOCAL_UNPUBLISHED_DRAFT':
        raise ValueError('Draft review pending: ' + str(post))
    drafts.append({'post_id': story['post_id'], 'story_sha256': sha(post / 'story.json'),
                   'review_path': review_path.relative_to(ROOT).as_posix(), 'review_sha256': sha(review_path),
                   'artifact_count': len(receipt['artifacts']), 'owner_review': 'NOT_REVIEWED', 'published_platforms': []})

hold = ROOT / 'sprite-layer-lab/runtime/generation-hold.json'
if sha(hold) != '99aae1619e001495ff7d6d204f25042dda88fa82d7124b4a6d4f84f093211ef0':
    raise ValueError('Original hold not restored')
catalog = read(APP / 'viewer/experiment-catalog.json')
for case in catalog['cases']:
    for panels in [case['panels']] + [c['panels'] for c in case['choices']]:
        for asset in panels:
            path = (APP / 'viewer' / asset['path']).resolve()
            verify([{'path': str(path), 'sha256': asset['sha256']}])
            if case['id'] in {f'R{n:03}' for n in range(14, 21)} and asset['owner_status'] != 'NOT_REVIEWED':
                raise ValueError('A sweep output inherited art acceptance')

summary = {
    'status': 'COMPLETED_ART_OWNER_REVIEW_PENDING', 'at_utc': datetime.now(timezone.utc).isoformat(),
    'completed_rounds': [f'R{n:03}' for n in range(14, 21)],
    'protected_old_files_unchanged': protected_count, 'frozen_input_hash_counts_verified': inputs_verified,
    'new_image_calls': sum(s['new_image_calls'] for s in generated), 'new_raw_candidates': sum(s['new_image_calls'] for s in generated),
    'new_image_tool_elapsed_ms': sum(s['new_image_tool_elapsed_ms'] for s in generated),
    'image_retries': 0, 'API_or_key_access': False, 'backing_image_model': 'UNKNOWN', 'seed': 'UNKNOWN',
    'local_postprocess_rounds': local, 'generation_rounds': generated,
    'local_final_files': sum(s['total_final_outputs'] for s in local),
    'local_replays': sum(s['historical_replay_outputs'] for s in local),
    'local_new_postprocess_candidates': sum(s['new_postprocess_candidate_outputs'] for s in local),
    'generation_BOX_files_including_two_reused_controls': 8,
    'all_final_files': len(final_paths), 'distinct_final_SHA256s': len({sha(ROOT / p) for p in final_paths}),
    'mechanical_checked_file_denominator': sum(s['mechanical_pngs_checked'] for s in local) + sum(s['mechanical_outputs_checked'] for s in generated),
    'mechanical_passed_files': sum(s['mechanical_pngs_passed'] for s in local) + sum(s['mechanical_outputs_passed'] for s in generated),
    'shared_checker_invocations': sum(s['shared_checker_invocations'] for s in local + generated),
    'shared_file_mode_inspections': sum(s['shared_file_mode_inspections'] for s in local) + sum(read(APP / 'research/experiments' / s['round'] / 'checks/shared-qc.json')['file_mode_inspections'] for s in generated),
    'shared_flagged_invocations': sum(s['shared_checker_flagged_invocations'] for s in local) + sum(s['shared_checker_flags'] for s in generated),
    'shared_checker_errors': sum(s['shared_checker_error_invocations'] for s in local) + sum(s['shared_checker_errors'] for s in generated),
    'native_request_raws_exact_128x128': generated[-1]['new_raws_exact_native_128x128'],
    'native_request_denominator': generated[-1]['native_size_denominator'],
    'native_request_dimensions': [s['raw_dimensions'] for s in read(APP / 'research/experiments/R020/analysis-index.json')['samples'] if not s['borrowed_control']],
    'new_owner_acceptances': 0, 'new_owner_reviews': 0,
    'original_Astra_result_reviews': review_paths, 'new_drafts': drafts,
    'draft_review_is_not_author_acceptance': True, 'original_hold_restored_sha256': sha(hold),
    'limits': ['Front stills only', 'Geometry and alpha/palette checks are not art acceptance',
               'Two native-size requests do not establish all-model capability',
               'Local context presentation factors are bundled', 'Full phase planning/review wall time UNKNOWN'],
}
if summary['new_image_calls'] != 6 or summary['all_final_files'] != 50:
    raise ValueError('Wrong output denominator')
put(BASE / 'summary.json', summary)
put(BASE / 'checks/final-integrity.json', {'status': 'PASS', 'summary_sha256': sha(BASE / 'summary.json'),
    'protected_files': protected_count, 'input_hash_counts': inputs_verified, 'final_files': len(final_paths),
    'new_drafts_verified': len(drafts), 'owner_acceptance': 'NOT_REVIEWED', 'hold_restored': True})
print(json.dumps({'status': 'PASS', 'rounds': 7, 'image_calls': 6, 'new_image_tool_elapsed_ms': summary['new_image_tool_elapsed_ms'],
                  'final_files': len(final_paths), 'distinct_final_SHA256s': summary['distinct_final_SHA256s'], 'drafts': len(drafts)}))
