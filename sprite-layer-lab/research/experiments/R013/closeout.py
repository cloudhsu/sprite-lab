"""Close this bounded shoe trial without regenerating art or changing old cutoffs."""
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlsplit, unquote
import argparse, hashlib, json, re, shutil, sys

r = Path(__file__).resolve().parent
p = r.parents[2]
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
now = lambda: datetime.now(timezone.utc).isoformat()

def read(f):
    return json.loads(f.read_text(encoding='utf-8'))

def put(f, obj):
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def preserve(f):
    target = r/'history'/('closeout-before-'+f.stem+'-'+sha(f)+f.suffix)
    if not target.exists():
        shutil.copyfile(f, target)

def verify_old():
    results = {}
    for name in ['R008', 'R009', 'R010', 'R011', 'R012']:
        base = r.parent/name
        manifest = read(base/'checkpoints/C001/inventory.json')
        for item in manifest['files']:
            assert sha(base/item['path']) == item['sha256'], (name, item['path'])
        for item in manifest.get('authority_and_view_snapshots', []):
            assert sha(base/'checkpoints/C001'/item['snapshot']) == item['sha256']
        results[name] = {'unchanged_files': len(manifest['files']), 'status': 'PASS'}
    return results

def prepare():
    assert not (r/'checkpoints/C001').exists(), 'Frozen round is immutable.'
    old = verify_old()
    browser = read(r/'checks/browser-final-art-A01.json')
    assert browser['status'] == 'PASS' and not browser['errors']
    tech = read(r/'checks/technical-A03/report.json')
    assert len(tech['calls']) == 2 and all(v['exact_call_source_hash_matches'] for v in tech['calls'])
    assert all(v['backing_image_model'] is None for v in tech['calls'])
    assert sha(r/'composites/R013-V003/NW-F05.png') == '978f5bdbdd6f636d5373c83084cc33915914d67237794a704d5c608312bd9762'
    entry = r/'00_README.md'
    preserve(entry)
    text = entry.read_text(encoding='utf-8').replace('版本：1｜', '版本：2｜', 1)
    text = text.replace('狀態：導引已建／等待實圖審查', '狀態：2次真實回圖與V003局部修復完成；單格試產／使用者未審')
    text += '\n\n最新實圖：[R013-V003／NW／F05](http://127.0.0.1:8765/viewer/#version=R013-V003&direction=NW&frame=0&inspection=final)。左右配對鞋型有支持、後脛局部接縫可用；投影殘差、微小材質痕及自動fringe旗標保留。尚無完整八格動畫。\n\n[逐步流程](WORKFLOW.md) · [統計](STATISTICS.md) · [改善與不足](ASSESSMENT.md) · [整體結果](outcome.json) · [原始審查來源](review.json)。\n'
    entry.write_text(text, encoding='utf-8')
    wf = r/'WORKFLOW.md'
    preserve(wf)
    text = wf.read_text(encoding='utf-8').replace('公開驗證中', '本機網頁驗證PASS；單格試產未驗收')
    text += '\n\n## 可讀流程圖與網頁驗證\n\n```mermaid\nflowchart LR\n  s1["1｜回讀雙鞋否決與原rig"]\n  s2["2｜非對稱左右鞋楦導引"]\n  s3["3｜Astra查guide與凍結prompt"]\n  s4["4｜Luna回圖A01"]\n  s5["5｜純2D組層與接縫FAIL"]\n  s6["6｜乾淨calf參考與A02"]\n  s7["7｜局部採用後脛仍FAIL"]\n  s8["8｜6列來源重接新增生成0"]\n  s9["9｜Astra實圖與網頁驗證"]\n  s1 --> s2\n  s2 --> s3\n  s3 --> s4\n  s4 --> s5\n  s5 --> s6\n  s6 --> s7\n  s7 --> s8\n  s8 --> s9\n```\n\nS10：實際瀏覽器驗證新版F05、6正式層、9檢視影像、20來源連結、3D網格拖曳與手機版顯示，JavaScript錯誤0。[原始結果](checks/browser-final-art-A01.json)。本輪只封存單格試產，不是整段動畫完成或美術接受。\n'
    wf.write_text(text, encoding='utf-8')
    stats = r/'STATISTICS.md'
    preserve(stats)
    with stats.open('a', encoding='utf-8') as f:
        f.write('\n本機網頁A01實測PASS：6層、9張檢視影像解碼、20來源連結、3D拖曳、手機版無水平溢出、JS錯誤0。[瀏覽器紀錄](checks/browser-final-art-A01.json)。只驗證顯示與連結，不代替美術判斷。\n')
    verdicts = [('A01', 'reviews/ASTRA-boots-A01.md', 'SEAM_FAIL_PAIR_SUPPORTED_MEDIUM'),
                ('A02', 'reviews/ASTRA-boots-A02-final.md', 'REAR_CALF_SEAM_FAIL'),
                ('V003', 'reviews/ASTRA-boots-V003-source-rejoin.md', 'LOCAL_SEAM_USABLE_OVERALL_REVIEW')]
    put(r/'review.json', {'id': 'R013-REVIEW-v1', 'recorded_at_utc': now(),
        'owner_new_art_review': {'status': 'NOT_REVIEWED', 'source': None},
        'source_owner_correction': {'id': 'FB-057', 'round': 'R012', 'subject': 'R009-V002/NW/F05',
                                   'path': 'evidence/experiments/R012/inputs/boot-pair-review-event.json'},
        'AI_visual_reviews': [{'subject': name, 'reviewer': 'same astra_art_review session',
                              'verdict': verdict, 'path': path, 'sha256': sha(r/path)}
                             for name, path, verdict in verdicts],
        'limits': ['No user review of R013 yet.', 'Image-boundary samples are not bone or load-contact ground truth.',
                   'Pair support is medium confidence; not full-frame or full-animation acceptance.']})
    outcome = {'id': 'R013-OUTCOME-v1', 'recorded_at_utc': now(),
        'status': 'SCOPED_SHOE_AND_CALF_REPAIR_PROTOTYPE_NOT_FINAL_ACCEPTANCE',
        'subject': 'R013-V003/NW/F05', 'method_version_used': '0.16',
        'new_image_calls': 2, 'raw_returned': 2, 'no_image_calls': 0,
        'elapsed_generation_seconds': sum(v['execution']['elapsed_seconds'] for v in tech['calls']),
        'logical_frame_cases': 1, 'composite_revisions': 3, 'formal_layers_in_latest': 6,
        'zero_generation_rejoin_changed_pixels': 85,
        'backing_image_model': None, 'backing_image_model_reason': 'not exposed by actual tool',
        'submitted_prompt_exact_matches_authored': {v['attempt']: v['submitted_prompt_matches_authored'] for v in tech['calls']},
        'exact_call_raw_source_hash_matches': True,
        'pair_visual_verdict': 'SUPPORTED_MEDIUM_CONFIDENCE', 'rear_calf_seam': 'LOCAL_REPAIR_USABLE',
        'projection_sampling_residual': 'REVIEW', 'replay_RGBA_difference_pixels': 0,
        'guide_raster_reads_in_final': 0, 'browser': 'A01_PASS',
        'owner_acceptance': 'NOT_REVIEWED', 'accepted_full_direction_clips': 0,
        'retained_limits': ['Tiny enlarged calf texture join mark.', 'Final composites edge-fringe heuristic flags remain.',
            'Inherited right-arm blade/handle axis REVIEW remains.', 'Inherited BODY raw-layout FAIL and posthoc fitting remain.',
            'One F05 only; actual NW eight-frame animation and other directions not completed.'],
        'old_frozen_rounds': old, 'Skill_modified': False, 'Skill_evidence_export': 'NOT_DONE',
        'next': 'Preserve this scoped repair and use the new paired-last plus calf-boundary constraints in the next NW8 trial; retain per-phase steps and test actual sequence registration/ground/loop before seven further directions.'}
    put(r/'outcome.json', outcome)
    sys.path.insert(0, str(p/'tools'))
    from record_workflow_step import record_event
    record_event(p, {'event_id': 'R013-ARCHIVE-TRIAL-001', 'round_id': 'R013', 'actor': 'root',
        'action': 'atk01', 'direction': 'NW', 'frame': 'F05', 'stage': 'archive', 'archive_scope': 'TRIAL',
        'execution': 'DONE', 'verdict': 'REVIEW', 'run_label': 'R013／非對稱左右鞋楦真實重畫',
        'owner_review': {'status': 'NOT_REVIEWED', 'source': None},
        'operation': '整理兩次真實回圖、三版合成及六列來源片段；網頁實測PASS，建立單格試產資料截止清單。',
        'reason': '封存來源與失敗方便追溯；不把存檔或網頁PASS當成美術驗收或完整八格完成。',
        'inputs': ['evidence/experiments/R013/composites/R013-V003/NW-F05.png'],
        'outputs': ['evidence/experiments/R013/outcome.json', 'evidence/experiments/R013/review.json',
                    'evidence/experiments/R013/STATISTICS.md', 'evidence/experiments/R013/WORKFLOW.md'],
        'checks': [{'name': 'actual_browser_display_and_source_links', 'verdict': 'PASS',
                    'source': 'evidence/experiments/R013/checks/browser-final-art-A01.json'},
                   {'name': 'projection_sampling', 'verdict': 'REVIEW'},
                   {'name': 'owner_new_art_review', 'verdict': 'NOT_RUN'}]})
    ledger = p/'evolution.jsonl'
    rows = [json.loads(line) for line in ledger.read_text(encoding='utf-8').splitlines() if line.strip()]
    assert not any(v['event_id'] == 'EV-034' for v in rows), 'Do not duplicate this closeout.'
    with ledger.open('a', encoding='utf-8') as f:
        f.write(json.dumps({'event_id': 'EV-034', 'recorded_at_utc': now(), 'type': 'ASYMMETRIC_BOOT_TRIAL_WITH_SOURCED_CALF_REJOIN',
            'round': 'R013', 'feedback': ['FB-057'], 'amends': 'EV-033', 'method_version_used': '0.16',
            'intervention': 'Actual left/right asymmetric last guide; no-shoe style reference; localized calf refinement and sourced-strip rejoin.',
            'image_calls': 2, 'composite_revisions': 3, 'logical_frame_cases': 1,
            'local_rejoin_extra_generation_calls': 0, 'local_rejoin_changed_pixels': 85,
            'pair': 'SUPPORTED_MEDIUM', 'rear_calf_seam': 'LOCAL_REPAIR_USABLE', 'overall_art': 'REVIEW',
            'owner_new_art_review': 'NOT_REVIEWED', 'full_accepted_clips': 0,
            'inherited_limits_cleared': False, 'browser': 'A01_PASS',
            'outcome': 'evidence/experiments/R013/outcome.json',
            'checkpoint': 'evidence/experiments/R013/checkpoints/C001/inventory.json',
            'old_frozen_evidence_unchanged': True, 'Skill_modified': False}, ensure_ascii=False)+'\n')
    print('R013 records finalized; art calls remain exactly 2; next rebuild views then verify/freeze.')

def verify():
    from PIL import Image
    import numpy as np
    old = verify_old()
    report = read(r/'checks/technical-A03/report.json')
    for row in report['images']:
        assert sha(p/row['representative']) == row['sha256']
    recipe = read(r/'composites/R013-V003/NW-F05.json')
    canvas = Image.new('RGBA', tuple(recipe['canvas']), (0,0,0,0))
    assert len(recipe['layers']) == 6
    for layer in recipe['layers']:
        source = p/layer['source']
        assert sha(source) == layer['sha256']
        assert layer['sha256'] not in recipe['forbidden_guide_raster_sha256']
        canvas.alpha_composite(Image.open(source).convert('RGBA'), tuple(layer['paste_xy']))
    final = Image.open(r/'composites/R013-V003/NW-F05.png').convert('RGBA')
    assert not np.any(np.array(canvas) != np.array(final))
    delta = np.any(np.array(final) != np.array(Image.open(r/'composites/R013-V002/NW-F05.png').convert('RGBA')), axis=2)
    assert int(delta.sum()) == 85
    outside = delta.copy(); outside[898:904,694:724] = False
    assert not outside.any()
    broken = []; count = 0
    active = [r/name for name in ['00_README.md','WORKFLOW.md','STATISTICS.md','ASSESSMENT.md']]
    active += list((r/'reviews').glob('*.md')) + list((r/'steps').glob('*.md'))
    for source in active:
        for match in re.finditer(r'!?\[[^\]]*\]\(([^\n)]+)\)', source.read_text(encoding='utf-8')):
            value = match.group(1).strip('<>')
            parsed = urlsplit(value)
            if parsed.scheme or not parsed.path: continue
            target = (source.parent/unquote(parsed.path)).resolve()
            if not target.exists(): broken.append({'source': source.relative_to(p).as_posix(), 'target': value})
            count += 1
    assert not broken, broken
    events = [json.loads(line) for line in (r/'workflow-events.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    assert len({e['event_id'] for e in events}) == len(events)
    snapshots = 0
    for event in events:
        items = event['inputs']+event['outputs']+[c['source'] for c in event['checks'] if c.get('source')]
        for item in items:
            assert sha(p/item['snapshot']) == item['sha256']
            snapshots += 1
    html = (p/'viewer/workflow-content.html').read_text(encoding='utf-8')
    assert 'R013' in html and '6列來源重接' in html
    browser = read(r/'checks/browser-final-art-A01.json')
    assert browser['status'] == 'PASS'
    result = {'id': 'R013-FINAL-VERIFICATION-v1', 'recorded_at_utc': now(), 'status': 'PASS',
        'old_frozen_rounds': old, 'active_markdown_local_links_checked': count,
        'broken_links': broken, 'canonical_stage_events': len(events), 'stage_snapshot_hashes_checked': snapshots,
        'latest_formal_layers': 6, 'latest_replay_RGBA_difference': 0, 'source_strip_changed_pixels': 85,
        'source_strip_outside_pixels_changed': 0, 'guide_raster_reads': 0,
        'raw_and_composite_hashes_verified': len(report['images']),
        'browser': browser, 'scope': 'Traceability and actual display, not art acceptance.'}
    put(r/'checks/final-verification.json', result)
    print(json.dumps(result, ensure_ascii=False))

def freeze():
    assert read(r/'checks/final-verification.json')['status'] == 'PASS'
    verify_old()
    dest = r/'checkpoints/C001'
    assert not dest.exists(), 'Never overwrite a frozen cutoff.'
    dest.mkdir(parents=True)
    names = ['METHOD.md','GOVERNANCE.md','EXPERIMENT_PLAN.md','ART_BRIEF.md','SINGLE_FRAME_WALKTHROUGH.md',
        'ANIMATION_REVIEW.md','WORKFLOW_VISIBILITY.md','PRODUCTION_PROGRESS.md','ACTION_PRODUCTION_PLAN.md',
        'action-catalog.json','action-timeline.json','actors.json','evolution.jsonl','workflow-stages.json','00_START_HERE.md',
        'tools/publish_boot_patch.py','tools/record_workflow_step.py','tools/build_stage_board.py','tools/build_workflow_report.py',
        'tools/invoke_luna.py','tools/capture_round_checks.py','viewer/index.html','viewer/app.js','viewer/report.js',
        'viewer/progress.js','viewer/motion-reference.js','viewer/catalog.json','viewer/progress.json',
        'viewer/workflows.html','viewer/workflow-content.html','viewer/workflow-build.json','runtime/generation-hold.json']
    copies = []
    for name in names:
        source = p/name; target = dest/'authority-and-views'/name
        target.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(source, target)
        assert sha(source) == sha(target)
        copies.append({'project_path': name, 'snapshot': target.relative_to(dest).as_posix(), 'sha256': sha(target)})
    files = [{'path': f.relative_to(r).as_posix(), 'sha256': sha(f), 'bytes': f.stat().st_size}
             for f in sorted(r.rglob('*')) if f.is_file() and 'checkpoints' not in f.relative_to(r).parts and '__pycache__' not in f.parts]
    inventory = {'id': 'R013-C001', 'created_at_utc': now(), 'record_type': 'bounded_shoe_trial_cutoff_inventory',
        'status': 'LOCAL_FROZEN_SCOPED_REPAIR_NOT_ART_ACCEPTANCE', 'image_calls': 2, 'raw_returned': 2,
        'logical_frame_cases': 1, 'composite_revisions': 3, 'latest': 'R013-V003/NW/F05',
        'method_version_used': '0.16', 'browser': 'A01_PASS', 'full_accepted_clips': 0,
        'files': files, 'authority_and_view_snapshots': copies}
    put(dest/'inventory.json', inventory)
    (dest/'SHA256SUMS').write_text(''.join(v['sha256']+'  ../../'+v['path']+'\n' for v in files)+
        ''.join(v['sha256']+'  '+v['snapshot']+'\n' for v in copies), encoding='utf-8')
    for item in files: assert sha(r/item['path']) == item['sha256']
    for item in copies: assert sha(dest/item['snapshot']) == item['sha256']
    print(json.dumps({'checkpoint': 'R013-C001', 'files': len(files), 'snapshots': len(copies), 'all_hashes_read_back': True}))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=['prepare','verify','freeze'])
    args = parser.parse_args()
    {'prepare': prepare, 'verify': verify, 'freeze': freeze}[args.phase]()
