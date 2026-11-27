"""Append L023–L033 from bounded evidence; never rebuild the first 22 posts."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import importlib
import json
import subprocess
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
READ = lambda p: json.loads(p.read_text(encoding='utf-8'))
SHA = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def protect_owner_copy(file, wanted, prior_hash):
    if file.exists() and file.read_bytes() != wanted:
        if prior_hash is None or SHA(file) != prior_hash:
            raise SystemExit('Owner text change retained; adopt explicitly before rebuild: ' + str(file))


def build(write=False):
    if write:
        raise SystemExit('Historical batch --write retired by MLAB-002; preserve owner TXT and historical receipts. Refresh with python tools/devlog_series.py from repository root.')
    THEME = next(x for x in READ(ROOT / 'lab-registry.json')['labs'] if x['id'] == 'layer')['theme']
    old = READ(APP / 'evidence/publications/DEVLOG-20261126/stories.json')
    old_stories = {s['number']: s for s in old['stories']}
    timeline = READ(APP / 'action-timeline.json')
    durations = [f['duration_ms'] for f in timeline['frames']]
    assert durations == [90, 90, 140, 65, 65, 95, 110, 90] and sum(durations) == 745
    atlas_path = APP / 'evidence/experiments/R016/exports/R016-V002/atlas.json'
    atlas = READ(atlas_path)
    assert atlas['canvas'] == [1254, 1254] and atlas['frame_grid'] == [4, 2] and len(atlas['frames']) == 64
    assert atlas['runtime_world_displacement'] == 'NOT_SUPPLIED_NOT_BAKED'
    assert atlas['collision_center'] == 'UNKNOWN_NOT_INFERRED_FROM_PIVOT'
    outcome = READ(APP / 'evidence/experiments/R016/outcome.json')
    assert outcome['logical_frames'] == 64 and outcome['actual_image_calls'] == 7
    recovery = READ(APP / 'evidence/experiments/R016/checks/N-NW-raw-delivery-recovery.json')
    assert recovery['status'] == 'EXACT_CALL_DELIVERY_RECOVERED' and 'No image generation retry' in recovery['reason']
    assert recovery['N_restored_sha256'] != recovery['NW_recovered_sha256']
    actors = READ(APP / 'actors.json')
    assert actors['luna']['backing_image_model'] is None and actors['luna']['backing_image_model_status'] == 'not_exposed_in_tool_schema'
    assessment14 = (APP / 'evidence/experiments/R014/ASSESSMENT.md').read_text(encoding='utf-8')
    assert 'F06 bodyhold' in assessment14 and '殘紫' in assessment14
    initial = READ(ROOT / 'docs/repository-import-20261126/audit.json')
    assert round((initial['retained']['logical_bytes'] + initial['ignored']['logical_bytes']) / 1024**3, 2) == 1.47
    assert round(initial['ignored']['logical_bytes'] / 1024**2) == 345
    owner_before = subprocess.check_output(['git', 'show', '11bd99d:實驗日誌_FB_Threads_20261126/05_手臂有移動_還不等於真的在揮劍/發文內容.txt'], cwd=ROOT)
    owner_after = subprocess.check_output(['git', 'show', 'bdb9339:實驗日誌_FB_Threads_20261126/05_手臂有移動_還不等於真的在揮劍/發文內容.txt'], cwd=ROOT)
    assert owner_after.replace('目前還是試作動畫'.encode(), '這還是試作動畫'.encode(), 1) == owner_before
    private = APP / 'evidence/publications/LAYER-SERIES/posts'
    metadata = {int(p.parent.name[1:]): p for p in private.glob('L???/post.json') if 23 <= int(p.parent.name[1:]) <= 33}
    drafts = {n: APP / READ(p)['folder'] for n, p in metadata.items()}
    assert set(drafts) == set(range(23, 34))
    stories = []
    source_rows = {}
    protected = READ(BASE / 'output-hashes.json')['files'] if (BASE / 'output-hashes.json').exists() else []
    prior = {row['path']: row['sha256'] for row in protected}

    def add(number, body, threads, **meta):
        folder = drafts[number]
        title = READ(metadata[number])['title']
        header = '【' + THEME + '】'
        common = ['獨立遊戲', '遊戲開發', '開發日誌', 'Claude', 'Codex', 'AI協作', 'AIAgent']
        tags = common[:3] + ([meta['tag']] if meta['tag'] not in common else []) + common[3:]
        facebook = header + '\n\n' + title + '\n\n' + body.strip() + '\n\n' + ' '.join('#' + tag for tag in tags)
        assert len(threads) == 3
        thread_copy = ['1/3 ' + header + '\n\n' + title + '\n\n' + threads[0],
                       '2/3 ' + threads[1], '3/3 ' + threads[2]]
        assert all(len(t) <= 420 for t in thread_copy), number
        refs = meta.pop('refs')
        if refs is None:
            evidence = []
        elif isinstance(refs, int):
            evidence = old_stories[refs]['evidence']
        elif refs == 'reuse':
            evidence = [{'path': f'evidence/experiments/R014/composites/R014-V007/NW-F{n:02}.png', 'kind': 'EXPERIMENT_IMAGE'} for n in [1, 8]]
            assert SHA(APP / evidence[0]['path']) == SHA(APP / evidence[1]['path'])
        elif refs == 'atlas':
            evidence = [{'path': 'evidence/experiments/R016/composites/R016-V002/N-F01.png', 'kind': 'EXPERIMENT_IMAGE'},
                        {'path': 'evidence/experiments/R016/exports/R016-V002/N-spritesheet-4x2.png', 'kind': 'EXPERIMENT_IMAGE'}]
        else:
            raise ValueError(refs)
        for ref in evidence:
            assert (APP / ref['path']).is_file(), ref
            source_rows[(APP / ref['path']).relative_to(ROOT).as_posix()] = SHA(APP / ref['path'])
        for source in meta['sources']:
            file = (APP / source).resolve()
            assert file.is_relative_to(ROOT) and file.is_file(), source
            source_rows[file.relative_to(ROOT).as_posix()] = SHA(file)
        story = {'number': number, 'post_id': f'L{number:03}', 'lab_id': 'layer', 'series_theme': THEME,
                 'title': title, 'folder': folder.relative_to(APP).as_posix(), 'status': 'draft',
                 'production': 'COPY_READY_IMAGES_PENDING', 'facebook': facebook, 'threads': thread_copy,
                 'published_platforms': [], 'evidence': evidence,
                 'counts': {'facebook_characters': len(facebook), 'threads_characters': [len(t) for t in thread_copy]}, **meta}
        if number == 25:
            story['problem_boxes'] = [['上下文','洋紅色身體作比例參考'],['拆出來源','部件邊可能留下殘紫'],['判讀','背景與真正輪廓分開看']]
        text = facebook + '\n\n' + '═'*22 + '\nThreads：主文與依序回覆\n' + '═'*22 + '\n\n\n\n' + '\n\n'.join(thread_copy) + '\n'
        file = folder / '發文內容.txt'
        protect_owner_copy(file, b'\xef\xbb\xbf' + text.encode('utf-8'), prior.get(file.relative_to(APP).as_posix()))
        if write:
            file.write_bytes(b'\xef\xbb\xbf' + text.encode('utf-8'))
            metadata[number].write_text(json.dumps({**READ(metadata[number]), **story}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        stories.append(story)

    for module in ['posts_a', 'posts_b', 'posts_c']:
        importlib.import_module(module).collect(add)
    assert [s['number'] for s in stories] == list(range(23, 34))
    for source in ['action-timeline.json', 'actors.json', 'evidence/experiments/R016/outcome.json',
                   'evidence/experiments/R016/checks/N-NW-raw-delivery-recovery.json']:
        source_rows[(APP / source).relative_to(ROOT).as_posix()] = SHA(APP / source)
    for story in stories:
        concept = APP / 'evidence/publications/DEVLOG-20261126/assets' / (story['concept'] + '-concept.png')
        source_rows[concept.relative_to(ROOT).as_posix()] = SHA(concept)
    data = {'id': 'DEVLOG-20261127-LAYER', 'series_theme': THEME, 'status': 'DRAFT_NEW_COPY',
            'new_sprite_image_calls': 0, 'new_AI_concept_calls': 0, 'style_basis': 'Existing project FB/Threads drafts and owner edits; no claim of retrieved personal-style match.',
            'roles': {'writing_and_card_layout': 'root assistant', 'original_sprite_calls': 'existing Luna role, per historical evidence',
                      'historical_art_reviews': 'existing Astra records; not a new editorial approval'},
            'independent_editorial_review': 'PENDING', 'sources': source_rows, 'stories': stories}
    if write:
        (BASE / 'stories.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        (BASE / 'source-receipt.json').write_text(json.dumps({'id': 'DEVLOG-20261127-SOURCES',
             'recorded_at_utc': datetime.now(timezone.utc).isoformat(), 'sources': source_rows,
             'checked_invariants': {'timeline_ms': durations, 'total_ms': 745, 'logical_frames': 64,
                                    'canvas': [1254, 1254], 'delivery_recovered_without_generation_retry': True,
                                    'underlying_image_model': None, 'owner_edit_exactly_preserved': True},
             'scope': 'Sources reread, numeric invariants asserted. Historical pixel tests read from reports, not rerun. No independent editorial approval.'}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'posts': len(stories), 'new_cards_planned': len(stories)*6, 'write': write,
                      'facebook_character_range': [min(s['counts']['facebook_characters'] for s in stories), max(s['counts']['facebook_characters'] for s in stories)],
                      'threads_max_characters': max(len(t) for s in stories for t in s['threads'])}, ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    build(parser.parse_args().write)
