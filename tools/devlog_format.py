"""Normalize authorized series headers without changing post bodies or tags."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[1] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import argparse
from datetime import datetime, timezone
import hashlib
import json

ROOT = relocate(Path(__file__)).resolve().parents[1]


def normalize_text(raw: bytes, theme: str) -> bytes:
    bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    text = raw[len(bom):].decode('utf-8')
    newline = '\r\n' if '\r\n' in text else '\n'
    heading = '【' + theme + '】'
    if not text.startswith(heading + newline):
        text = heading + newline + newline + text
    marker = '1/3 '
    if marker + heading + newline not in text:
        if text.count(marker) != 1:
            raise ValueError('Expected one Threads main post marker')
        text = text.replace(marker, marker + heading + newline + newline, 1)
    return bom + text.encode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lab', default='layer')
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    registry = json.loads((ROOT / 'lab-registry.json').read_text(encoding='utf-8'))
    lab = next(row for row in registry['labs'] if row['id'] == args.lab)
    batch = ROOT / lab['devlogs']
    changes = []
    for file in sorted(batch.glob(lab['series_prefix'] + '???_*/發文內容.txt')):
        before = file.read_bytes()
        after = normalize_text(before, lab['theme'])
        if before != after:
            changes.append((file, before, after))
    receipt = ROOT / 'docs/migrations/MLAB-002/text-format.json'
    if args.apply and changes:
        if receipt.exists():
            raise SystemExit('Existing receipt retained; use a new revision for further copy changes.')
        rows = []
        for file, before, after in changes:
            file.write_bytes(after)
            rows.append({'path': lab_relative(file, ROOT).as_posix(),
                         'before_sha256': hashlib.sha256(before).hexdigest(),
                         'after_sha256': hashlib.sha256(after).hexdigest()})
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text(json.dumps({'id': 'MLAB-001-TEXT-FORMAT', 'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
             'lab_id': args.lab, 'theme': lab['theme'], 'scope': 'Current registered series posts; bodies and hashtags preserved',
             'body_and_hashtags': 'PRESERVED; only Facebook and Threads-main headings added',
             'online_posts_modified': False, 'files': rows}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'apply': args.apply, 'changed_posts': len(changes), 'theme': lab['theme']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
