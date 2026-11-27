"""Project the owner's publication register into readable diary metadata.

No publishing, external requests, text edits, image generation or image edits.
Run from any directory. A package rebuild calls sync before its ZIP checksums.
"""
from pathlib import Path
import csv
import hashlib
import io
import json
import re

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
OUT = (APP / (BASE / 'output-path.txt').read_text(encoding='utf-8').strip()).resolve()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write(path, text, encoding='utf-8'):
    # Do not truncate an existing register/projection before the replacement exists.
    pending = path.with_name(path.name + '.publication-pending')
    pending.write_text(text, encoding=encoding, newline='')
    pending.replace(path)


def save(path, data):
    write(path, json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def sync():
    ledger_file = BASE / 'publication-status.json'
    if not ledger_file.exists():
        return
    ledger = read(ledger_file)
    registry = read(APP.parent / 'lab-registry.json')
    lab = next(row for row in registry['labs'] if row['id'] == 'layer')
    theme = lab['theme']
    baseline = BASE / 'authored-text-baseline.json'
    if not baseline.exists():
        original = read(BASE / 'final-output-hashes.json')
        save(baseline, {'purpose': 'Build guard for owner-edited TXT until changes are adopted in the authoring source; status sync must not reset this baseline.',
                        'files': [row for row in original['files'] if row['path'].endswith('/發文內容.txt')]})
    states = {}
    for event in ledger['events']:
        assert event['reported_status'] == 'published'
        assert event['evidence_type'] == 'OWNER_REPORTED'
        assert event['verbatim_statements'] and event['recorded_at_utc']
        for number in event['story_numbers']:
            states[number] = event
    data = read(BASE / 'stories.json')
    assert set(states) <= {s['number'] for s in data['stories']}
    published = len(states)
    draft = len(data['stories']) - published
    platform_names = {'facebook': 'Facebook', 'threads': 'Threads'}

    def platforms(event):
        return '、'.join(platform_names.get(p, p) for p in event.get('platforms') or [])

    def apply(story):
        event = states.get(story['number'])
        story['status'] = 'published' if event else 'draft'
        story['lab_id'] = lab['id']
        story['series_theme'] = theme
        if 'release_state' in story:
            story['release_state'] = 'OWNER_REPORTED_PUBLISHED' if event else 'NOT_PUBLISHED'
        if event:
            story['publication_evidence'] = event['id']
            story['published_platforms'] = event.get('platforms') or []
            story['local_format_revision'] = 'FMT-001'
            story['online_revision_sync'] = 'NOT_PERFORMED'

    # Public TXT may contain owner edits made after the initial generation.
    # Read it for copy/display; never rewrite it during a status update.
    for story in data['stories']:
        text = (OUT / story['folder'] / '發文內容.txt').read_text(encoding='utf-8-sig')
        separator = '═'*22 + '\nThreads：主文與依序回覆\n' + '═'*22
        facebook, thread_text = text.split(separator, 1)
        threads = [part.strip() for part in re.split(r'(?m)(?=^[123]/3 )', thread_text) if part.strip()]
        assert len(threads) == 3 and all(t.startswith(f'{i}/3 ') for i, t in enumerate(threads, 1)), story['number']
        story.update(facebook=facebook.strip(), threads=threads)
        story['counts'] = {'facebook_characters': len(story['facebook']), 'threads_characters': [len(t) for t in threads]}
    copies = {s['number']: s for s in data['stories']}

    for story in data['stories']:
        apply(story)
    data['status'] = 'PARTIALLY_PUBLISHED_PACKAGE' if published else 'UNPUBLISHED_DRAFT_PACKAGE'
    data['publication_register'] = 'publication-status.json'
    data['lab_id'] = lab['id']
    data['series_theme'] = theme
    save(BASE / 'stories.json', data)

    manifest = read(OUT / 'manifest.json')
    manifest.update(status=data['status'], published_topics=published, draft_topics=draft,
                    publication_record='發布紀錄.md', publication_basis='OWNER_REPORTED')
    for story in manifest['stories']:
        apply(story)
        story['counts'] = copies[story['number']]['counts']
        for ref in story.get('images', []):
            file = OUT / ref['file']
            if file.is_file():
                ref['sha256'] = hashlib.sha256(file.read_bytes()).hexdigest()
    manifest['lab_id'] = lab['id']
    manifest['series_theme'] = theme
    save(OUT / 'manifest.json', manifest)

    index = OUT / 'index.html'
    text = index.read_text(encoding='utf-8')
    start = text.index('const stories=') + len('const stories=')
    end = text.index(';\nconst e=', start)
    payload = json.loads(text[start:end])
    for story in payload:
        apply(story)
        for key in ['facebook', 'threads', 'counts']:
            story[key] = copies[story['number']][key]
    text = text[:start] + json.dumps(payload, ensure_ascii=False) + text[end:]
    text = text.replace('<h1>AI精靈圖實驗日誌</h1>', '<h1>' + theme + '</h1>')
    text = re.sub(r'全為草稿，由你選擇何時貼出。|已發布\d+篇・草稿\d+篇（依使用者確認）。',
                  f'已發布{published}篇・草稿{draft}篇（依使用者確認）。', text)
    text = text.replace('草稿／6張圖', "${s.status==='published'?'已發布（使用者確認）':'草稿'}／6張圖")
    text = text.replace("${s.status==='published'?'已發布（使用者確認）':'草稿'}／6張圖",
                        "${s.status==='published'?'已發布（'+(s.published_platforms||[]).map(p=>({facebook:'Facebook',threads:'Threads'}[p]||p)).join('、')+'）':'草稿'}／6張圖")
    text = text.replace("${s.status==='published'?'已發布（'+(s.published_platforms||[]).map(p=>({facebook:'Facebook',threads:'Threads'}[p]||p)).join('、')+'）':'草稿'}／6張圖",
                        "${s.status==='published'?'已發布（'+((s.published_platforms||[]).map(p=>({facebook:'Facebook',threads:'Threads'}[p]||p)).join('、')||'使用者確認')+'）':'草稿'}／6張圖")
    if 'href="發布紀錄.md"' not in text:
        text = text.replace('<main id="topics">', '<p class="summary" style="max-width:1152px;margin:auto;padding:0 24px"><a href="發布紀錄.md" target="_blank">查看發布紀錄</a></p><main id="topics">')
    write(index, text)

    public_csv = OUT / '主題目錄.csv'
    rows = [row for row in csv.reader(io.StringIO(public_csv.read_text(encoding='utf-8-sig'))) if row]
    for row in rows[1:]:
        event = states.get(int(row[0]))
        row[3] = '已發布（'+(platforms(event) or '使用者確認')+'）' if event else '草稿'
        counts = copies[int(row[0])]['counts']
        row[5:9] = [str(counts['facebook_characters']), *map(str, counts['threads_characters'])]
    buffer = io.StringIO(newline='')
    csv.writer(buffer).writerows(rows)
    write(public_csv, buffer.getvalue(), 'utf-8-sig')

    series_csv = BASE / 'series-index.csv'
    rows = list(csv.DictReader(io.StringIO(series_csv.read_text(encoding='utf-8-sig'))))
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=list(rows[0]))
    writer.writeheader()
    for row in rows:
        event = states.get(int(row['number']))
        row['status'] = 'published' if event else 'draft'
        row['reason'] = ('Owner confirmation ' + event['id'] + '; ' + ('published on ' + ', '.join(event['platforms']) if event.get('platforms') else 'platforms not specified')
                         + '; publication dates and links are not tracked by owner preference'
                         if event else 'Owner selects and publishes;independent editorial review pending')
        writer.writerow(row)
    write(series_csv, buffer.getvalue(), 'utf-8-sig')

    usage = OUT / '使用方式.txt'
    text = usage.read_text(encoding='utf-8-sig')
    text = re.sub(r'5\. [^\n]+', f'5. 已發布{published}篇、草稿{draft}篇；各篇發布平台詳見發布紀錄.md，依使用者偏好不記錄發布時間及貼文連結。', text)
    write(usage, text, 'utf-8-sig')

    lines = ['# ' + theme + '：發布紀錄', '', f'依使用者確認：**已發布 {published} 篇，草稿 {draft} 篇。**', '',
             '本機全部文稿與封面已採統一系列格式；既有線上貼文未由此工具更新，發布進度與本機素材修訂分開記錄。', '',
             '平台以逐篇紀錄為準；未明說的欄位留待確認。依使用者偏好，這份紀錄只管理主題、發布狀態與平台，不記錄發布時間或貼文連結。', '',
             '| 編號 | 主題 | 狀態 | 已發布平台 | 依據 |', '| --- | --- | --- | --- | --- |']
    for story in data['stories']:
        event = states.get(story['number'])
        lines.append(f"| {story['number']:02} | {story['title']} | {'已發布' if event else '草稿'} | {(platforms(event) or '待確認') if event else '—'} | {event['id'] if event else '未標記發布'} |")
    for event in ledger['events']:
        lines += ['', '## ' + event['id'], '', '來源：本次對話中的使用者確認。', '']
        for statement in event['verbatim_statements']:
            lines += ['> ' + statement, '']
    lines += ['發布原始紀錄由專案內 `evidence/publications/DEVLOG-20261126/publication-status.json` 維護；本文件、目錄與網頁是閱讀用投影。Git 提交、素材重建與獨立編輯審查都不替代使用者的發布確認。', '']
    write(OUT / '發布紀錄.md', '\n'.join(lines))

    files = sorted(p for p in OUT.rglob('*') if p.is_file() and p.name != 'SHA256SUMS')
    digests = [(p, hashlib.sha256(p.read_bytes()).hexdigest()) for p in files]
    write(OUT / 'SHA256SUMS', ''.join(sha + '  ' + p.relative_to(OUT).as_posix() + '\n' for p, sha in digests))
    files.append(OUT / 'SHA256SUMS')
    save(BASE / 'final-output-hashes.json', {'files': [{'path': p.relative_to(OUT).as_posix(),
         'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'bytes': p.stat().st_size} for p in sorted(files)]})
    print(json.dumps({'publication_register': 'publication-status.json', 'published': published, 'draft': draft,
                      'published_platforms': {n: event.get('platforms') for n, event in states.items()},
                      'publication_dates_and_links': 'NOT_TRACKED_BY_OWNER_PREFERENCE', 'post_text_or_images_edited': False}))


if __name__ == '__main__':
    sync()
