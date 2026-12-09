"""Guarded single invocation of the unchanged imagegen skill CLI; no SDK runner."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

ATTEMPT = Path(__file__).resolve().parent
ROOT = ATTEMPT.parents[3]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def save(name, value):
    with (ATTEMPT / name).open('x', encoding='utf-8', newline='\n') as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write('\n')


def main():
    packet_file = ATTEMPT / 'packet.json'
    packet_bytes = packet_file.read_bytes()
    packet = json.loads(packet_bytes)
    review = json.loads((ATTEMPT / 'review.json').read_bytes())
    if review['status'] != 'APPROVED' or review['packet_sha256'] != sha(packet_bytes):
        raise ValueError('Exact packet approval required')
    for row in packet['bound_inputs']:
        if sha(Path(row['path']).read_bytes()) != row['sha256']:
            raise ValueError('Bound input changed: ' + row['path'])
    if packet['model'] != 'gpt-image-2.6-sunburst' or packet['cli_invocation_budget'] != 1:
        raise ValueError('Unexpected probe scope')
    output = Path(packet['output']).resolve()
    if output != ATTEMPT / 'raw.png' or output.exists():
        raise ValueError('Protected output must be this new raw.png')
    hold_path = ROOT / 'sprite-layer-lab/runtime/generation-hold.json'
    original_hold = hold_path.read_bytes()
    if sha(original_hold) != packet['parent_hold_sha256']:
        raise ValueError('Parent hold changed; obtain new review')
    planned = ('claim.json', 'lease.json', 'stdout.txt', 'stderr.txt', 'result.json')
    if any((ATTEMPT / name).exists() for name in planned):
        raise FileExistsError('Existing probe record; use a new reviewed attempt')
    save('claim.json', {'job_id': packet['job_id'], 'claimed_at_utc': now(),
                        'packet_sha256': sha(packet_bytes), 'executor': 'existing Luna session'})
    result = {'job_id': packet['job_id'], 'started_at_utc': now(),
              'requested_image_model': packet['model'], 'cli_invocations': 0,
              'returned_images': 0, 'provider_returned_model': 'UNKNOWN',
              'actual_cost_usd': None, 'usage_tokens': None,
              'api_request_id': 'UNKNOWN', 'http_attempts': 'UNKNOWN',
              'sdk_retry_policy': 'SDK default; no orchestrator retry',
              'owner_review': 'NOT_REVIEWED', 'status': 'NOT_STARTED'}
    secret = ''
    env = None
    leased_hold = None
    start = time.perf_counter()

    def redact(text):
        if secret:
            text = text.replace(secret, '[REDACTED]')
        return re.sub(r'sk-[A-Za-z0-9_.-]{8,}', '[REDACTED]', text)

    try:
        secret = Path(packet['credential_file']).read_text('utf-8-sig').strip()
        if secret.startswith('OPENAI_API_KEY='):
            secret = secret.split('=', 1)[1].strip().strip('\"\'')
        if not secret.startswith('sk-') or any(c.isspace() for c in secret):
            raise ValueError('Credential file is not a recognized single API key')
        hold = json.loads(original_hold)
        if not hold.get('active'):
            raise ValueError('Expected parent hold to remain active')
        hold.setdefault('allowed_trial_jobs', {})[packet['job_id']] = {
            'preflight': packet_file.relative_to(ROOT).as_posix(),
            'preflight_sha256': sha(packet_bytes),
            'scope': 'One non-character API access test; does not resume Layer production'}
        leased_hold = (json.dumps(hold, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
        hold_path.write_bytes(leased_hold)
        save('lease.json', {'active_remains_true': True, 'packet_sha256': sha(packet_bytes),
                            'before_sha256': sha(original_hold), 'leased_sha256': sha(leased_hold)})
        env = os.environ.copy()
        env['OPENAI_API_KEY'] = secret
        env.pop('OPENAI_BASE_URL', None)
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        result['cli_invocations'] = 1
        child = subprocess.run(packet['command'], cwd=ROOT, env=env, capture_output=True,
                               text=True, encoding='utf-8', errors='replace', timeout=300)
        stdout, stderr = redact(child.stdout), redact(child.stderr)
        with (ATTEMPT / 'stdout.txt').open('x', encoding='utf-8') as out:
            out.write(stdout)
        with (ATTEMPT / 'stderr.txt').open('x', encoding='utf-8') as out:
            out.write(stderr)
        result['exit_code'] = child.returncode
        match = re.search(r'Error code:\s*(\d{3})', stderr)
        result['http_error_status'] = int(match[1]) if match else None
        if child.returncode == 0 and output.is_file():
            from PIL import Image
            with Image.open(output) as image:
                image.load()
                result['output'] = {'path': output.relative_to(ROOT).as_posix(),
                                    'sha256': sha(output.read_bytes()), 'size': list(image.size),
                                    'format': image.format, 'mode': image.mode,
                                    'alpha_extrema': list(image.convert('RGBA').getchannel('A').getextrema())}
            result.update(returned_images=1, status='API_IMAGE_RETURNED' if result['output']['format'] == 'PNG'
                          else 'IMAGE_FORMAT_CHECK_FAILED')
        else:
            result['status'] = 'API_CALL_FAILED' if child.returncode else 'NO_IMAGE_RETURNED'
    except Exception as error:
        result.update(status='EXECUTION_ERROR', error=redact(str(error)))
    finally:
        if env is not None:
            env.pop('OPENAI_API_KEY', None)
        if leased_hold is not None:
            if hold_path.read_bytes() == leased_hold:
                hold_path.write_bytes(original_hold)
            else:
                result['hold_restore_error'] = 'Concurrent hold change; not overwritten'
        result['parent_hold_restored_exactly'] = hold_path.read_bytes() == original_hold
        result['elapsed_wall_seconds'] = round(time.perf_counter() - start, 3)
        result['completed_at_utc'] = now()
        save('result.json', result)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
