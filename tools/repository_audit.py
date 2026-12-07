"""Read-only archive audit; optionally save a compact initial-import receipt.

Uses the standard library and Git. Does not generate images, rebuild evidence,
publish content, or modify frozen sources. The receipt excludes itself.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[1] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import re
import subprocess


ROOT = relocate(Path(__file__)).resolve().parents[1]
APP = ROOT / 'sprite-layer-lab'
DIARY = ROOT / next(row['devlogs'] for row in json.loads((ROOT / 'lab-registry.json').read_text(encoding='utf-8'))['labs'] if row['id'] == 'layer')


def git(*args: str) -> bytes:
    return subprocess.check_output(['git', *args], cwd=ROOT)


def paths(*args: str) -> list[str]:
    return sorted(set(p.decode('utf-8') for p in git(*args, '-z').split(b'\0') if p))


def audit(output: Path | None, verify_index: bool) -> dict:
    candidates = paths('ls-files', '--cached', '--others', '--exclude-standard')
    candidates = [p for p in candidates if output is None or (ROOT / p).resolve() != output]
    candidates = [p for p in candidates if (ROOT / p).is_file()]
    excluded = paths('ls-files', '--others', '--ignored', '--exclude-standard')
    hashes: dict[str, str] = {}
    blobs: dict[str, str] = {}
    contents = defaultdict(list)
    sizes: dict[str, int] = {}
    buckets = defaultdict(lambda: {'files': 0, 'bytes': 0})
    secret_findings = []
    secret_patterns = {
        'github_token': rb'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{50,})\b',
        'openai_key': rb'\bsk-(?:(?:proj|svcacct)-)?[A-Za-z0-9_-]{35,}',
        'private_key': rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
    }
    text_extensions = {'.json', '.jsonl', '.txt', '.md', '.py', '.js', '.mjs', '.html', '.yaml', '.yml', '.csv', '.ps1'}
    for name in candidates:
        file = ROOT / name
        if not file.is_file():
            continue  # A tracked path can be deleted during a staged migration.
        data = file.read_bytes()
        size = len(data)
        digest = hashlib.sha256(data).hexdigest()
        hashes[name] = digest
        blobs[name] = hashlib.sha1(b'blob ' + str(size).encode('ascii') + b'\0' + data).hexdigest()
        contents[digest].append(name)
        sizes[name] = size
        if name.startswith('sprite-layer-lab/evidence/experiments/'):
            bucket = '/'.join(name.split('/')[:4])
        elif name.startswith('sprite-layer-lab/evidence/'):
            bucket = '/'.join(name.split('/')[:3])
        else:
            bucket = name.split('/')[0]
        buckets[bucket]['files'] += 1
        buckets[bucket]['bytes'] += size
        if file.suffix.lower() in text_extensions:
            for kind, pattern in secret_patterns.items():
                if re.search(pattern, data):
                    secret_findings.append({'path': name, 'kind': kind})

    def checksum(file: Path) -> str | None:
        if not file.is_file():
            return None
        name = lab_relative(file, ROOT).as_posix()
        return hashes.get(name) or hashlib.sha256(file.read_bytes()).hexdigest()

    freezes = []
    for number in range(8, 17):
        base = relocate(APP / 'evidence' / 'experiments' / f'R{number:03}')
        inventory = base / 'checkpoints' / 'C001' / 'inventory.json'
        source = json.loads(inventory.read_text(encoding='utf-8-sig'))
        failures = []
        checked = 0
        for row in source['files']:
            file = base / row['path']
            checked += 1
            actual = checksum(file)
            if actual != row['sha256']:
                failures.append({'path': lab_relative(file, ROOT).as_posix(), 'expected': row['sha256'], 'actual': actual})
        snapshots = source.get('authority_and_view_snapshots', [])
        for row in snapshots:
            file = inventory.parent / row['snapshot']
            actual = checksum(file)
            if actual != row['sha256']:
                failures.append({'path': lab_relative(file, ROOT).as_posix(), 'expected': row['sha256'], 'actual': actual})
        freezes.append({'round': base.name, 'inventory': lab_relative(inventory, ROOT).as_posix(),
                        'source_files_checked': checked, 'authority_snapshots_checked': len(snapshots),
                        'status': 'PASS' if not failures else 'FAIL', 'failures': failures})

    diary_failures = []
    diary_entries = 0
    for line in (DIARY / 'SHA256SUMS').read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():
            continue
        expected, name = line.split('  ', 1)
        diary_entries += 1
        if checksum(DIARY / name) != expected:
            diary_failures.append(name)
    topic_folders = sorted(p for p in DIARY.iterdir() if p.is_dir())
    diary_counts = {'topics': len(topic_folders), 'texts': len(list(DIARY.glob('*/發文內容.txt'))),
                    'pngs': len(list(DIARY.glob('*/*.png'))), 'files': sum(p.is_file() for p in DIARY.rglob('*'))}
    expected_topics = len(json.loads((DIARY / 'series.json').read_text(encoding='utf-8'))['entries'])
    diary_ok = (all(diary_counts[key] == count for key, count in {'topics': expected_topics, 'texts': expected_topics, 'pngs': expected_topics * 6}.items())
                and diary_entries == diary_counts['files'] - 1 and not diary_failures)

    required = [lab_relative(p, ROOT).as_posix() for folder in [APP / 'evidence', DIARY]
                for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in {'.pyc', '.pyo'}]
    missing_from_scope = sorted(set(required) - set(candidates))
    staged = {'status': 'NOT_RUN'}
    if verify_index:
        if git('rev-parse', '--show-object-format').strip() != b'sha1':
            raise SystemExit('This byte-for-byte index audit currently requires a SHA-1 Git repository.')
        index = {}
        for row in git('ls-files', '--stage', '-z').split(b'\0'):
            if not row:
                continue
            meta, path = row.split(b'\t', 1)
            _, blob, stage = meta.split()
            if stage != b'0':
                raise SystemExit('Unmerged Git index: ' + path.decode('utf-8'))
            index[path.decode('utf-8')] = blob.decode('ascii')
        failures = [name for name, expected in blobs.items() if index.get(name) != expected]
        excluded_staged = sorted(set(index) & set(excluded))
        staged = {'status': 'PASS' if not failures and not excluded_staged else 'FAIL',
                  'checked_files': len(blobs), 'byte_mismatches_or_unstaged': failures,
                  'excluded_paths_staged': excluded_staged}

    duplicate_groups = [names for names in contents.values() if len(names) > 1]
    duplicate_bytes = sum(sizes[names[0]] * (len(names) - 1) for names in duplicate_groups)
    retained_bytes = sum(sizes.values())
    excluded_sizes = [((ROOT / name).stat().st_size, name) for name in excluded]
    problems = (secret_findings or missing_from_scope or not diary_ok
                or any(f['status'] != 'PASS' for f in freezes) or staged['status'] == 'FAIL')
    ledger = ''.join(name + '\0' + hashes[name] + '\n' for name in candidates)
    return {
        'id': 'SPRITE-LAB-INITIAL-GIT-IMPORT-20261126',
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'status': 'FAIL' if problems else 'PASS',
        'scope': 'Actual Git candidates, R008-R016 C001 frozen files/snapshots, diary SHA256SUMS; receipt excludes itself.',
        'not_claimed': ['art acceptance', 'new model evaluation', 'complete secret detection', 'remote upload verification'],
        'retained': {'files': len(candidates), 'logical_bytes': retained_bytes,
                     'unique_sha256_contents': len(contents), 'unique_content_bytes': retained_bytes - duplicate_bytes,
                     'identical_copy_bytes': duplicate_bytes, 'by_area': dict(sorted(buckets.items())),
                     'largest_files': [{'path': name, 'bytes': size} for name, size in sorted(sizes.items(), key=lambda x: x[1], reverse=True)[:8]],
                     'path_and_sha256_ledger_sha256': hashlib.sha256(ledger.encode('utf-8')).hexdigest()},
        'ignored': {'files': len(excluded), 'logical_bytes': sum(size for size, _ in excluded_sizes),
                    'categories': dict(Counter('browser_profile' if '/qa-profile/' in name else 'python_cache' if '__pycache__' in name or name.endswith(('.pyc', '.pyo')) else 'ephemeral_other' for _, name in excluded_sizes))},
        'required_evidence_missing_from_scope': missing_from_scope,
        'frozen_checkpoints': freezes,
        'diary': {**diary_counts, 'checksum_entries_checked': diary_entries, 'status': 'PASS' if diary_ok else 'FAIL', 'failures': diary_failures},
        'credential_pattern_scan': {'status': 'PASS' if not secret_findings else 'REVIEW',
                                    'patterns': list(secret_patterns), 'findings': secret_findings,
                                    'limitation': 'Limited known credential signatures; no claim of exhaustive secret detection.'},
        'git_index_bytes': staged,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Save a receipt within the repository; defaults to read-only stdout.')
    parser.add_argument('--verify-index', action='store_true', help='Compare every candidate with its actual staged Git blob.')
    args = parser.parse_args()
    output = relocate(args.output).resolve() if args.output else None
    if output and not lab_contains(output, ROOT):
        raise SystemExit('Receipt must stay inside the repository.')
    result = audit(output, args.verify_index)
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': result['status'], 'files': result['retained']['files'],
                      'logical_bytes': result['retained']['logical_bytes'], 'unique_content_bytes': result['retained']['unique_content_bytes'],
                      'identical_copy_bytes': result['retained']['identical_copy_bytes'], 'ignored': result['ignored'],
                      'frozen_checkpoints': [{k: f[k] for k in ['round', 'source_files_checked', 'authority_snapshots_checked', 'status']} for f in result['frozen_checkpoints']],
                      'diary': result['diary'], 'credential_pattern_scan': result['credential_pattern_scan'],
                      'missing_evidence': result['required_evidence_missing_from_scope'], 'git_index_bytes': result['git_index_bytes'],
                      'receipt': str(output) if output else None}, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result['status'] == 'PASS' else 1)


if __name__ == '__main__':
    main()
