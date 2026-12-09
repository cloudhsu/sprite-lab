"""Preflight every registered author TXT; change only two exact title lines."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

from devlog_headings import number_post_headings

ROOT = Path(__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def migrate(apply=False, receipt=None):
    registry = json.loads((ROOT / 'lab-registry.json').read_bytes())
    changes, images = [], []
    for lab in registry['labs']:
        series = json.loads((ROOT / lab['series']).read_bytes())
        for entry in series.get('entries', []):
            folder = ROOT / lab['devlogs'] / entry['path']
            file = folder / '發文內容.txt'
            before = file.read_bytes()
            number = int(entry['post_id'][1:])
            after = number_post_headings(before, lab['theme'], number)
            changes.append((file, before, after, lab['id'], entry['post_id']))
            images.extend((p, sha(p.read_bytes())) for p in folder.glob('*.png'))
    # All inputs and both exact matches have passed before the first mutation.
    if apply:
        if receipt is None or receipt.exists():
            raise ValueError('Use a new receipt destination')
        for file, before, _, _, _ in changes:
            if file.read_bytes() != before:
                raise ValueError('Author TXT changed after preflight: ' + str(file))
        for file, before, after, _, _ in changes:
            if before != after:
                file.write_bytes(after)
        if any(sha(p.read_bytes()) != expected for p, expected in images):
            raise ValueError('An image changed during heading migration')
        report = {'id': 'DEVLOG-NUMBERED-HEADINGS-20261209',
                  'observed_at_utc': datetime.now(timezone.utc).isoformat(),
                  'base_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  'authorization': 'User: 幫我在文章標題也加上該文章的編號 【2D 精靈圖研究｜分圖層生成實驗-11】 像這樣',
                  'scope': 'Facebook heading and Threads main heading only; all other bytes preserved',
                  'online_posts_modified': False, 'unchanged_png_count': len(images),
                  'unchanged_png_manifest_sha256': sha('\n'.join(
                      p.relative_to(ROOT).as_posix() + ' ' + h for p, h in
                      sorted(images, key=lambda row: row[0].relative_to(ROOT).as_posix())).encode()),
                  'files': [{'path': p.relative_to(ROOT).as_posix(), 'lab': lab, 'post_id': post,
                             'before_sha256': sha(before), 'after_sha256': sha(after)}
                            for p, before, after, lab, post in changes]}
        receipt.parent.mkdir(parents=True, exist_ok=True)
        with receipt.open('x', encoding='utf-8', newline='\n') as out:
            json.dump(report, out, ensure_ascii=False, indent=2)
            out.write('\n')
    return {'posts_checked': len(changes), 'changed': sum(b != a for _, b, a, _, _ in changes),
            'pngs_checked': len(images), 'apply': apply}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--receipt', type=Path)
    args = parser.parse_args()
    print(json.dumps(migrate(args.apply, args.receipt), ensure_ascii=False))
