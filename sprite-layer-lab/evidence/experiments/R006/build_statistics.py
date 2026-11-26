"""Readable statistics from retained calls/checks/reviews, with changing snapshots."""
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,text):
    if p.exists() and p.read_text(encoding='utf-8')!=text:
        dest=root/'history/statistics'/(p.stem+'-'+sha(p)+p.suffix);dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists():dest.write_bytes(p.read_bytes())
    p.write_text(text,encoding='utf-8')
contract=json.loads((root/'contracts/ab-v1.json').read_text(encoding='utf-8'))
initial=set(contract['initial_job_order']);calls=[]
for p in sorted((root/'attempts').glob('*/execution.json')):
    data=json.loads(p.read_text(encoding='utf-8'));case=p.parent.name
    calls.append({'case':case,'method':case.split('-')[1],'initial':case in initial,
                  'returned':(p.parent/'raw.png').exists(),'elapsed_seconds':data.get('elapsed_seconds'),
                  'exit_code':data.get('exit_code'),'sha256':sha(p.parent/'raw.png') if (p.parent/'raw.png').exists() else None})
observations={}
for p in (root/'observations/raw').glob('*.json'):
    data=json.loads(p.read_text(encoding='utf-8'))
    for case in data.get('cases',[data]):
        if case.get('case_id') and case.get('points'):observations[case['case_id']]=case
geometry={p.parent.name:json.loads(p.read_text(encoding='utf-8')) for p in (root/'checks/pose').glob('*/report.json')}
axes={p.parent.name:json.loads(p.read_text(encoding='utf-8')) for p in (root/'checks/pose').glob('*/weapon-axis.json')}
qcfiles=sorted((root/'checks').glob('technical-*/report.json'))
qc=json.loads(qcfiles[-1].read_text(encoding='utf-8')) if qcfiles else None
final_reviews=[]
for p in sorted((root/'reviews').glob('ASTRA-final-*.json')):
    data=json.loads(p.read_text(encoding='utf-8'));final_reviews.append({'file':p.relative_to(root).as_posix(),'data':data})
latest_revision=max((int(p.name.rsplit('V',1)[1]) for p in (root/'composites').glob('R006-*-V*')),default=0)
frames=[]
for method in ['A','B']:
    version=f'R006-{method}-V{latest_revision:03}'
    for frame in ['F03','F05']:
        case_id=version+'-NW-'+frame
        matches=[c for r in final_reviews for c in r['data'].get('cases',[]) if c['case_id']==case_id]
        review=matches[-1] if matches else None
        frames.append({'case':case_id,'method':method,'frame':frame,
                       'visual_status':review.get('overall','NOT_REVIEWED') if review else 'NOT_REVIEWED',
                       'review':review,'user_human_status':'NOT_REVIEWED'})
now=datetime.now(timezone.utc).isoformat()
owner_path=root/'reviews/owner-review.json'
owner=json.loads(owner_path.read_text(encoding='utf-8')) if owner_path.exists() else None
owner_cases={c['case_id']:c for c in owner['cases']} if owner else {}
for frame in frames:
    if frame['case'] in owner_cases:frame['user_human_status']='REJECTED'
report={'created_at_utc':now,'phase':'INITIAL_PLUS_BOUNDED_REPAIR_WORKING_RECORD','primary_final_denominator_per_method':2,
        'latest_revision':latest_revision,'calls':calls,'latest_final_visual_reviews':frames,
        'raw_geometry':{k:v['status'] for k,v in geometry.items()},
        'raw_weapon_axis':{k:v['status'] for k,v in axes.items()},
        'automatic_QC_report':qcfiles[-1].relative_to(root).as_posix() if qcfiles else None,
        'final_visual_review_files':[r['file'] for r in final_reviews],
        'actual_user_human_review':{'reviewed_images':owner['covered_unique_images'] if owner else 0,
          'feedback_events':owner['feedback_events'] if owner else 0,
          'issue_instances':len(owner_cases) if owner else None,
          'distinct_issue_types':1 if owner else None,
          'status':'GROUP_REJECTED' if owner else 'NOT_REVIEWED',
          'group_review_not_independent_per_image_events':bool(owner)},
        'cost':{'money':None,'reason':'Provider does not expose billed cost or backing image model'},
        'source_vs_final_and_AI_vs_human_separate':True}
md=['# R006：分層A／整圖B統計','',f'文件ID：DOC-R006-STATISTICS｜狀態：工作紀錄｜更新UTC：{now}',
    '', '主要分母為每方法F03/F05共2張最終格。初輪與修正、工具返回與美術品質、原始來源與合成格、AI審圖與使用者人工均分開。樣本很小，沒有一般成功率或優勝者結論。',
    '', '## 呼叫與投入','', '| 方法 | 初輪回圖/呼叫 | 修正回圖/已完成呼叫 | 累計未回圖 | 累計生成秒 | 每格總上限 |',
    '| --- | --- | --- | --- | --- | --- |']
for method in ['A','B']:
    cs=[c for c in calls if c['method']==method];a=[c for c in cs if c['initial']];b=[c for c in cs if not c['initial']]
    md.append(f'| {method} | {sum(c["returned"] for c in a)}/{len(a)} | {sum(c["returned"] for c in b)}/{len(b)} | {sum(not c["returned"] for c in cs)} | {sum(c["elapsed_seconds"] or 0 for c in cs):.1f} | 3 calls（含初輪） |')
md+=['', '未完成的排隊/執行中呼叫不算失敗；未回圖屬操作結果，不能當成解剖不合格。生成秒為執行記錄的序列耗時，沒有計入主代理文件/審查工時；費用與底層影像模型未公開。',
     '', '## 初輪最終可見品質（固定保留）','', '| 方法 | 審查格數 | PASS | FAIL | REVIEW |', '| --- | --- | --- | --- | --- |']
initial_review=next((r['data'] for r in final_reviews if r['file'].endswith('ASTRA-final-initial.json')),None)
for method in ['A','B']:
    cases=[c for c in (initial_review or {}).get('cases',[]) if c['case_id'].startswith('R006-'+method+'-V001')]
    count=Counter(c['overall'] for c in cases);md.append(f'| {method} | {len(cases)}/2 | {count["PASS"]} | {count["FAIL"]} | {count["REVIEW"]} |')
md+=['', '初輪A/F03確認劍尖裁切及跨格體型不一致；其餘三格尚有空手手別與武器軸不確定。REVIEW不算成功，也不硬算失敗。此表是Astra的可見圖審查，不是使用者驗收。',
     '', f'## 目前最新合成V{latest_revision:03}的可見審查','', '| 方法/格 | AI視覺結果 | 使用者人工 |', '| --- | --- | --- |']
for row in frames:md.append(f'| {row["method"]}/{row["frame"]} | {row["visual_status"]}（歷史AI判讀） | {row["user_human_status"]} |')
if owner:
    md+=['','**目前處置：A/B初輪四格均遭使用者否決。** 使用者指出非持劍手掌指方向屬右手，應為左手。AI原UNKNOWN不能當可驗收候選；原稿保留為漏檢。新生成暫停，先補完整腕掌／前臂旋轉契約。',
         '', '[使用者群組回饋與範圍](reviews/OWNER-AB-FREE-HANDS-001.md)。這是1次群組回饋涵蓋4張圖，缺陷類型1種、逐圖實例4項，不是4次獨立審查事件。']
md+=['', '## 原圖檢查（含修正、各路分開）','', '| Case | Astra原圖 | 標點推導幾何 | 柄尾→護手→尖端 |', '| --- | --- | --- | --- |']
for call in calls:
    cid=call['case'];md.append(f'| {cid} | {observations.get(cid,{}).get("visual_verdict","NOT_REVIEWED")} | {geometry.get(cid,{}).get("status","NOT_CHECKED")} | {axes.get(cid,{}).get("status","NOT_CHECKED")} |')
md+=['', '原圖幾何結果保留在對位前；程式計算依賴Astra提供的實圖標點，**不是自動骨架偵測**。圖像肩甲/鞋底代理也不等於真骨關節/地面接觸。幾何REVIEW可能來自遮擋或非盲觀測，不等於新增缺陷。已知相機與3D段方向的條件長度估計各存MEASUREMENT.md；q<0.25不報可靠等效長度。',
     '', '## 程式自動QC','']
if qc:
    md += [f'本次來源/合成唯一PNG {len(qc["images"])}張；至少一個旗標的唯一圖片 {qc["flagged_unique_images"]}張。相同hash的重複版本以alias保留，不重算主要圖片分母。',
           '', '| 檢查 | 唯一PNG分母 | 有旗標的圖片 | 程式退出碼 |', '| --- | --- | --- | --- |']
    for check in qc['QC']:md.append(f'| {check["mode"]} | {check["unique_images_checked"]} | {len(check["flagged_image_sha256"])} | {check["exit_code"]} |')
    md+=['',f'[完整QC、設定hash、原始log與精確工具來源核對]({report["automatic_QC_report"]})。邊緣啟發式旗標需另複核；非零退出碼保留，不能寫成全通過。程式「執行幾次」與「幾張圖有問題」分開，未把同一旗標重跑灌成新缺陷。']
else:md+=['尚未執行，不填零問題。']
md+=['', '## 人工／AI發現與重複問題','',
     ('- 使用者本人：1次群組回饋涵蓋目前A/B共4張最終圖，均指出空左手誤畫右掌。4個逐圖實例、1個缺陷類型；不是4次獨立人工事件。R005另有V003與V004否決，不混入本輪。' if owner else '- 使用者本人：R006尚未審查，已審圖數0；問題數為未評估，不能填0個問題。R005人工回饋另記。'),
     '- Astra原圖：每張來源獨立審查；左右手證據與腕臂自然度分開。空手可見但拇指/虎口不清是未確定，不能因接左肩就當左手。',
     '- Astra最終圖：每方法每階段最多2張。A的完整來源能額外看到隱藏部分，這些來源問題另列，不灌成最終缺陷。B被遮骨長與手形無證據則保持未知。',
     '- 初輪最終A/F03的劍尖裁切可由合成器像素流失與視覺同時發現；它是一項實體缺陷、多個detector。體型不一致為另一項。',
     '- 自動QC用imageSHA＋configSHA＋issue code去重；跨路合併時須對應相同物理缺陷，不直接把所有數字相加。完整機器記錄保留未合併證據。',
     '', '## 效益的可用結論','',
     '目前可量化呼叫投入、局部重畫範圍、原圖幾何與最終可見缺陷；不能用工具便宜或外觀較好，跳過未知手別。合格格/呼叫要在所有適用關卡通過後才有意義；目前沒有使用者接受的完整人物格，不報生產成功率。',
     '', '[實驗逐步流程](WORKFLOW.md) · [初輪最終審查](reviews/ASTRA-final-initial.md) · [有限修正契約](contracts/repair-v2.json) · [原始事件](workflow-events.jsonl)','']
save(root/'statistics.json',json.dumps(report,ensure_ascii=False,indent=2)+'\n');save(root/'STATISTICS.md','\n'.join(md))
print(json.dumps({'completed_calls':len(calls),'latest_revision':latest_revision,'primary_frames_per_method':2}))
