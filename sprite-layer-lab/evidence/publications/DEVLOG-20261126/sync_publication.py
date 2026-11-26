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

    def apply(story):
        event = states.get(story['number'])
        story['status'] = 'published' if event else 'draft'
        if 'release_state' in story:
            story['release_state'] = 'OWNER_REPORTED_PUBLISHED' if event else 'NOT_PUBLISHED'
        if event:
            story['publication_evidence'] = event['id']

    for story in data['stories']:
        apply(story)
    data['status'] = 'PARTIALLY_PUBLISHED_PACKAGE' if published else 'UNPUBLISHED_DRAFT_PACKAGE'
    data['publication_register'] = 'publication-status.json'
    save(BASE / 'stories.json', data)

    manifest = read(OUT / 'manifest.json')
    manifest.update(status=data['status'], published_topics=published, draft_topics=draft,
                    publication_record='發布紀錄.md', publication_basis='OWNER_REPORTED')
    for story in manifest['stories']:
        apply(story)
    save(OUT / 'manifest.json', manifest)

    index = OUT / 'index.html'
    text = index.read_text(encoding='utf-8')
    start = text.index('const stories=') + len('const stories=')
    end = text.index(';\nconst e=', start)
    payload = json.loads(text[start:end])
    for story in payload:
        apply(story)
    text = text[:start] + json.dumps(payload, ensure_ascii=False) + text[end:]
    text = re.sub(r'全為草稿，由你選擇何時貼出。|已發布\d+篇・草稿\d+篇（依使用者確認）。',
                  f'已發布{published}篇・草稿{draft}篇（依使用者確認）。', text)
    text = text.replace('草稿／6張圖', "${s.status==='published'?'已發布（使用者確認）':'草稿'}／6張圖")
    if 'href="發布紀錄.md"' not in text:
        text = text.replace('<main id="topics">', '<p class="summary" style="max-width:1152px;margin:auto;padding:0 24px"><a href="發布紀錄.md" target="_blank">查看發布紀錄</a></p><main id="topics">')
    write(index, text)

    public_csv = OUT / '主題目錄.csv'
    rows = [row for row in csv.reader(io.StringIO(public_csv.read_text(encoding='utf-8-sig'))) if row]
    for row in rows[1:]:
        row[3] = '已發布（使用者確認）' if int(row[0]) in states else '草稿'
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
        row['reason'] = ('Owner confirmation ' + event['id'] + '; actual dates/platforms/URLs not recorded'
                         if event else 'Owner selects and publishes;independent editorial review pending')
        writer.writerow(row)
    write(series_csv, buffer.getvalue(), 'utf-8-sig')

    usage = OUT / '使用方式.txt'
    text = usage.read_text(encoding='utf-8-sig')
    text = re.sub(r'5\. [^\n]+', f'5. 已發布{published}篇、草稿{draft}篇（依使用者確認）；詳見發布紀錄.md，平台及實際發文時間尚未提供。', text)
    write(usage, text, 'utf-8-sig')

    lines = ['# 日誌發布紀錄', '', f'依使用者確認：**已發布 {published} 篇，草稿 {draft} 篇。**', '',
             '以下時間是收到確認後的紀錄時間，不是推定的發文時間。平台、貼文連結、實際發文時間及最終採用內容尚未提供；未假設 Facebook 與 Threads 兩邊都已發布。', '',
             '| 編號 | 主題 | 狀態 | 依據 |', '| --- | --- | --- | --- |']
    for story in data['stories']:
        event = states.get(story['number'])
        lines.append(f"| {story['number']:02} | {story['title']} | {'已發布' if event else '草稿'} | {event['id'] if event else '未標記發布'} |")
    for event in ledger['events']:
        lines += ['', '## ' + event['id'], '', '來源：本次對話中的使用者確認。紀錄時間（台北）：' + event['recorded_at_taipei'], '']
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
                      'actual_platforms_dates_urls': 'NOT_PROVIDED', 'post_text_or_images_edited': False}))


if __name__ == '__main__':
    sync()
