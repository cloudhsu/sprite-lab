"""Append owner corrections; current disposition never rewrites past verdicts."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime,timezone
import hashlib,json
root=relocate(Path(__file__)).resolve().parents[1];r5=relocate(root/'evidence/experiments/R005');r6=relocate(root/'evidence/experiments/R006')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:
        if isinstance(v,str):f.write(v)
        else:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
now=datetime.now(timezone.utc).isoformat()
put(r5/'reviews/OWNER-V004-WRIST-002.md','''# 使用者否決V004腕掌轉向

回饋ID：FB-047｜日期：2026-11-18｜狀態：OWNER_REJECTED

> 正常人類的手也無法像R005/V004那樣轉

對象：網站R005-V004/NW/F05的局部空左手修正版。原使用者回饋討論空手，root按此上下文綁定，沒有虛構特定關節角度。使用者否決腕臂旋轉自然性；前次Astra的LEFT_SUPPORTED與「輪廓連續／腕姿改善」原稿保留，但不能當作人體可達性已通過。

這是新增一張實際使用者審圖、至少一項新否決（FOREARM_PALM_ROTATION_IMPLAUSIBLE）。V004撤出修正候選，僅保留失敗案例。可重組／ROI外不變為機械事實，不構成解剖驗收。
''')
put(r6/'reviews/OWNER-AB-FREE-HANDS-001.md','''# 使用者群組否決：R006 A/B的空手

回饋ID：FB-048｜日期：2026-11-18｜狀態：OWNER_REJECTED_FREE_HANDS

> R006 A/B非持劍手手掌都是錯的,那個手指角度,是屬於右手手掌,不是左手

回饋時網站僅展示R006-A-V001與R006-B-V001，各NW F03/F05兩格。按「A/B…都是」綁定當時可見的4格，這是**1次群組回饋，涵蓋4張圖**，不是4次獨立人工審查事件。若後續範圍有澄清，追加紀錄；不擴張到當時未展示的A02 raw。

4格空手均判WRONG_HANDEDNESS_FREE_LEFT，使用者指出指向屬右掌。Astra原UNKNOWN逐字保留；目前使用者否決是新層級的處置，不能回寫成原已抓到。四格均撤出可驗收候選，留作失敗對照。

此回饋亦使仍在排隊的舊手部提示詞不適用。當前已開始呼叫允許完成並保存精確來源，未開始者由runtime/generation-hold.json阻擋，未呼叫不計生成失敗。
''')
owner_record={'id':'OWNER-AB-FREE-HANDS-001','created_at_utc':now,'feedback_events':1,
 'scope_basis':'Grouped owner rejection of all four currently displayed A/B V001 frames; no per-image independent review events inferred.',
 'cases':[{'case_id':f'R006-{m}-V001-NW-{f}','status':'REJECTED','issue_code':'WRONG_HANDEDNESS_FREE_LEFT'} for m in ['A','B'] for f in ['F03','F05']],
 'covered_unique_images':4,'issues_per_covered_image':1,'unpublished_A02_raw_not_in_scope':True}
put(r6/'reviews/owner-review.json',owner_record)
catalog_path=root/'viewer/catalog.json';old=catalog_path.read_bytes()
put(r6/'history/catalog'/('before-owner-anatomy-'+hashlib.sha256(old).hexdigest()+'.json'),json.loads(old))
catalog=json.loads(old)
for v in catalog['versions']:
    if v['id']=='R005-V004':
        v['status']='OWNER_REJECTED';v['owner_acceptance']='REJECTED';v['label']='R005-V004 · 使用者否決／左腕掌旋轉不合理'
        v['directions']['NW']['note']='V004局部修正仍被使用者否決：手掌與前臂轉向不自然。先前AI改善判斷撤回；本版只留失敗追溯。'
        f=v['directions']['NW']['frames'][1];f['verdict']='使用者否決／腕掌旋轉不合理';f['note']='接線連續、手別有支持，仍不能證明人體可達。原始審查與新否決均保留。'
        f['sources'].append({'label':'V004新使用者否決','path':'../evidence/experiments/R005/reviews/OWNER-V004-WRIST-002.md'})
    if v['id'] in ['R006-A-V001','R006-B-V001']:
        v['status']='OWNER_REJECTED';v['owner_acceptance']='REJECTED';v['label']+='／空手被使用者否決'
        d=v['directions']['NW'];d['status']='OWNER_REJECTED';d['note']='使用者明確指出空手的掌指方向屬右手、應為左手。F03/F05皆否決；原UNKNOWN為漏判紀錄，非合格。'
        for f in d['frames']:
            f['verdict']='使用者否決／空左手誤畫右掌';f['note']='掌指角度被使用者指出屬右手。原AI未判出明確錯側，保留漏檢與後續更正。'
            f['sources'].append({'label':'使用者對A/B空手的群組否決','path':'../evidence/experiments/R006/reviews/OWNER-AB-FREE-HANDS-001.md'})
catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for r,event in [(r5,{'event_id':'FB-047','status':'OWNER_REJECTED_V004_ROTATION'}),(r6,{'event_id':'FB-048','status':'OWNER_REJECTED_ALL_VISIBLE_AB_FREE_HANDS'})]:
    with (r/'workflow-events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'timestamp_utc':now,'step':'S07','origin':'USER_HUMAN',**event},ensure_ascii=False)+'\n')
with (root/'evolution.jsonl').open('a',encoding='utf-8') as f:
    f.write(json.dumps({'event_id':'EV-023','recorded_at_utc':now,'type':'OWNER_REJECTS_REPAIRED_WRIST_AND_AB_FREE_HANDS',
      'corrections':['FB-047','FB-048'],'past_AI_support_withdrawn_as_acceptance':True,
      'new_generation_held_pending_full_rotation_contract':True,'skill_files_modified':False},ensure_ascii=False)+'\n')
print('Current rejection overlays applied; historical raw/reviews unchanged.')
