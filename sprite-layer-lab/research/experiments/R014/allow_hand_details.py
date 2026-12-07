from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
jobs=[f'R014-NW-{role}-HAND-DETAIL-A01' for role in ['RIGHT','LEFT']]
assert len(list((r/'attempts').glob('*/request.json')))==4
prompt=r/'attempts'/jobs[0]/'prompt.txt';old=prompt.read_bytes();(r/'history'/('RIGHT-hand-prompt-before-guard-wording-'+hashlib.sha256(old).hexdigest()+'.txt')).write_bytes(old)
text=old.decode('utf-8').replace('The guard,grip,pommel and blade stay on ONE straight central axis in each tile.','Keep the blade centerline,handle centerline and any visible pommel center collinear. The short crossguard spans the blade;keep its midpoint fixed at the blade root and preserve its projected angle.')
assert text!=old.decode('utf-8');prompt.write_text(text,encoding='utf-8')
review=r/'reviews/ASTRA-hand-detail-preflight.md';review.write_text('''# R014高解析手部來源試產前複核

日期：2026-11-20｜審查：同一Astra｜狀態：MODEL_TRIAL_ALLOWED，限第5/6次各一張

實看兩張target與契約，LEFT-F03指面重疊、RIGHT-F02/03/04拳形含混，符合介入理由，雙側均禁止強露拇指。RIGHT的guard句已在送出前更正為blade/handle/pommel中心共線、crossguard橫跨刃且中點固定，避免把橫護手畫縱向。原未送出prompt按hash保留。

RIGHT target有真紫污染；採用只限hand/hilt，不能整張換袖刃來掩蓋。回圖逐格先辨掌背/虎口/指序，再逆映射查腕口、刃根及複影；未知照列。F06如用F05 bodyhold，LEFT新圖僅診斷不採用。
''',encoding='utf-8')
proof=r/'contracts/hand-detail-model-trial-preflight.json';proof.write_text(json.dumps({'status':'MODEL_TRIAL_ALLOWED','recorded_at_utc':datetime.now(timezone.utc).isoformat(),
 'review':review.relative_to(p).as_posix(),'review_sha256':sha(review),'jobs':jobs,'prompt_hashes':{name:sha(r/'attempts'/name/'prompt.txt') for name in jobs},
 'contract_sha256':sha(r/'contracts/hand-detail-intervention-v1.json'),'round_call_numbers':[5,6],'round_cap':8},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
holdpath=p/'runtime/generation-hold.json';old=holdpath.read_bytes();(r/'history'/('hold-before-details-'+hashlib.sha256(old).hexdigest()+'.json')).write_bytes(old);hold=json.loads(old)
hold['allowed_trial_jobs'].pop('R014-NW-RIGHT-CONTEXT-A02',None)
hold.setdefault('completed_trial_jobs',[]).append('R014-NW-RIGHT-CONTEXT-A02')
for name in jobs:hold['allowed_trial_jobs'][name]={'preflight':proof.relative_to(p).as_posix(),'preflight_sha256':sha(proof)}
holdpath.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
queue=r/'contracts/hand-detail-queue.json';queue.write_text(json.dumps({'jobs':jobs,'same_session_serial':True},indent=2)+'\n',encoding='utf-8')
print('Two hand-detail trials released;calls5and6of8,nootherjobsreleased.')
