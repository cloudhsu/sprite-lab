"""One-time review-UI migration/readback, preserving author and frozen data."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'sprite-pixel-lab'
UI = APP / 'research/ui/REVIEW-20261215'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def migrate():
    records = []
    for name in ['verify_web.mjs', 'verify_scope.mjs', 'verify_reference_trial.mjs', 'verify_delivery.mjs']:
        source = APP / 'tools' / name
        snapshot = UI / 'before' / (name + '.snapshot')
        original = source.read_bytes()
        with snapshot.open('xb') as stream:
            stream.write(original)
        source.write_text('// Current viewer QA. Historical one-shot audit retained at research/ui/REVIEW-20261215/before/\n'
                          '// Coverage is defined by verify_pixel_review; old full publication audits are not implied.\n'
                          "import './verify_pixel_review.mjs';\n", encoding='utf-8')
        records.append({'source': source.relative_to(ROOT).as_posix(), 'old_sha256': sha(snapshot), 'new_sha256': sha(source)})
    ref = APP / 'viewer/reference-trial.json'
    data = json.loads(ref.read_bytes())
    data['deprecated_projection'] = 'Current index uses experiment-catalog.json; retained for historical consumers.'
    data['decision_source'] = '../research/reviews/OWNER-20261215-02/decision.json'
    b = next(a for a in data['arms'] if a['id'] == 'B')
    b['owner_label'] = '作者接受B原圖與BOX成品；其他中間版未單獨驗收'
    b['raw_review_label'] = 'B原圖：作者接受；只限這張正面靜態圖'
    data['current_owner_review_summary'] = {'A': 'REJECTED', 'B_raw': 'ACCEPTED', 'R006_BOX_and_same_bytes_R005_BP1': 'ACCEPTED', 'other_stages': 'NOT_REVIEWED', 'other_directions': 'NOT_REVIEWED'}
    ref.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    front = APP / 'viewer/front-methods.json'
    data = json.loads(front.read_bytes())
    data['deprecated_projection'] = 'Current index uses experiment-catalog.json; retained for historical consumers.'
    data['decision_source'] = '../research/reviews/OWNER-20261215-02/decision.json'
    for method in data['methods']:
        method['owner_label'] = {'BOX': '作者接受這張BOX成品', 'NEAREST': '作者不接受此轉換結果', 'REDRAW': '作者不接受此空白重畫路線；停止延伸'}[method['id']]
    data['owner_scope'] = 'B原圖與精確BOX靜態圖獲接受；新生成與其他方向另驗收'
    front.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    put(UI / 'qa-migration.json', {'entrypoints': records, 'old_results_retained': True, 'current_QA': 'sprite-pixel-lab/tools/verify_pixel_review.mjs'})


def verify(output):
    before = json.loads((UI / 'before.json').read_bytes())
    for row in before['author_assets']:
        if sha(ROOT / row['path']) != row['sha256']:
            raise ValueError('Changed old author asset: ' + row['path'])
    hold = ROOT / 'sprite-layer-lab/runtime/generation-hold.json'
    expected = json.loads((APP / 'research/experiments/R004/checks/close.json').read_bytes())['baseline_sha256']
    if sha(hold) != expected:
        raise ValueError('Original active hold not restored')
    catalog = json.loads((APP / 'viewer/experiment-catalog.json').read_bytes())
    assets = {}
    for case in catalog['cases']:
        for group in [case['panels'], *[v['panels'] for v in case['choices']]]:
            for asset in group:
                path = (APP / 'viewer' / asset['path']).resolve()
                if not path.is_relative_to(APP) or sha(path) != asset['sha256']:
                    raise ValueError('Catalog source mismatch')
                assets[str(path)] = sha(path)
    post = APP / 'research/publications/PIXEL-SERIES/posts/X007/LAYOUT-A02'
    receipt = json.loads((post/'build-receipt.json').read_bytes())
    for row in receipt['artifacts']:
        if sha(ROOT/row['path']) != row['sha256']: raise ValueError('X007 author artifact changed')
    review = json.loads((post/'astra-review.json').read_bytes())
    if review['status'] != 'APPROVED_LOCAL_UNPUBLISHED_DRAFT': raise ValueError('Missing draft review')
    put(output, {'old_TXT_PNG_hashes_unchanged': len(before['author_assets']),
        'catalog_unique_assets_verified': len(assets), 'case_count': len(catalog['cases']),
        'original_active_hold_sha256': sha(hold), 'social_posting_performed': False,
        'owner_decision_sha256': sha(APP / 'research/reviews/OWNER-20261215-02/decision.json'),
        'X007_current_artifacts_verified':len(receipt['artifacts']), 'X007_review_sha256':sha(post/'astra-review.json')})
    print(json.dumps({'author_assets_unchanged': len(before['author_assets']), 'cases': len(catalog['cases']), 'hold_restored': True}))


def remote():
    local = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    remote = subprocess.check_output(['git', 'ls-remote', 'origin', 'refs/heads/main'], cwd=ROOT, text=True).split()[0]
    if local != remote:
        raise ValueError('Remote main differs')
    paths = ['sprite-pixel-lab/viewer/index.html', 'sprite-pixel-lab/viewer/review.js',
             'sprite-pixel-lab/viewer/experiment-catalog.json',
             'sprite-pixel-lab/research/reviews/OWNER-20261215-02/decision.json',
             'sprite-pixel-lab/research/ui/REVIEW-20261215/astra-A05.json',
             'sprite-pixel-lab/research/publications/PIXEL-SERIES/posts/X007/LAYOUT-A02/astra-review.json']
    paths += [p.relative_to(ROOT).as_posix() for p in (APP/'devlogs').glob('X007_*/*') if p.suffix in ['.txt','.png']]
    r8 = APP / 'research/experiments/R008'
    paths += [p.relative_to(ROOT).as_posix() for p in r8.glob('attempts/*/raw.png')]
    paths += [p.relative_to(ROOT).as_posix() for p in r8.glob('attempts/*/gui-result.json')]
    for path in paths:
        if subprocess.check_output(['git', 'show', 'origin/main:' + path], cwd=ROOT) != (ROOT / path).read_bytes():
            raise ValueError('Remote content differs: ' + path)
    print(json.dumps({'remote_main': remote, 'remote_files_byte_verified': len(paths)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['migrate', 'verify', 'remote'])
    parser.add_argument('--output',type=Path,default=UI/'checks/final-readback.json')
    args=parser.parse_args()
    {'migrate': migrate, 'verify': lambda:verify(args.output), 'remote': remote}[args.command]()
