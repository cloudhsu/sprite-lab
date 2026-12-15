"""Build the series reader from owner TXT, flat PNGs and optional agent drafts.

No article or image bytes are written. --check verifies projections without writes.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[1] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from devlog_headings import series_heading
import argparse
import csv
import hashlib
import html
import io
import json
import re

ROOT = relocate(Path(__file__)).resolve().parents[1]
LABELS = ['主題封面', '當時問題', '對照觀察', '處理流程', '結果與限制', '這次心得']
PUBLICATION_PLATFORMS = [('facebook', 'Facebook'), ('instagram', 'Instagram'), ('threads', 'Threads')]
INSTAGRAM_SEPARATOR = '═' * 22 + '\nInstagram：貼文文案\n' + '═' * 22
AGENT_DRAFT_LABELS = {
    'threads-rewrite': 'Threads 改寫草稿',
    'instagram-copy': 'Instagram 文案草稿',
    'dynamic-reel-caption': '動態／Reel 文案草稿',
    'group-post-draft': '社團貼文草稿',
}
AGENT_DRAFT_NAME = re.compile(
    r'(?P<kind>' + '|'.join(AGENT_DRAFT_LABELS) + r')-[0-9]{8}\.md\Z')


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def contained(base, relative):
    if relocate(Path(relative)).is_absolute():
        raise ValueError('Expected relative path: ' + relative)
    target = relocate(base / relative).resolve()
    if not lab_contains(target, relocate(base).resolve()) or target == relocate(base).resolve():
        raise ValueError('External path: ' + relative)
    return target


def split_instagram(raw):
    text = raw.decode('utf-8-sig').replace('\r\n', '\n')
    if text.count(INSTAGRAM_SEPARATOR) > 1:
        raise ValueError('Expected at most one Instagram separator')
    if INSTAGRAM_SEPARATOR not in text:
        return text, None
    text, instagram = text.split(INSTAGRAM_SEPARATOR)
    if not instagram.strip():
        raise ValueError('Expected non-empty Instagram copy')
    return text, instagram.strip()


def parse_instagram_copy(raw):
    return split_instagram(raw)[1]


def parse_copy(raw):
    text, _ = split_instagram(raw)
    separator = '═' * 22 + '\nThreads：主文與依序回覆\n' + '═' * 22
    if text.count(separator) != 1:
        raise ValueError('Expected one Facebook/Threads separator')
    facebook, rest = text.split(separator)
    threads = [part.strip() for part in re.split(r'(?m)(?=^[123]/3 )', rest) if part.strip()]
    if len(threads) != 3 or any(not t.startswith(f'{i}/3 ') for i, t in enumerate(threads, 1)):
        raise ValueError('Expected three ordered Threads parts')
    return facebook.strip(), threads


def collect(root, lab_id='layer'):
    root = relocate(root).resolve()
    registry = read(root / 'lab-registry.json')
    lab = next(row for row in registry['labs'] if row['id'] == lab_id)
    logs = contained(root, lab['devlogs'])
    app = contained(root, lab['path'])
    series = read(contained(root, lab['series']))
    if series.get('layout') != 'flat-post-files-v1':
        raise ValueError('Series has not adopted the flat article layout')
    if series['theme'] != lab['theme'] or series['lab_id'] != lab_id:
        raise ValueError('Series/registry identity drift')
    ledger = read(contained(root, lab['publication_register']))
    states = {}
    for event in ledger['events']:
        status = event['reported_status']
        if status not in ('published', 'unpublished') or event['evidence_type'] != 'OWNER_REPORTED':
            raise ValueError('Unsupported publication evidence')
        platforms = event.get('platforms')
        if platforms is not None and (not isinstance(platforms, list) or
                any(not isinstance(p, str) or not p for p in platforms)):
            raise ValueError('Publication platforms must be a list of names or null')
        platforms = set(platforms or [])
        reset_all = event.get('reset_all_platforms') is True
        if reset_all and (status != 'unpublished' or
                not {p for p, _ in PUBLICATION_PLATFORMS}.issubset(platforms)):
            raise ValueError('Full publication reset must explicitly unpublish all three platforms')
        if status == 'unpublished' and not platforms:
            raise ValueError('Unpublished evidence needs explicit platforms')
        for n in event['story_numbers']:
            previous = states.get(n, {})
            active = set(previous.get('platforms') or [])
            inactive = set(previous.get('unpublished_platforms') or [])
            unconfirmed = previous.get('platforms_unconfirmed', False)
            if status == 'published':
                active.update(platforms)
                inactive.difference_update(platforms)
                if not platforms:
                    inactive.clear()
                # A later named-platform confirmation resolves an earlier
                # generic "published" report for this story. It does not
                # unpublish any confirmed platform.
                if platforms:
                    unconfirmed = False
                elif not active:
                    unconfirmed = True
            elif reset_all:
                active.clear()
                inactive.clear()
                unconfirmed = False
            else:
                active.difference_update(platforms)
                inactive.update(platforms)
            states[n] = {'id': event['id'], 'platforms': sorted(active),
                         'unpublished_platforms': sorted(inactive),
                         'platforms_unconfirmed': unconfirmed,
                         'is_published': bool(active) or unconfirmed}
    stories, metadata, seen, folders = [], {}, set(), set()
    metadata_root = contained(root, lab['post_metadata_root'])
    for entry in series['entries']:
        post_id = entry['post_id']
        if post_id in seen or not re.fullmatch(re.escape(lab['series_prefix']) + r'\d{3}', post_id):
            raise ValueError('Invalid or duplicate post ID: ' + post_id)
        seen.add(post_id)
        folder = contained(logs, entry['path'])
        if folder.parent != logs or not folder.name.startswith(post_id + '_') or folder in folders:
            raise ValueError('Invalid or duplicate post folder')
        folders.add(folder)
        meta_file = contained(root, entry['metadata'])
        if meta_file != metadata_root / post_id / 'post.json':
            raise ValueError('Metadata must be in the private series directory')
        story = read(meta_file)
        if story['post_id'] != post_id or story['number'] != int(post_id[1:]):
            raise ValueError('Metadata identity drift: ' + post_id)
        if contained(app, story['folder']) != folder:
            raise ValueError('Metadata folder drift: ' + post_id)
        names = {'發文內容.txt'} | {f'{i:02}_{label}.png' for i, label in enumerate(LABELS, 1)}
        files = list(folder.iterdir())
        if not names.issubset({p.name for p in files}) or any(not p.is_file() or p.is_symlink() for p in files):
            raise ValueError('Each article needs one TXT and six PNGs; only named Markdown agent drafts are optional: ' + post_id)
        agent_drafts = []
        for file in sorted(files, key=lambda p: p.name):
            if file.name in names:
                continue
            match = AGENT_DRAFT_NAME.fullmatch(file.name)
            if file.name == 'publishing-agent.md':
                label = '代發代理說明'
            elif match:
                label = AGENT_DRAFT_LABELS[match['kind']]
            else:
                raise ValueError('Unknown article file: ' + post_id + '/' + file.name)
            agent_drafts.append({'file': file.name, 'label': label, 'sha256': digest(file)})
        raw = (folder / '發文內容.txt').read_bytes()
        facebook, threads = parse_copy(raw)
        instagram = parse_instagram_copy(raw)
        heading = series_heading(lab['theme'], story['number'])
        thread_heading_ok = threads[0].startswith('1/3 ' + heading + '\n')
        if story.get('threads_copy_format') == 'muse-three-part-v1':
            # New owner-selected format keeps the hook first and series ID last.
            thread_heading_ok = threads[0].endswith(heading + ' · 1/3')
        if not facebook.startswith(heading + '\n') or not thread_heading_ok:
            raise ValueError('Missing numbered series theme: ' + post_id)
        event = states.get(story['number'])
        story.update(facebook=facebook, threads=threads, series_theme=lab['theme'], heading=heading,
                     status='published' if event and event['is_published'] else 'draft',
                     published_platforms=(event.get('platforms') or []) if event else [],
                     publication_evidence=event['id'] if event else None,
                     counts={'facebook_characters': len(facebook), 'threads_characters': [len(t) for t in threads]},
                     images=[{'file': f'{i:02}_{label}.png', 'label': label,
                              'sha256': digest(folder / f'{i:02}_{label}.png')} for i, label in enumerate(LABELS, 1)],
                     rebuild_command='python tools/devlog_series.py --lab ' + lab_id)
        if event and event['platforms_unconfirmed']:
            story['publication_platforms_unconfirmed'] = True
        else:
            story.pop('publication_platforms_unconfirmed', None)
        if event and event['platforms_unconfirmed'] and event['unpublished_platforms']:
            story['publication_unpublished_platforms'] = event['unpublished_platforms']
        else:
            story.pop('publication_unpublished_platforms', None)
        if instagram is not None:
            story['instagram'] = instagram
            story['counts']['instagram_characters'] = len(instagram)
        else:
            story.pop('instagram', None)
        if agent_drafts:
            story['agent_drafts'] = agent_drafts
        else:
            story.pop('agent_drafts', None)
        metadata[meta_file] = story.copy()
        # Public reader is a view; source paths and review/manufacturing records
        # belong only in the private metadata tree.
        public = {key: story[key] for key in ['post_id', 'number', 'title', 'heading', 'facebook', 'threads',
                  'status', 'published_platforms', 'publication_evidence', 'images']}
        if instagram is not None:
            public['instagram'] = instagram
        if story.get('publication_platforms_unconfirmed'):
            public['publication_platforms_unconfirmed'] = True
        if story.get('publication_unpublished_platforms'):
            public['publication_unpublished_platforms'] = story['publication_unpublished_platforms']
        stories.append({**public, 'folder': entry['path'], 'agent_drafts': agent_drafts})
    if set(states) - {s['number'] for s in stories}:
        raise ValueError('Publication refers to a missing post')
    if {relocate(p).resolve() for p in logs.iterdir() if p.is_dir()} != folders:
        raise ValueError('Unregistered article directory')
    if any(p != logs / 'index.html' for p in logs.rglob('*.html')):
        raise ValueError('Exactly one public reader is required')
    return lab, logs, series, sorted(stories, key=lambda s: s['number']), metadata


def platform_check(story, platform):
    if story['status'] != 'published':
        return '-'
    if platform in story['published_platforms']:
        return '✓'
    if platform in story.get('publication_unpublished_platforms', []):
        return '-'
    if story.get('publication_platforms_unconfirmed') or not story['published_platforms']:
        return '?'
    return '-'


def publication_note(story):
    notes = []
    if story.get('publication_platforms_unconfirmed') or (
            story['status'] == 'published' and not story['published_platforms']):
        notes.append('平台未確認')
    other = sorted(set(story['published_platforms']) - {p for p, _ in PUBLICATION_PLATFORMS})
    if other:
        notes.append('其他平台：' + '、'.join(other))
    return '；'.join(notes)


def projections(root, lab_id='layer'):
    lab, logs, series, stories, metadata = collect(root, lab_id)
    published = sum(s['status'] == 'published' for s in stories)
    template = (root / 'shared/templates/devlog-reader.html').read_text(encoding='utf-8')
    replacements = {'__SERIES_THEME__': html.escape(lab['theme']), '__TOPIC_COUNT__': str(len(stories)),
                    '__IMAGE_COUNT__': str(len(stories) * 6), '__PUBLISHED_COUNT__': str(published),
                    '__DRAFT_COUNT__': str(len(stories) - published)}
    # Substitute data last: owner copy is never interpreted as a template token.
    for token, value in replacements.items():
        template = template.replace(token, value)
    template = template.replace('__STORIES_JSON__', json.dumps(stories, ensure_ascii=False).replace('<', '\\u003c'))
    manifest = {'schema_version': 2, 'lab_id': lab_id, 'theme': lab['theme'], 'topics': len(stories),
                'images': len(stories) * 6, 'published': published, 'drafts': len(stories) - published,
                'publication_authority': series['publication_authority'], 'stories': stories}
    output = {logs / 'index.html': template, logs / 'manifest.json': json.dumps(manifest, ensure_ascii=False, indent=2) + '\n'}
    stream = io.StringIO(newline='')
    writer = csv.writer(stream)
    writer.writerow(['篇號', '大主題', '子標題', '狀態'] +
                    [label for _, label in PUBLICATION_PLATFORMS] + ['註記', '資料夾'])
    for s in stories:
        writer.writerow([s['post_id'], lab['theme'], s['title'], s['status']] +
                        [platform_check(s, p) for p, _ in PUBLICATION_PLATFORMS] +
                        [publication_note(s), s['folder']])
    output[logs / '主題目錄.csv'] = '\ufeff' + stream.getvalue()
    published_lines = ['# 發布紀錄', '', '依使用者確認；未查詢社群平台，不追蹤發布時間及貼文連結。', '',
                       '唯一狀態來源：`' + lab['publication_register'] + '`。此頁及網頁都是投影。', '',
                       '✓ 已發布；- 未發布；? 平台未確認（不視為未發布）。', '',
                       '| 篇號 | 主題 | 狀態 | Facebook | Instagram | Threads | 註記 |',
                       '| --- | --- | --- | --- | --- | --- | --- |']
    for s in stories:
        checks = ' | '.join(platform_check(s, p) for p, _ in PUBLICATION_PLATFORMS)
        published_lines.append(f"| {s['post_id']} | {s['title']} | {'已發布' if s['status'] == 'published' else '草稿'} | {checks} | {publication_note(s) or '—'} |")
    output[logs / '發布紀錄.md'] = '\n'.join(published_lines) + '\n'
    metadata_path = lab['post_metadata_root'] + '（相對倉庫根目錄）'
    refresh_command = 'python tools/devlog_series.py' + ('' if lab_id == 'layer' else ' --lab ' + lab_id)
    output[logs / '使用方式.txt'] = (f"每篇 {lab['series_prefix']}nnn_主題 資料夾的核心為發文內容.txt 與六張 PNG，可附具名 Markdown 代理草稿及代發說明。\n"
        '本系列只用 index.html 瀏覽、搜尋及複製 FB／Threads／可選 Instagram 文稿。\n'
        f'TXT 是目前文稿來源；來源、審查及製作資料在 {metadata_path}。\n'
        '同層 Markdown 獨立列連結，不會自動取代 TXT，也不代表發布授權。\n'
        f'更新投影：於倉庫根目錄執行 {refresh_command}；檢查加 --check。\n'
        '文圖未修改；已發布的本機格式不表示線上貼文已同步。\n')
    for file, meta in metadata.items():
        output[file] = json.dumps(meta, ensure_ascii=False, indent=2) + '\n'
    encoded = {file: text.encode('utf-8') for file, text in output.items()}
    files = {p for p in logs.rglob('*') if p.is_file() and p.name != 'SHA256SUMS'} | {p for p in encoded if p.is_relative_to(logs)}
    sums = []
    for file in sorted(files, key=lambda p: lab_relative(p, logs).as_posix()):
        value = hashlib.sha256(encoded[file]).hexdigest() if file in encoded else digest(file)
        sums.append(value + '  ' + lab_relative(file, logs).as_posix())
    encoded[logs / 'SHA256SUMS'] = ('\n'.join(sums) + '\n').encode('utf-8')
    return encoded, {'topics': len(stories), 'images': len(stories) * 6, 'published': published,
                     'drafts': len(stories) - published, 'article_or_image_writes': 0}


def sync(root=ROOT, lab_id='layer', check=False):
    output, result = projections(relocate(root).resolve(), lab_id)
    changed = [p for p, data in output.items() if not p.exists() or p.read_bytes() != data]
    if check and changed:
        raise ValueError('Stale projections: ' + ', '.join(str(lab_relative(p, root)) for p in changed))
    if not check:
        for file in changed:
            pending = file.with_name(file.name + '.pending')
            pending.write_bytes(output[file])
            pending.replace(file)
    return {'status': 'PASS', **result, 'check': check, 'changed_projections': len(changed)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lab', default='layer')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    print(json.dumps(sync(lab_id=args.lab, check=args.check), ensure_ascii=False))


if __name__ == '__main__':
    main()
