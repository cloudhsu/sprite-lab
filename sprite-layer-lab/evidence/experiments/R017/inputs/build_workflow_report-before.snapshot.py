"""Build a readable local HTML report from governed Markdown workflow records.

Mermaid source stays in Markdown. This project's small ordered-flow subset is
also rendered to self-contained SVG, so the local HTML needs no CDN/runtime.
"""
from pathlib import Path
from datetime import datetime,timezone
import json,re,html,math,hashlib,os
from markdown_it import MarkdownIt
root=Path(__file__).resolve().parents[1];r5=root/'evidence/experiments/R005'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
graphs={
'R000':['需求與缺陷','技能/能力盤點','Astra方法審查','契約與文件治理'],
'R001':['凍結NW三姿勢','角色與BODY','三張完整手劍','位移/遮罩合成','QC與視覺審查','使用者否定/保留'],
'R002':['手形/尺度規則','校準失敗與更正','A04右手參考','NW完整來源','固定部件FP01/02','遮擋與動作評估','保存/轉向全身'],
'R003':['定八格動作主題','手工2D姿勢導引','四張正式BODY','3D需求轉向','原圖/提示詞保存'],
'R004':['共同八格主題','3D人體/劍與IK','相機與深度驗證','八向線稿/色塊','多版姿勢修正','自然垂劍/遮擋','視覺/網頁檢查','記錄限制/轉人物'],
'R005':['凍結試產契約','準備3D導引','產正式2D圖層','實際像素觀測','骨架/解剖比較','整層登錄/合成','視覺與QC檢查','分步改善評估'],
'R006':['凍結A/B條件','交錯產6張來源','雙手/圖像點觀測','投影/QC比較','組層或整格輸出','有界修正與複核','分開統計/評估']}
def chart_source(labels,feedback=False):
    rows=['```mermaid','flowchart LR']
    rows += [f'  s{i}["{i}｜{label}"]' for i,label in enumerate(labels,1)]
    rows += [f'  s{i} --> s{i+1}' for i in range(1,len(labels))]
    if feedback:rows+=['  s5 -.-> s3']
    return '\n'.join(rows+['```'])
for name in graphs:
    if name in ['R005','R006']:continue
    p=root/'evidence/workflows'/f'{name}.md';text=p.read_text(encoding='utf-8')
    if '```mermaid' not in text:
        location=text.find('\n\n| 順序')
        if location<0:location=text.find('\n\n|')
        assert location>=0
        text=text[:location]+'\n\n'+chart_source(graphs[name])+text[location:];p.write_text(text,encoding='utf-8')
# Refresh this open round's human-readable actual-step record from retained facts.
contract=json.loads((r5/'contracts/formal-trial-v1.json').read_text(encoding='utf-8'))
events=[json.loads(line) for line in (r5/'workflow-events.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
art_raws=list((r5/'attempts').glob('R005-NW-*/raw.png'));initial=[p for p in art_raws if p.parent.name.endswith('A01')];retry=[p for p in art_raws if p.parent.name.endswith('A02')]
case_ids=set()
for p in (r5/'observations/raw').glob('*.json'):
    v=json.loads(p.read_text(encoding='utf-8'))
    for case in v.get('cases',[v]):
        if case.get('case_id'):case_ids.add(case['case_id'])
reports=list((r5/'checks/pose').glob('*/report.json'));compositions=list((r5/'composites').glob('*/NW-F*.json'))
assessment_path=r5/'step-assessment.json';assess=json.loads(assessment_path.read_text(encoding='utf-8')) if assessment_path.exists() else {}
assess_rows=assess.get('steps',[]);by_id={row['id']:row for row in assess_rows}
strategy_retries=[p for p in retry if '-F03-' in p.parent.name]
owner_retries=[p for p in retry if '-F05-' in p.parent.name]
statuses={'S01':'完成','S02':'完成','S03':f'初輪{len(initial)}/4；策略修正{len(strategy_retries)}/2；新人工回饋修正{len(owner_retries)}張','S04':f'已保存{len(case_ids)}個case觀測','S05':f'已輸出{len(reports)}份比較','S06':f'已保存{len(compositions)}個合成配方','S07':'已保存技術QC；網頁檢查見checks' if list((r5/'checks').glob('technical-*/report.json')) else '待最終來源/QC/網頁驗證','S08':'有評估記錄' if assess_rows else '執行後填寫，尚未結論'}
md=['# R005 正式人物試產：逐步工作流程','','文件ID：DOC-R005-WORKFLOW｜版本：持續工作紀錄｜狀態：IN_PROGRESS','', '本輪只試NW F03「過頭」與F05「主斬」兩個非相鄰關鍵格。完整8格連續性及其他方向未測。資料來源為凍結契約、實際事件與原始產物。','',chart_source(graphs['R005'],True),'','## 目前狀態','','| 步驟 | 工作 | 實際狀態 |','| --- | --- | --- |']
for step in contract['steps']:md.append(f"| {step['id']} | {step['title']} | {statuses[step['id']]} |")
for step in contract['steps']:
    row=by_id.get(step['id'],{})
    md += ['',f"## {step['id']} {step['title']}",'',f"**輸入**：{step['input']}",'',f"**操作**：{step['operation']}",'',f"**輸出**：{step['output']}",'',f"**實際狀態**：{statuses[step['id']]}",'',f"**改善/成果**：{row.get('improvement','尚待實際結果與證據，不預先宣告改善。')}",'',f"**不足/未測**：{row.get('insufficiency',step['evaluation'])}"]
    for e in row.get('evidence',[]):md+=['',f'- 證據：[{e}]({e})']
md+=['','## 原始產圖與比較','','| Case | 原始圖片 | 提示詞 | 比較 |','| --- | --- | --- | --- |']
for p in sorted(art_raws):
    name=p.parent.name;rel=p.parent.relative_to(r5).as_posix();report=r5/'checks/pose'/name/'MEASUREMENT.md'
    compare=f'[骨架量測](checks/pose/{name}/MEASUREMENT.md)' if report.exists() else '觀測/比較中'
    md.append(f'| {name} | [raw PNG]({rel}/raw.png) | [實際提示詞]({rel}/prompt.txt) | {compare} |')
md+=['','## 每步評估的界線','','- 原始觀測中的衣服/鞋底代理點保留，不冒充實際骨關節或承重真值。','- 預期投影與實際像素觀測綁同一圖hash/尺寸；Astra曾見過3D姿勢概念，如實標expected_pose_seen=true。','- 對齊前原圖誤差和整層平移後結果分開；沒有逐關節fit或縮劍來掩蓋錯誤。','- 初輪與修正同時保留。修正採3D作edit target與裁切style atlas，是策略組合變更，不能單獨歸因某一字句。','- 視覺、骨架、alpha/QC、動作連續性與使用者接受是不同狀態。','', '## 產圖流程說明圖','']
diagram=r5/'attempts/R005-DOC-WORKFLOW-A01/raw.png'
if diagram.exists():md+=['下圖為產圖工具製作的流程示意，另存提示詞/原圖；它不是實測結果。','', '![流程示意圖](attempts/R005-DOC-WORKFLOW-A01/raw.png)']
else:md+=['已排定產圖工具製作流程說明圖；尚未回傳，不用占位圖冒充成果。']
md+=['','## 使用者補出的漏檢與局部修正','','F05空手手別與腕姿由使用者補出，先前骨架/視覺審查未抓到。V004局部修正亦被使用者否決，因腕掌旋轉仍不自然。先前AI的LEFT支持與輪廓連續只留歷史判讀，不能當人體可達性證據。原右臂與區外像素不變為機械事實，不構成解剖合格。','', '[第一筆使用者回饋](reviews/OWNER-F05-FREE-HAND-001.md) · [V004再否決](reviews/OWNER-V004-WRIST-002.md) · [局部修正歷程](OWNER_REPAIR_WORKFLOW.md)','', '## 追溯入口','','[凍結契約](contracts/formal-trial-v1.json) · [原始實際事件](workflow-events.jsonl) · [原始使用者要求](feedback.json) · [全輪入口](00_README.md)','']
workflow=r5/'WORKFLOW.md';new='\n'.join(md)
if workflow.exists() and workflow.read_text(encoding='utf-8')!=new:
    history=r5/'history/workflow';history.mkdir(parents=True,exist_ok=True);old=workflow.read_bytes();digest=hashlib.sha256(old).hexdigest();snapshot=history/(digest+'.md')
    if not snapshot.exists():snapshot.write_bytes(old)
workflow.write_text(new,encoding='utf-8')

def flow_svg(source):
    nodes=re.findall(r'^\s*(\w+)\["(.*?)"\]\s*$',source,re.M);edges=re.findall(r'^\s*(\w+)\s+(-->|-\.->)\s+(\w+)\s*$',source,re.M)
    if not nodes:return '<pre>'+html.escape(source)+'</pre>'
    cols=min(4,len(nodes));rows=math.ceil(len(nodes)/cols);width=cols*240;height=rows*150+25;positions={};items=[]
    for i,(key,label) in enumerate(nodes):
        row=i//cols;col=i%cols if row%2==0 else cols-1-i%cols;x=20+col*240;y=25+row*150;positions[key]=(x,y)
        lines=label.split('｜',1);parts=''.join(f'<tspan x="{x+100}" dy="{0 if j==0 else 27}">{html.escape(t)}</tspan>' for j,t in enumerate(lines))
        items.append(f'<rect x="{x}" y="{y}" width="200" height="86" rx="13" fill="#f0f7f4" stroke="#83aaa0"/><text x="{x+100}" y="{y+31}" text-anchor="middle" font-size="17" fill="#234f48">{parts}</text>')
    paths=[]
    for a,kind,b in edges:
        if a not in positions or b not in positions:continue
        x,y=positions[a];u,v=positions[b]
        if kind=='-.->':path=f'M{x+200},{y+15} Q{x+245},{y-45} {u+100},{v+86}';stroke='#ae7351';dash='stroke-dasharray="6 5"'
        elif y==v:
            direction=1 if u>x else -1;sx=x+200 if direction>0 else x;ex=u if direction>0 else u+200;path=f'M{sx},{y+43} L{ex},{v+43}';stroke='#4b8174';dash=''
        else:path=f'M{x+100},{y+86} L{u+100},{v}';stroke='#4b8174';dash=''
        paths.append(f'<path d="{path}" stroke="{stroke}" stroke-width="2.2" fill="none" marker-end="url(#arrow)" {dash}/>')
    return f'<div class="flow-scroll"><svg class="flowchart" viewBox="0 0 {width} {height}" role="img" aria-label="工作流程圖"><defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8" fill="#4b8174"/></marker></defs>'+''.join(paths+items)+'</svg></div>'

files=[('visible-workflow',root/'WORKFLOW_VISIBILITY.md'),('motion-review',root/'ANIMATION_REVIEW.md'),('action-plan',root/'ACTION_PRODUCTION_PLAN.md'),('single-frame',root/'SINGLE_FRAME_WALKTHROUGH.md'),('step-recording',root/'evidence/decisions/FB-051-step-recording.md')]+[(n,root/'evidence/workflows'/f'{n}.md') for n in graphs if n not in ['R005','R006']]+[('R005',workflow)]
repair=r5/'OWNER_REPAIR_WORKFLOW.md'
if repair.exists():files.append(('R005-repair',repair))
r6=root/'evidence/experiments/R006'
if (r6/'WORKFLOW.md').exists():
    p=r6/'WORKFLOW.md';text=p.read_text(encoding='utf-8')
    if '```mermaid' not in text:
        text=text.replace('## 第一步',chart_source(graphs['R006'])+'\n\n## 第一步',1)
        p.write_text(text,encoding='utf-8')
    files.append(('R006',p))
for key,file in [('R005-assessment',r5/'ASSESSMENT.md'),('R006-statistics',r6/'STATISTICS.md'),('R006-assessment',r6/'ASSESSMENT.md'),('R006-audit',r6/'reviews/ASTRA-review-process-audit.md'),('R006-recovery',r6/'REVIEW_RECOVERY.md')]:
    if file.exists():files.append((key,file))
r7=root/'evidence/experiments/R007'
for key,file in [('R007',r7/'WORKFLOW.md'),('R007-prompt-changes',r7/'PROMPT_CHANGES.md'),('R007-inputs',r7/'INPUT_READINESS.md'),('R007-prompt-review',r7/'reviews/ASTRA-prompt-review.md')]:
    if file.exists():files.append((key,file))
r8=root/'evidence/experiments/R008'
for key,file in [('R008',r8/'WORKFLOW.md'),('R008-statistics',r8/'STATISTICS.md'),('R008-assessment',r8/'ASSESSMENT.md')]:
    if file.exists():files.append((key,file))
r9=root/'evidence/experiments/R009'
for key,file in [('R009',r9/'WORKFLOW.md'),('R009-statistics',r9/'STATISTICS.md'),('R009-assessment',r9/'ASSESSMENT.md'),('next-64-frames',r9/'ROADMAP.md')]:
    if file.exists():files.append((key,file))
r10=root/'evidence/experiments/R010'
for key,file in [('R010',r10/'WORKFLOW.md'),('R010-readiness',r10/'READINESS.md'),('R010-review',r10/'reviews/ASTRA-production-plan.md')]:
    if file.exists():files.append((key,file))
r11=root/'evidence/experiments/R011'
for key,file in [('R011',r11/'WORKFLOW.md'),('idle-three-frame-proposal',r11/'IDLE_THREE_FRAME_TRIAL.md'),('R011-review',r11/'reviews/ASTRA-stage-workflow.md')]:
    if file.exists():files.append((key,file))
r12=root/'evidence/experiments/R012'
for key,file in [('R012',r12/'BOOT_PAIR_REVIEW.md'),('R012-review',r12/'reviews/ASTRA-boot-sidedness.md')]:
    if file.exists():files.append((key,file))
r13=root/'evidence/experiments/R013'
for key,file in [('R013',r13/'WORKFLOW.md'),('R013-statistics',r13/'STATISTICS.md'),('R013-assessment',r13/'ASSESSMENT.md')]:
    if file.exists():files.append((key,file))
r14=root/'evidence/experiments/R014'
for key,file in [('R014',r14/'WORKFLOW.md'),('R014-statistics',r14/'STATISTICS.md'),('R014-assessment',r14/'ASSESSMENT.md')]:
    if file.exists():files.append((key,file))
r15=root/'evidence/experiments/R015'
for key,file in [('R015',r15/'WORKFLOW.md'),('R015-statistics',r15/'STATISTICS.md'),('R015-assessment',r15/'ASSESSMENT.md')]:
    if file.exists():files.append((key,file))
r16=root/'evidence/experiments/R016'
for key,file in [('R016',r16/'WORKFLOW.md'),('R016-statistics',r16/'STATISTICS.md'),('R016-assessment',r16/'ASSESSMENT.md')]:
    if file.exists():files.append((key,file))
preview_note=root/'evidence/amendments/R016-A002/README.md'
if preview_note.exists():files.append(('R016-A002-preview',preview_note))
md_engine=MarkdownIt('commonmark',{'html':False}).enable('table')
default_fence=md_engine.renderer.rules.get('fence')
def fence(tokens,idx,options,env):
    token=tokens[idx]
    return flow_svg(token.content) if token.info.strip()=='mermaid' else default_fence(tokens,idx,options,env)
md_engine.renderer.rules['fence']=fence
sections=[];manifest=[]
for name,path in files:
    text=path.read_text(encoding='utf-8');tokens=md_engine.parse(text)
    def adjust(ts):
        for token in ts:
            if token.type in ['link_open','image']:
                attr='href' if token.type=='link_open' else 'src';value=token.attrGet(attr)
                if value and not re.match(r'^(?:[a-z]+:|#|/)',value):
                    resolved=(path.parent/value).resolve();resolved.relative_to(root);token.attrSet(attr,'../'+resolved.relative_to(root).as_posix())
            if token.children:adjust(token.children)
    adjust(tokens);body=md_engine.renderer.render(tokens,md_engine.options,{})
    src='../'+path.relative_to(root).as_posix();sections.append(f'<section class="method-card" id="method-{name}"><div class="method-kicker">{name} <a href="{src}" target="_blank" rel="noopener">來源 Markdown ↗</a></div>{body}</section>');manifest.append({'method':name,'source_md':path.relative_to(root).as_posix(),'sha256':sha(path)})
stamp=datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC');nav=''.join(f'<a href="#method-{n}">{n}</a>' for n,_ in files)
content=f'<div class="workflow-report"><header class="report-head"><p class="eyebrow">METHODS / EXPERIMENT LOG</p><h1>方法流程與實驗紀錄</h1><p>Markdown 為來源，HTML 為本機閱讀版。每輪流程、實際產物、改善與不足均保留。更新：{stamp}</p><nav>{nav}<a href="../evidence/workflows/00_INDEX.md" target="_blank">Markdown 索引 ↗</a></nav></header>'+''.join(sections)+'</div>'
viewer=root/'viewer';(viewer/'workflow-content.html').write_text(content,encoding='utf-8')
(viewer/'workflows.html').write_text('<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>方法流程與實驗紀錄</title><link rel="stylesheet" href="workflows.css"></head><body>'+content+'</body></html>',encoding='utf-8')
(viewer/'workflow-build.json').write_text(json.dumps({'generated_at_utc':stamp,'sources':manifest,'markdown_renderer':'markdown-it-py (installed)','chart_renderer':'Project ordered Mermaid subset to inlineSVG; no externalCDN','source_authority':'Listed Markdown files; HTML is derived.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
overview=['# 方法流程與實驗紀錄','','文件ID：DOC-WORKFLOWS｜版本：1｜狀態：持續工作紀錄','',f'本機HTML：[統一網頁方法頁](http://127.0.0.1:8765/viewer/?view=workflow) · [獨立可讀HTML](http://127.0.0.1:8765/viewer/workflows.html)','', '| 輪次 | 原始Markdown |','| --- | --- |']
for name,path in files:overview.append(f'| {name} | [{name}逐步流程]({os.path.relpath(path,root/"evidence").replace(chr(92),"/")}) |')
overview+=['','R000–R004為依保留證據事後重建；R005在執行前凍結S01–S08並追加實際事件。','']
(root/'evidence/WORKFLOWS.md').write_text('\n'.join(overview),encoding='utf-8')
print(json.dumps({'markdown_sources':len(files),'HTML':'viewer/workflows.html','integrated_url':'http://127.0.0.1:8765/viewer/?view=workflow','initial_raws':len(initial),'targeted_raws':len(retry),'observed_cases':len(case_ids),'pose_reports':len(reports)}))
