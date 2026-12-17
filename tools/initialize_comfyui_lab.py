"""Initialize the new ComfyUI lab only; preserve all existing research and posts."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'sprite-comfyui-lab'
RECORD = LAB / 'research/initialization/COMFY-INIT-20261217'


def new_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2); stream.write('\n')


def main():
    registry_file = ROOT / 'lab-registry.json'
    registry = json.loads(registry_file.read_bytes())
    if any(x['id'] == 'comfyui' for x in registry['labs']):
        raise ValueError('Already registered; do not reinitialize')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    before = RECORD / 'before'
    before.mkdir(parents=True, exist_ok=False)
    rows = []
    for name in ('lab-registry.json', 'LAB_GOVERNANCE.md', 'README.md', '.gitignore', 'docs/ARCHITECTURE_AND_FILE_MAP.md'):
        data = subprocess.check_output(['git', 'show', head + ':' + name], cwd=ROOT)
        path = before / (name.replace('/', '__') + '.snapshot')
        path.write_bytes(data)
        rows.append({'source': name, 'source_commit': head, 'snapshot': path.relative_to(ROOT).as_posix(),
                     'sha256': hashlib.sha256(data).hexdigest()})
    new_json(RECORD / 'before.json', {'source_commit': head, 'files': rows})
    row = {'id': 'comfyui', 'path': 'sprite-comfyui-lab', 'series_prefix': 'U',
        'theme': '2D 精靈圖研究｜ComfyUI 工作流實驗', 'status': 'INITIALIZED_NOT_RUN',
        'purpose': 'ComfyUI節點工作流、模型與環境版本鎖定、參照控制、透明輸出與可重現的精靈圖製作',
        'entry': 'sprite-comfyui-lab/00_START_HERE.md', 'devlogs': 'sprite-comfyui-lab/devlogs',
        'devlog_web': 'sprite-comfyui-lab/devlogs/index.html', 'series': 'sprite-comfyui-lab/devlogs/series.json',
        'publication_register': 'sprite-comfyui-lab/research/publications/COMFYUI-SERIES/publication-status.json',
        'post_metadata_root': 'sprite-comfyui-lab/research/publications/COMFYUI-SERIES/posts',
        'article_layout': 'flat-post-files-v1', 'research_root': 'sprite-comfyui-lab/research'}
    if any(r['series_prefix'] == row['series_prefix'] for r in registry['labs']):
        raise ValueError('Series prefix already used')
    registry['labs'].append(row)
    registry_file.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    new_json(LAB / 'devlogs/series.json', {'schema_version': 2, 'lab_id': 'comfyui', 'theme': row['theme'],
        'prefix': 'U', 'publication_dates_tracked': False, 'post_urls_tracked': False,
        'layout': 'flat-post-files-v1', 'publication_authority': '../research/publications/COMFYUI-SERIES/publication-status.json',
        'batches': [], 'new_entries': [], 'entries': []})
    new_json(ROOT / row['publication_register'], {'id': 'COMFYUI-SERIES-PUBLICATION-REGISTER', 'version': 1,
        'authority': 'Owner-reported publication only; no posting dates or post URLs tracked.', 'events': []})
    for leaf, text in {
        'research/experiments': '每輪先凍結contract、實際環境snapshot、workflow UI與API JSON、模型／節點／輸入hash。原圖、失敗、檢查及結果留本輪；目前沒有執行過產圖。',
        'research/amendments': '後續更正引用原版本與hash，追加而不回寫凍結資料。',
        'research/publications/COMFYUI-SERIES/posts': 'U001起，形成新實測主題後才成稿；來源與審查在此，作者TXT與六PNG放devlogs同層。',
        'workflows': '專案維護的workflow範本／配方；UI圖與API prompt各自保存。每輪保存實際提交版本，不能只引用可變的此處檔名。',
        'references': '外部文件來源、硬體觀測及跨Lab輸入索引；以實際版本/hash引用，不搬移原研究。',
        'templates': '未填寫完整與經具名預審前，模板不是可執行產圖工單。',
    }.items():
        p = LAB / leaf / 'README.md'
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists(): p.write_text('# ' + leaf + '\n\n' + text + '\n', encoding='utf-8', newline='\n')
    source_records = []
    for name, status in [
        ('sprite-pixel-lab/research/experiments/R004/attempts/PIXEL-R004-PIXEL-B01/raw.png', 'ACCEPTED'),
        ('sprite-pixel-lab/research/experiments/R006/BOX/final.png', 'ACCEPTED'),
        ('sprite-pixel-lab/research/experiments/R013/attempts/PIXEL-R013-ACCEPTED-B02/raw.png', 'NOT_REVIEWED'),
        ('sprite-pixel-lab/research/experiments/R013/processed/ACCEPTED-B02/final.png', 'PREFERRED_NOT_ACCEPTED')]:
        source_records.append({'path': name, 'sha256': hashlib.sha256((ROOT / name).read_bytes()).hexdigest(),
                               'owner_scope': status, 'role': 'Potential reference/comparison only, not a new ComfyUI result'})
    new_json(LAB / 'references/source-index.json', {'source_commit': head, 'sources': source_records,
        'policy': 'Existing author judgment never propagates to new ComfyUI outputs'})
    with (LAB / 'evolution.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps({'event_id': 'U-EV-001', 'type': 'LAB_INITIALIZED', 'date': '2026-12-17',
            'recorded_at_utc': datetime.now(timezone.utc).isoformat(), 'new_image_calls': 0,
            'method_validation': 'NOT_RUN', 'software_download_record': 'research/initialization/COMFY-INIT-20261217/download.json'}, ensure_ascii=False) + '\n')
    print('Registered comfyui lab / U series; zero articles and zero generation calls.')


if __name__ == '__main__': main()
