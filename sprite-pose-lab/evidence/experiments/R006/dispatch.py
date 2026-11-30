"""Validate a reviewed pose-only allowance; claim one job exactly once.

This experiment-scoped guard never calls image_gen or edits the shared hold.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[3]
JOBS = {'NE': 'POSE-R006-NE-ATLAS-A01', 'E': 'POSE-R006-E-ATLAS-A01', 'S': 'POSE-R006-S-ATLAS-A01', 'SW': 'POSE-R006-SW-ATLAS-A01', 'W': 'POSE-R006-W-ATLAS-A01', 'NW': 'POSE-R006-NW-ATLAS-A01'}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def validate(arm, base=BASE, root=ROOT):
    if arm not in JOBS:
        raise ValueError('Unknown arm')
    proof_path = base / 'contracts/preflight-v1.json'
    proof = read(proof_path)
    if proof['status'] != 'MODEL_TRIAL_ALLOWED' or proof['budget'] != {'total_image_calls': 6, 'per_job': 1, 'automatic_retry': 0, 'repair_calls': 0}:
        raise ValueError('Preflight status or budget mismatch')
    for row in proof['bound_files']:
        target = (root / row['path']).resolve()
        if not target.is_relative_to(base.resolve()) or digest(target) != row['sha256']:
            raise ValueError('Bound file changed or escaped experiment: ' + row['path'])
    hold = read(root / 'sprite-layer-lab/runtime/generation-hold.json')
    job_id = JOBS[arm]
    allowance = hold['allowed_trial_jobs'].get(job_id)
    expected = {'preflight': '../sprite-pose-lab/' + proof_path.relative_to(base.parents[2]).as_posix(), 'preflight_sha256': digest(proof_path)}
    if not hold['active'] or allowance != expected:
        raise ValueError('Shared active hold lacks exact pose-only allowance')
    if job_id in hold.get('completed_trial_jobs', []) or job_id in hold.get('no_image_trial_jobs', []):
        raise ValueError('Job already closed')
    job = base / 'attempts' / job_id
    if any((job / name).exists() for name in ['call-start.json', 'raw.png', 'gui-result.json', 'error.json']):
        raise ValueError('Job already claimed or has output')
    packet = read(job / 'tool-packet.json')
    inputs = read(job / 'inputs.json')
    if packet['transparent_background'] is not True or len(packet['referenced_image_paths']) != 2:
        raise ValueError('Unexpected image packet')
    if packet['referenced_image_paths'] != [row['path'] for row in inputs['references']]:
        raise ValueError('Reference order changed')
    for row in inputs['references']:
        path = Path(row['path']).resolve()
        if not path.is_relative_to(base.resolve()) or digest(path) != row['sha256']:
            raise ValueError('Reference bytes or destination scope changed')
    if inputs['output_path'] != str(job / 'raw.png'):
        raise ValueError('Output destination changed')
    if (job/'prompt.txt').read_text(encoding='utf-8').rstrip('\n') != packet['prompt']:
        raise ValueError('Literal prompt changed')
    return packet, job


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--arm', required=True, choices=JOBS)
    parser.add_argument('--claim', action='store_true')
    args = parser.parse_args()
    packet, job = validate(args.arm)
    if args.claim:
        with (job / 'call-start.json').open('x', encoding='utf-8') as stream:
            json.dump({'job_id': JOBS[args.arm], 'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
                       'state': 'SINGLE_CALL_CLAIMED_NOT_PROOF_OF_IMAGE_RETURN', 'automatic_retry': False}, stream, indent=2)
    print(json.dumps(packet, ensure_ascii=False))


if __name__ == '__main__':
    main()
