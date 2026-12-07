"""Create only missing multi-lab scaffolding; never overwrite existing evidence.

The diary move and authorized copy/cover revisions are separate recorded steps.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[1] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime, timezone
import hashlib
import html
import json

ROOT = relocate(Path(__file__)).resolve().parents[1]
LABS = [
    ('layer', 'sprite-layer-lab', 'L', '分圖層生成實驗', 'EXISTING_EXPERIMENTAL', '分層生成、定位、遮擋與合成'),
    ('pose', 'sprite-pose-lab', 'P', '骨架引導整圖實驗', 'INITIALIZED_NOT_RUN', '骨架／姿勢引導完整人物及動作圖集'),
    ('anatomy', 'sprite-anatomy-lab', 'A', '解剖結構與姿勢實驗', 'INITIALIZED_NOT_RUN', '解剖參考、掌向、左右腳及檢查方法'),
    ('video', 'sprite-video-lab', 'V', '關鍵幀影片轉精靈圖', 'INITIALIZED_NOT_RUN', '關鍵幀控制影片、依原始時間戳抽幀、去背及精靈圖動畫驗證'),
    ('comparison', 'comparisons', 'C', '方法比較實驗', 'INITIALIZED_NOT_RUN', '固定案例、跨方法比較與統計'),
]
TOPICS = [
    '八格動畫為什麼不是每格播一樣久', '八格不一定要八張新圖', '背景去掉了為什麼邊緣還會髒',
    '持劍手與劍柄軸線要分開檢查', '只修肩甲怎麼證明其他地方沒變', '圖片存錯位置如何追回同一張',
    '不知道的產圖模型資訊怎麼記', '把圖層配方再跑一次能證明什麼', '圖片離遊戲可用資產還差什麼',
    '手改過的稿下次重建會蓋掉嗎', '一份實驗資料為什麼超過1GB',
]


def new(path, text):
    path = relocate(ROOT / path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(text, encoding='utf-8', newline='')


def new_json(path, value):
    new(path, json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def initialize():
    rows = []
    for lab_id, folder, prefix, subject, status, purpose in LABS:
        theme = '2D 精靈圖研究｜' + subject
        row = {'id': lab_id, 'path': folder, 'series_prefix': prefix, 'theme': theme,
               'status': status, 'purpose': purpose, 'entry': folder + '/00_START_HERE.md',
               'devlogs': folder + '/devlogs', 'devlog_web': folder + '/devlogs/index.html',
               'series': folder + '/devlogs/series.json', 'research_root':folder+'/research'}
        if lab_id == 'layer':
            row['post_metadata_root'] = row['research_root'] + '/publications/LAYER-SERIES/posts'
            row['article_layout'] = 'flat-post-files-v1'
            row['publication_register'] = row['research_root'] + '/publications/DEVLOG-20261126/publication-status.json'
        elif lab_id in ('video', 'pose'):
            series_id = lab_id.upper() + '-SERIES'
            row['post_metadata_root'] = row['research_root'] + '/publications/' + series_id + '/posts'
            row['article_layout'] = 'flat-post-files-v1'
            row['publication_register'] = row['research_root'] + '/publications/' + series_id + '/publication-status.json'
            new_json(row['publication_register'], {'id': series_id + '-PUBLICATION-REGISTER',
                     'version': 1, 'authority': 'User-reported publication only; no publication dates or URLs tracked.', 'events': []})
            new(row['post_metadata_root'] + '/README.md', f'# {prefix} 系列文章 metadata\n\n各篇來源與審查另放此處，實際文章依 series.json。\n')
        rows.append(row)
        for leaf, description in {
            'evidence/experiments': '實際實驗：contract、inputs、attempts、raw、checks、reviews、outcome。',
            'evidence/amendments': '已封存資料的追加更正，引用原版本及 hash，不覆寫原始證據。',
            'references': '可追溯且記錄用途的輸入參考；共用角色與相機使用 shared 的來源索引。',
            'tools': '只放此 Lab 專屬工具；未有實作時不表示可執行產圖。',
            'devlogs': '本系列文稿、六張配圖、來源與發布狀態；不代替原始實驗。',
        }.items():
            new((row['research_root']+'/'+leaf.removeprefix('evidence/') if leaf.startswith('evidence/') else f'{folder}/{leaf}')+'/README.md', f'# {subject}：{leaf}\n\n{description}\n\n遵循根目錄 LAB_GOVERNANCE.md。新 Lab 的初始目錄不代表實驗已執行。\n')
        if lab_id != 'layer':
            new(f'{folder}/00_START_HERE.md', f'# {theme}\n\n狀態：INITIALIZED_NOT_RUN。用途：{purpose}。\n\n[方法](METHOD.md) · [實驗計畫](EXPERIMENT_PLAN.md) · [本系列日誌](devlogs/index.html) · [共用規範](../LAB_GOVERNANCE.md)\n\n目前只有初始結構，尚無新產圖、正式檢查或方法成功率。\n')
            new(f'{folder}/METHOD.md', f'# {subject}方法\n\n文件 ID：METHOD-{prefix}｜版本 0.1｜狀態 DRAFT_NOT_VALIDATED｜維護 root｜接受 使用者。\n\n{purpose}。首輪設計參見[多 Lab 規劃](../docs/多Lab研究與日誌分流規劃.md)。組織結構已建立，方法本身尚未驗證。\n\n生成前須凍結本輪 contract、輸入角色／pose／相機／參考 hash；檢查、人工判讀及使用者接受分欄。未知／遮住的證據不當作通過。\n')
            new(f'{folder}/EXPERIMENT_PLAN.md', f'# {subject}初始計畫\n\n文件 ID：PLAN-{prefix}｜版本 0.1｜狀態 PLANNED_NOT_RUN｜維護 root。\n\n先審共同輸入與方法假設，再以小樣本驗證。跨 Lab 的 L0/P0/P1/P2 由 comparisons/CMP001/contract.json 管理；尚未凍結為可執行呼叫。\n\n本輪初始化生成呼叫為 0，沒有新圖或成功率。\n')
            new(f'{folder}/evolution.jsonl', json.dumps({'event_id': f'{prefix}-EV-001', 'type': 'LAB_INITIALIZED',
                     'recorded_at_utc': datetime.now(timezone.utc).isoformat(), 'new_image_calls': 0,
                     'method_validation': 'NOT_RUN', 'authority': '../LAB_GOVERNANCE.md'}, ensure_ascii=False) + '\n')
        new_json(f'{folder}/devlogs/series.json', {'schema_version': 2, 'lab_id': lab_id,
                 'layout': 'flat-post-files-v1' if lab_id in ('layer', 'video', 'pose') else 'empty-series-v1', 'theme': theme, 'prefix': prefix, 'publication_dates_tracked': False,
                 'post_urls_tracked': False, 'entries': [],
                 'publication_authority': '../' + row['publication_register'].removeprefix(folder + '/') if lab_id in ('layer', 'video', 'pose') else None,
                 'new_entries': []})
        if lab_id == 'layer':
            items = '<p>統一日誌由 tools/devlog_series.py 產生；每篇 TXT 與六張 PNG 同層。</p>'
            items += '<h2>下一批選題：尚未撰寫</h2><ol start="23">' + ''.join(f'<li>{html.escape(t)}</li>' for t in TOPICS) + '</ol>'
        else:
            items = '<p>此系列已建立初始目錄；尚未撰寫日誌或產生實驗結果。</p>'
        new(f'{folder}/devlogs/index.html', '<!doctype html><html lang="zh-Hant"><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{theme}</title>'
            '<style>body{font:18px/1.8 "Microsoft JhengHei",sans-serif;max-width:960px;margin:48px auto;padding:0 24px;background:#f7f5ee;color:#203f43}h1{line-height:1.4}a{color:#246d64}li{margin:12px 0}.tag{color:#607b76}</style>'
            f'<p class="tag">獨立系列日誌 · {prefix}</p><h1>{theme}</h1><p>{purpose}</p>{items}'
            '<p><a href="../00_START_HERE.md">本 Lab 入口</a> · <a href="../../README.md">倉庫總入口</a></p></html>')
    new_json('lab-registry.json', {'schema_version': 'sprite-lab-registry-1', 'governance': 'LAB_GOVERNANCE.md',
             'experiment_viewer_policy': 'shared-entry-by-lab', 'devlog_web_policy': 'independent-per-series',
             'labs': rows, 'shared_root': 'shared','evidence_root':'evidence','evidence_policy':'skill-evolution-distillation-only','research_policy':'per-lab-research'})

    for section, purpose in {'characters': '共用角色規格與來源索引', 'poses': '3D 姿勢及動作相位來源',
                             'cameras': '視角、投影與相機來源', 'anatomy': '經記錄的解剖與掌向參考',
                             'contracts': '共用資料欄位與格式', 'templates': '實驗、步驟與日誌樣板',
                             'tools': '有第二個使用者後才抽出的共用工具'}.items():
        new(f'shared/{section}/README.md', f'# {purpose}\n\n此處已初始化。以版本、相對來源路徑及 hash 記錄實際輸入，不複製一份可漂移的當前規格。歷史輸入維持原位。\n')
    source_refs = []
    for name in ['ART_BRIEF.md', 'action-timeline.json', 'ACTION_PRODUCTION_PLAN.md', 'actors.json']:
        source = ROOT / 'sprite-layer-lab' / name
        source_refs.append({'path': lab_relative(source, ROOT).as_posix(),
                            'sha256_at_initialization': hashlib.sha256(source.read_bytes()).hexdigest(),
                            'scope': 'Existing project input; not new anatomy or motion acceptance'})
    new_json('shared/source-index.json', {'schema_version': 1, 'sources': source_refs,
              'policy': 'Each experiment pins the actual bytes used; this index does not retroactively change old inputs.'})
    new('shared/README.md', '# 共用輸入與工具\n\n角色、姿勢、相機、解剖參考及共用資料契約。當前原始設定仍依 source-index.json 指向既有來源；實驗使用時記錄實際版本與 hash。共用工具尚未抽取，也未繞過任何既有 generation-hold。\n')
    new_json('shared/templates/experiment-contract.template.json', {'schema_version': 1, 'status': 'DRAFT_NOT_EXECUTABLE',
             'lab_id': None, 'experiment_id': None, 'hypothesis': None, 'fixed_conditions': [],
             'changed_factors': [], 'input_artifacts': [], 'output_contract': {}, 'checks': [],
             'call_budget': None, 'retry_policy': None, 'stop_conditions': [], 'owner_acceptance': 'PENDING'})
    new_json('shared/templates/workflow-event.template.json', {'schema_version': 1, 'event_id': None,
             'lab_id': None, 'experiment_id': None, 'step_id': None, 'recorded_at_utc': None,
             'status': 'NOT_STARTED', 'purpose': None, 'inputs': [], 'operation': None, 'outputs': [],
             'checks': [], 'improvement': None, 'limits': None, 'next_step': None})
    new_json('shared/templates/devlog.template.json', {'schema_version': 1, 'lab_id': None,
             'post_id': None, 'theme': None, 'title': None, 'status': 'draft', 'production': 'NOT_WRITTEN',
             'facebook': None, 'threads': [], 'images': [], 'sources': [], 'published_platforms': []})
    new('shared/contracts/ARTIFACTS.md', '# 共用產物身分\n\n每項至少記 lab_id、experiment_id、attempt_id、相對路徑、SHA-256、用途、來源版本與轉換關係。圖層數、產圖呼叫數、完整候選格、獨立 PNG、方向動畫與使用者接受分開計數。模型未暴露的資訊記未知。\n')
    # Completed article directories are maintained by the series inventory.
    # Re-running this initializer must never add README, metadata or images/ there.
    new_json('comparisons/CMP001/contract.json', {'schema_version': 1, 'experiment_id': 'CMP001',
             'status': 'DRAFT_NOT_EXECUTABLE', 'groups': [
                 {'id': 'L0', 'lab_id': 'layer', 'guide': '3D_COLOR', 'output': 'LAYERED'},
                 {'id': 'P0', 'lab_id': 'pose', 'guide': '3D_COLOR', 'output': 'WHOLE_CHARACTER'},
                 {'id': 'P1', 'lab_id': 'pose', 'guide': 'SKELETON', 'output': 'WHOLE_CHARACTER'},
                 {'id': 'P2', 'lab_id': 'pose', 'guide': 'SKELETON_AND_ANATOMY', 'output': 'WHOLE_CHARACTER'}],
             'directions': ['NW', 'SE'], 'frames': ['F01', 'F03', 'F05'], 'repetitions': 2,
             'planned_complete_candidates': 48, 'actual_image_calls': 0,
             'input_artifacts': [], 'thresholds': None, 'retry_policy': None,
             'not_ready_reason': 'Inputs, thresholds and call budgets must be frozen before running.'})
    new('comparisons/CMP001/WORKFLOW.md', '# CMP001 初始流程\n\n規劃 L0/P0/P1/P2，48 個完整候選格不是48次呼叫。\n\n| 步驟 | 狀態 |\n| --- | --- |\n| 建立對照契約草案與目錄 | COMPLETED_INITIALIZATION_ONLY |\n| 審核與凍結角色／姿勢／相機／門檻 | NOT_STARTED |\n| 呼叫產圖及保留全部候選 | NOT_STARTED |\n| 共同判準檢查與人工判讀 | NOT_STARTED |\n| 跨格連播與比較結論 | NOT_STARTED |\n')
    for section in ['inputs', 'attempts', 'checks', 'reviews', 'exports']:
        new(f'comparisons/CMP001/{section}/README.md', f'# CMP001 {section}\n\n初始目錄；尚無本次實驗產物。保留真實失敗及未執行狀態。\n')
    print(json.dumps({'labs': [r['id'] for r in rows], 'planned_layer_posts': len(TOPICS), 'new_image_calls': 0}))


if __name__ == '__main__':
    initialize()
