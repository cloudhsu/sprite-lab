"""Package new posts and the layer-series overview without rewriting batch 01–22."""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import json
import re

from PIL import Image

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
READ = lambda p: json.loads(p.read_text(encoding='utf-8'))
SHA = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
LABELS = ['主題封面', '當時問題', '對照觀察', '處理流程', '結果與限制', '這次心得']


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='')


def package():
    data = READ(BASE / 'stories.json')
    review_file = BASE / 'reviews/ASTRA-A02-context.json'
    review = READ(review_file) if review_file.exists() else None
    if review:
        assert hashlib.sha256(json.dumps(data['stories'], ensure_ascii=False, sort_keys=True).encode()).hexdigest() == review['reviewed_story_content_sha256'], 'Public story content changed after review'
    review_status = 'ASTRA_A01_AND_TARGETED_A02_REVIEWED_DRAFT' if review else 'PENDING'
    data['independent_editorial_review'] = review_status
    data['review_authority'] = 'reviews/ASTRA-A02-context.json' if review else None
    save(BASE / 'stories.json', data)
    merged = {}
    for file in sorted(BASE.glob('render-report*.json'), key=lambda p: p.stat().st_mtime):
        report = READ(file)
        if report.get('status') == 'PASS':
            for card in report['cards']:
                merged[(card['number'], card['page'])] = card
    render = {'status': 'PASS', 'cards': [merged[key] for key in sorted(merged)]}
    save(BASE / 'render-merged.json', render)
    assert render['status'] == 'PASS' and len(render['cards']) == 66 and not any(c['overflow'] for c in render['cards'])
    assert {(c['number'], c['page']) for c in render['cards']} == {(n, p) for n in range(23, 34) for p in range(1, 7)}
    assert all(c['seriesTheme'] == data['series_theme'] for c in render['cards'])
    for path, digest in data['sources'].items():
        assert SHA(ROOT / path) == digest, path
    new_public = []
    output_files = []
    images = []
    patterns = {
        'private_paths': r'(?i)(?:[a-z]:\\|/Users/|/home/|AppData|CODEX_HOME)',
        'internal_case_ids': r'\bR\d{3}(?:[-/]|\b)|EV-\d+|FB-\d+',
        'account_or_secret': r'(?i)(?:cloud_hsu|sk-[A-Za-z0-9]{10,}|api[_ -]?key|bearer\s|session_id|password|access_token)',
        'unfounded_license': r'保證可商用|絕對不侵權|免費商用',
    }
    findings = []
    for story in data['stories']:
        folder = APP / story['folder']
        paths = sorted((folder / 'images').glob('*.png'))
        assert len(paths) == 6
        for file in paths:
            with Image.open(file) as image:
                assert image.size == (1080, 1350) and image.format == 'PNG', file
            images.append({'post_id': story['post_id'], 'path': file.relative_to(APP).as_posix(), 'sha256': SHA(file)})
        for variant, text in [('facebook', story['facebook']), *[(f'threads-{i+1}', t) for i, t in enumerate(story['threads'])]]:
            for name, pattern in patterns.items():
                if re.search(pattern, text):
                    findings.append({'post_id': story['post_id'], 'variant': variant, 'category': name})
        refs = []
        for path in story['sources']:
            file = (APP / path).resolve()
            refs.append({'path': file.relative_to(ROOT).as_posix(), 'sha256': SHA(file), 'use': 'REPORT_READ_NOT_HISTORICAL_PIXEL_TEST_RERUN'})
        refs += [{'path': (APP / ref['path']).relative_to(ROOT).as_posix(), 'sha256': SHA(APP / ref['path']), 'use': 'RETAINED_VISUAL_REFERENCE'} for ref in story['evidence']]
        save(folder / 'sources.json', {'post_id': story['post_id'], 'sources': refs,
             'display_crop': {'box': story['focus_box'], 'source_canvas': [1254,1254], 'same_coordinates_before_after': True} if story.get('focus_box') else None,
             'concept_art': 'Previously generated, labelled concept illustration; not new game art.',
             'independent_editorial_review': review_status})
        current = READ(folder / 'post.json')
        current.update(production='COMPLETE_DRAFT', images=[{'file': 'images/' + p.name, 'label': LABELS[i], 'sha256': SHA(p)} for i, p in enumerate(paths)],
                       independent_editorial_review=review_status)
        save(folder / 'post.json', current)
        (folder / 'README.md').write_text('# ' + story['post_id'] + '：' + story['title'] + '\n\n' +
            '系列：' + data['series_theme'] + '\n\n狀態：COMPLETE_DRAFT／未發布。含 Facebook 與 Threads 文稿及六張 1080×1350 PNG；來源見 sources.json。既有 Astra 已做初稿與修訂回查，仍由使用者決定發布，不作遊戲美術驗收。\n', encoding='utf-8')
        (folder / 'images/README.md').write_text('# 六張配圖\n\n1080×1350 PNG：封面、問題、對照、流程、結果與限制、心得。概念插畫及真實開發素材各有標示；圖表依保留紀錄繪製。\n', encoding='utf-8')
        public = {key: story[key] for key in ['number', 'title', 'facebook', 'threads', 'counts', 'status', 'series_theme', 'lab_id']}
        public['folder'] = folder.name
        public['images'] = current['images']
        new_public.append(public)
        for file in sorted(folder.rglob('*')):
            if file.is_file():
                output_files.append({'path': file.relative_to(APP).as_posix(), 'sha256': SHA(file), 'bytes': file.stat().st_size})
    for card in render['cards']:
        for name, pattern in patterns.items():
            if re.search(pattern, card['text']):
                findings.append({'number': card['number'], 'page': card['page'], 'category': name})
    assert not findings, findings

    # Reuse the current offline-reader layout; only the series overview is new.
    legacy = APP / 'devlogs/20261126-fb-threads'
    page = (legacy / 'index.html').read_text(encoding='utf-8')
    start = page.index('const stories=') + len('const stories=')
    end = page.index(';\nconst e=', start)
    old_public = json.loads(page[start:end])
    for story in old_public:
        story['folder'] = '20261126-fb-threads/' + story['folder']
    public = old_public + new_public
    assert len(public) == 33 and sum(s['status'] == 'published' for s in public) == 6
    page = page[:start] + json.dumps(public, ensure_ascii=False) + page[end:]
    page = page.replace('22個主題・每篇6張圖・共132張配圖', '33個主題・每篇6張圖・共198張配圖')
    page = page.replace('已發布6篇・草稿16篇', '已發布6篇・草稿27篇')
    page = page.replace("const route=(folder,file)=>encodeURIComponent(folder)+'/'+encodeURIComponent(file);",
                        "const route=(folder,file)=>[...folder.split('/'),...file.split('/')].map(encodeURIComponent).join('/');")
    (APP / 'devlogs/index.html').write_text(page, encoding='utf-8', newline='')
    lines = ['# ' + data['series_theme'] + '：發布紀錄', '', '共 33 篇；01～06 已確認 Facebook、Threads 發布，07～33 為草稿。', '',
             '不追蹤發布時間與連結。本機文稿／封面修訂不代表既有線上貼文已更新。', '',
             '| 篇序 | 主題 | 狀態 | 平台 |', '| --- | --- | --- | --- |']
    for story in public:
        published = story['status'] == 'published'
        lines.append(f"| {story['number']:02} | {story['title']} | {'已發布' if published else '草稿'} | {'Facebook、Threads' if published else '—'} |")
    lines += ['', '發布確認權威沿用本系列 publication-status.json；新稿維持 draft，未從生成或提交推定發布。', '']
    (APP / 'devlogs/發布紀錄.md').write_text('\n'.join(lines), encoding='utf-8')
    series = READ(APP / 'devlogs/series.json')
    series['new_entries'] = [{'post_id': s['post_id'], 'path': s['folder'].removeprefix('devlogs/'),
                             'title': s['title'], 'status': 'draft', 'production': 'COMPLETE_DRAFT'} for s in data['stories']]
    save(APP / 'devlogs/series.json', series)
    with (APP / 'devlogs/主題目錄.csv').open('w', encoding='utf-8-sig', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['篇序', '主題', '資料夾', '狀態', '圖片數'])
        for story in public:
            writer.writerow([story['number'], story['title'], story['folder'], story['status'], 6])
    save(BASE / 'output-hashes.json', {'files': output_files})
    save(BASE / 'image-manifest.json', {'images': images, 'new_AI_image_calls': 0, 'card_generation': 'Native HTML render with retained evidence and labelled concept art'})
    save(BASE / 'content-health.json', {'status': 'PASS_TEXT_AND_RENDERED_COPY', 'variants': 44, 'cards': 66,
         'categories': list(patterns), 'findings': findings, 'independent_editorial_review': review_status})
    processors = [BASE / n for n in ['build.py', 'package.py', 'posts_a.py', 'posts_b.py', 'posts_c.py', 'render.html', 'render-cards.mjs']]
    processors += [APP / 'evidence/publications/DEVLOG-20261126/render.js']
    save(BASE / 'outcome.json', {'id': 'DEVLOG-20261127-LAYER-OUTCOME', 'completed_at_utc': datetime.now(timezone.utc).isoformat(),
         'status': 'COMPLETE_DRAFT_NOT_PUBLISHED', 'new_posts': 11, 'new_cards': 66, 'image_size': [1080, 1350],
         'layer_series_topics': 33, 'layer_series_cards': 198, 'published_topics': 6, 'draft_topics': 27,
         'new_AI_image_calls': 0, 'native_HTML_cards': 66, 'layout_overflow': 0,
         'first_batch_commit': '0cf8b20e15ccfb6eaced6c19c9dbf087f06c451a',
         'independent_editorial_review': review_status,
         'review_limits': review['limits'] if review else 'Not reviewed',
         'regular_card_capture_events': sum(len(READ(p)['cards']) for p in BASE.glob('render-report*.json')),
         'historical_reconstruction_card_captures': 24,
         'initial_raster_retention_limit': 'Some A01 PNGs overwritten before snapshot. Exact A01 JSON recovered by pre-recorded hash; 24 visual reconstructions explicitly labelled, original raster-byte identity not claimed.',
         'processor_hashes': {p.relative_to(ROOT).as_posix(): SHA(p) for p in processors},
         'source_assertions': 'source-receipt.json', 'checks': 'content-health.json'})
    print(json.dumps({'new_posts': 11, 'new_cards': 66, 'series_posts': 33, 'series_cards': 198, 'published': 6, 'draft': 27}, ensure_ascii=False))


if __name__ == '__main__':
    package()
