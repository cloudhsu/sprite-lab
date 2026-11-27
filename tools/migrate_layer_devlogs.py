"""Move layer articles into one flat posting layout, preserving TXT/PNG bytes."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'sprite-layer-lab'
LOGS = APP / 'devlogs'
META = APP / 'evidence/publications/LAYER-SERIES/posts'
RECEIPT = ROOT / 'docs/migrations/MLAB-002'
READ = lambda p: json.loads(p.read_text(encoding='utf-8'))
SHA = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='')


def move(source, target):
    source, target = source.resolve(), target.resolve()
    if not source.is_relative_to(ROOT) or not target.is_relative_to(ROOT):
        raise ValueError('Move must stay inside this repository')
    if source.is_symlink() or target.is_symlink():
        raise ValueError('Unexpected link in diary migration')
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.exists():
        if target.exists():
            raise ValueError('Destination already exists: ' + str(target))
        source.rename(target)
    elif not target.exists():
        raise ValueError('Neither source nor destination exists: ' + str(source))


def migrate(apply=False):
    series = READ(LOGS / 'series.json')
    if series.get('layout') == 'flat-post-files-v1':
        print(json.dumps({'status': 'ALREADY_MIGRATED'}))
        return
    batch = LOGS / '20261126-fb-threads'
    before_file = RECEIPT / 'before.json'
    if before_file.exists():
        before = READ(before_file)
    else:
        original = READ(APP / 'evidence/publications/DEVLOG-20261126/stories.json')['stories']
        records = []
        for story in original:
            folder = batch / story['folder']
            target = LOGS / (f"L{story['number']:03}_" + story['folder'].split('_', 1)[1])
            records.append({'number': story['number'], 'old_folder': folder.relative_to(ROOT).as_posix(),
                'folder': target.relative_to(APP).as_posix(), 'metadata': story,
                'source_job': 'evidence/publications/DEVLOG-20261126',
                'protected_files': [{'old_path': p.relative_to(ROOT).as_posix(),
                                     'new_path': (target / p.name).relative_to(ROOT).as_posix(), 'sha256': SHA(p)}
                                    for p in sorted(folder.iterdir()) if p.is_file()]})
        for folder in sorted(LOGS.glob('L???_*')):
            post = READ(folder / 'post.json')
            files = [folder / '發文內容.txt', *sorted((folder / 'images').glob('*.png'))]
            records.append({'number': post['number'], 'old_folder': folder.relative_to(ROOT).as_posix(),
                'folder': folder.relative_to(APP).as_posix(), 'metadata': post,
                'source_job': 'evidence/publications/DEVLOG-20261127-LAYER',
                'protected_files': [{'old_path': p.relative_to(ROOT).as_posix(),
                                     'new_path': (folder / p.name).relative_to(ROOT).as_posix(), 'sha256': SHA(p)} for p in files]})
        assert sorted(r['number'] for r in records) == list(range(1, 34))
        assert sum(len(r['protected_files']) for r in records) == 231
        before = {'id': 'MLAB-002-BEFORE', 'recorded_at_utc': datetime.now(timezone.utc).isoformat(),
                  'base_commit': subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(), 'posts': records}
        if apply:
            save(before_file, before)
    if not apply:
        print(json.dumps({'planned_posts': len(before['posts']), 'protected_TXT_and_PNG': 231}))
        return

    template_file = ROOT / 'shared/templates/devlog-reader.html'
    if not template_file.exists():
        page = (LOGS / 'index.html').read_text(encoding='utf-8')
        start = page.index('const stories=') + len('const stories=')
        end = page.index(';\nconst e=', start)
        page = page[:start] + '__STORIES_JSON__' + page[end:]
        page = re.sub(r'<title>.*?</title>', '<title>__SERIES_THEME__</title>', page)
        page = re.sub(r'<h1>.*?</h1>', '<h1>__SERIES_THEME__</h1>', page, count=1)
        page = re.sub(r'\d+個主題・每篇6張圖・共\d+張配圖', '__TOPIC_COUNT__個主題・每篇6張圖・共__IMAGE_COUNT__張配圖', page)
        page = re.sub(r'已發布\d+篇・草稿\d+篇', '已發布__PUBLISHED_COUNT__篇・草稿__DRAFT_COUNT__篇', page)
        template_file.write_text(page, encoding='utf-8', newline='')

    entries = []
    for record in before['posts']:
        number = record['number']
        post_id = f'L{number:03}'
        target = APP / record['folder']
        old_folder = ROOT / record['old_folder']
        meta_dir = META / post_id
        meta_dir.mkdir(parents=True, exist_ok=True)
        if number <= 22:
            move(old_folder, target)
        else:
            for image in record['protected_files']:
                source, destination = ROOT / image['old_path'], ROOT / image['new_path']
                if source != destination:
                    move(source, destination)
            for name, new_name in [('README.md','article-notes.md'),('post.json','post-before-layout.json'),('sources.json','sources.json')]:
                if (target / name).exists():
                    move(target / name, meta_dir / new_name)
            notes = target / 'images/README.md'
            if notes.exists():
                move(notes, meta_dir / 'image-notes.md')
            images_dir = target / 'images'
            if images_dir.exists():
                images_dir.rmdir()
        post = dict(record['metadata'])
        post.update(post_id=post_id, lab_id='layer', folder=record['folder'],
                    source_job=record['source_job'], production='COMPLETE_DRAFT')
        post['images'] = [{'file': Path(p['new_path']).name, 'sha256': p['sha256']}
                          for p in record['protected_files'] if p['new_path'].endswith('.png')]
        post['publication_authority'] = 'evidence/publications/DEVLOG-20261126/publication-status.json'
        save(meta_dir / 'post.json', post)
        if number <= 22:
            refs = list(post.get('source_receipts', []))
            refs += [{'path': ref['path'], 'sha256': SHA(APP / ref['path']), 'use':'RETAINED_VISUAL_REFERENCE'} for ref in post.get('evidence', [])]
            save(meta_dir / 'sources.json', {'post_id':post_id,'source_job':record['source_job'],'sources':refs,
                 'historical_evidence': 'Original source job and hashes retain their observed version; this move is not a new review.'})
        for item in record['protected_files']:
            assert SHA(ROOT / item['new_path']) == item['sha256']
        assert len(list(target.iterdir())) == 7 and not any(p.is_dir() for p in target.iterdir())
        entries.append({'post_id':post_id,'path':target.name,'metadata':(meta_dir/'post.json').relative_to(ROOT).as_posix()})

    archive = APP / 'evidence/publications/DEVLOG-20261126/layout-archive-MLAB-002'
    if batch.exists():
        for file in list(batch.iterdir()):
            if not file.is_file():
                raise ValueError('Unexpected residual directory: ' + str(file))
            move(file, archive / (file.name + '.snapshot'))
        batch.rmdir()
    series.pop('batches', None)
    series.pop('new_entries', None)
    series.update(schema_version=2, layout='flat-post-files-v1', entries=sorted(entries,key=lambda r:r['post_id']))
    save(LOGS / 'series.json', series)
    registry = READ(ROOT / 'lab-registry.json')
    layer = next(row for row in registry['labs'] if row['id']=='layer')
    layer.pop('legacy_batch', None)
    layer.update(post_metadata_root=META.relative_to(ROOT).as_posix(), article_layout='flat-post-files-v1')
    save(ROOT / 'lab-registry.json', registry)
    save(RECEIPT/'move-check.json', {'id':'MLAB-002-MOVE','status':'PASS','protected_TXT':33,'protected_PNG':198,
         'all_231_sha256_equal':True,'files_per_post':7,'images_subdirectories':0,'old_batch_directory_removed':not batch.exists()})
    print(json.dumps({'status':'MIGRATED','posts':33,'protected_files':231}))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true')
    migrate(parser.parse_args().apply)
