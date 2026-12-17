"""Read-only validation of multi-lab structure and completed legacy articles."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[1] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import argparse
import json


def validate(root, lab_id=None):
    issues = []
    registry = json.loads((root / 'lab-registry.json').read_text(encoding='utf-8'))
    if lab_id and not any(row['id'] == lab_id for row in registry['labs']):
        return ['Unknown lab identity: ' + lab_id]
    ids, prefixes = set(), set()
    for row in registry['labs']:
        if row['id'] in ids or row['series_prefix'] in prefixes:
            issues.append('Duplicate lab identity/prefix: ' + row['id'])
        ids.add(row['id'])
        prefixes.add(row['series_prefix'])
        if lab_id and row['id'] != lab_id:
            continue
        for key in ['path', 'entry', 'devlogs', 'devlog_web', 'series']:
            path = relocate(root / row[key]).resolve()
            if not lab_contains(path, root) or not path.exists():
                issues.append('Missing or external ' + key + ': ' + row[key])
        series = json.loads((root / row['series']).read_text(encoding='utf-8'))
        if series['lab_id'] != row['id'] or series['theme'] != row['theme']:
            issues.append('Series/registry drift: ' + row['id'])
        if series['publication_dates_tracked'] or series['post_urls_tracked']:
            issues.append('Unexpected publication time/link tracking: ' + row['id'])
        evidence=(root/row['research_root']).resolve()
        if evidence!=root/row['path']/'research'or not evidence.is_dir():issues.append('Invalid per-Lab research: '+row['id'])
        if (root/row['path']/'evidence').exists():issues.append('Forbidden old evidence directory: '+row['id'])
        for leaf in ['references', 'tools']:
            if not (root / row['path'] / leaf).is_dir():
                issues.append('Missing scaffold: ' + row['id'] + '/' + leaf)
        for leaf in ['experiments','amendments']:
            if not(evidence/leaf).is_dir():issues.append('Missing research scaffold: '+row['id']+'/'+leaf)
        evolution = root / row['path'] / 'evolution.jsonl'
        if not evolution.is_file():
            issues.append('Missing evolution record: ' + row['id'])
        else:
            for line in evolution.read_text(encoding='utf-8').splitlines():
                if line.strip():
                    json.loads(line)
        if series.get('layout') == 'flat-post-files-v1':
            from devlog_series import sync
            try:
                sync(root, row['id'], check=True)
            except (ValueError, OSError, KeyError) as error:
                issues.append(str(error))
    if lab_id in (None, 'comparison'):
        contract = json.loads((root / 'comparisons/CMP001/contract.json').read_text(encoding='utf-8'))
        expected = len(contract['groups']) * len(contract['directions']) * len(contract['frames']) * contract['repetitions']
        if expected != contract['planned_complete_candidates'] or contract['actual_image_calls'] != 0:
            issues.append('CMP001 initialization count drift')
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=relocate(Path(__file__)).resolve().parents[1])
    parser.add_argument('--lab', help='Validate one registered lab; still detect registry identity/prefix collisions')
    args = parser.parse_args()
    issues = validate(relocate(args.root).resolve(), args.lab)
    print(json.dumps({'status': 'FAIL' if issues else 'PASS', 'scope': args.lab or 'all', 'issues': issues}, ensure_ascii=False))
    raise SystemExit(1 if issues else 0)


if __name__ == '__main__':
    main()
