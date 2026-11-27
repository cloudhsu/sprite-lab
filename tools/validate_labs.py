"""Read-only validation of multi-lab structure and completed legacy articles."""
from pathlib import Path
import argparse
import json


def validate(root):
    issues = []
    registry = json.loads((root / 'lab-registry.json').read_text(encoding='utf-8'))
    ids, prefixes = set(), set()
    for row in registry['labs']:
        if row['id'] in ids or row['series_prefix'] in prefixes:
            issues.append('Duplicate lab identity/prefix: ' + row['id'])
        ids.add(row['id'])
        prefixes.add(row['series_prefix'])
        for key in ['path', 'entry', 'devlogs', 'devlog_web', 'series']:
            path = (root / row[key]).resolve()
            if not path.is_relative_to(root) or not path.exists():
                issues.append('Missing or external ' + key + ': ' + row[key])
        series = json.loads((root / row['series']).read_text(encoding='utf-8'))
        if series['lab_id'] != row['id'] or series['theme'] != row['theme']:
            issues.append('Series/registry drift: ' + row['id'])
        if series['publication_dates_tracked'] or series['post_urls_tracked']:
            issues.append('Unexpected publication time/link tracking: ' + row['id'])
        for leaf in ['evidence/experiments', 'evidence/amendments', 'references', 'tools']:
            if not (root / row['path'] / leaf).is_dir():
                issues.append('Missing scaffold: ' + row['id'] + '/' + leaf)
        evolution = root / row['path'] / 'evolution.jsonl'
        for line in evolution.read_text(encoding='utf-8').splitlines():
            if line.strip():
                json.loads(line)
        if 'legacy_batch' in row:
            batch = root / row['legacy_batch']
            manifest = json.loads((batch / 'manifest.json').read_text(encoding='utf-8'))
            if manifest['topics'] != len(manifest['stories']):
                issues.append('Topic count drift')
            heading = '【' + row['theme'] + '】'
            for story in manifest['stories']:
                text = (batch / story['folder'] / '發文內容.txt').read_text(encoding='utf-8-sig')
                if not text.startswith(heading + '\n') or '1/3 ' + heading + '\n' not in text:
                    issues.append('Missing series heading: ' + str(story['number']))
                if len(list((batch / story['folder']).glob('*.png'))) != 6:
                    issues.append('Expected six cards: ' + str(story['number']))
            for line in (batch / 'SHA256SUMS').read_text(encoding='utf-8').splitlines():
                digest, name = line.split('  ', 1)
                import hashlib
                if hashlib.sha256((batch / name).read_bytes()).hexdigest() != digest:
                    issues.append('Checksum mismatch: ' + name)
    contract = json.loads((root / 'comparisons/CMP001/contract.json').read_text(encoding='utf-8'))
    expected = len(contract['groups']) * len(contract['directions']) * len(contract['frames']) * contract['repetitions']
    if expected != contract['planned_complete_candidates'] or contract['actual_image_calls'] != 0:
        issues.append('CMP001 initialization count drift')
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    issues = validate(args.root.resolve())
    print(json.dumps({'status': 'FAIL' if issues else 'PASS', 'issues': issues}, ensure_ascii=False))
    raise SystemExit(1 if issues else 0)


if __name__ == '__main__':
    main()
