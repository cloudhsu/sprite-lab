from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
text='''# R014實際回圖審查與上下文介入

日期：2026-11-20｜審查：同一Astra｜維護：root｜接受：使用者尚未審圖

BODY A01：F04抬膝／F06前踏／F07收腳可分；F06空手最清楚，F02/F04拇指分叉可見，F01/F03/F07手別UNKNOWN。每鞋原生解析度有限，配對判讀保留。alpha檢查顯示遠於實色區4px最高4/255，深淺底無大片灰雲，不做大幅侵蝕。

RIGHT A01：同格alpha≥160的整件高度，F01/02/03/04/06/07為327/248/269/258/220/304px；guide為144/133/131/151/87/133，比例1.71–2.53。F03上臂近直立變屈曲、F04肩甲在護臂與深袖間，尺寸／肘形／裝備FAIL，不能靠一個scale與translation救回。

Astra原建議：「第3call做『整身上下文FULL六格』作新的可見成品路徑；保留原兩atlas失敗與F05原圖、F08共用。先實播F04→F05→F06及F07→F08；FULL只能給可見層，隱藏完整右臂/劍仍缺正式2D來源，分項標未知／缺件，不能宣告原凍結分層契約已過。若完整隱藏層是交付必需，再以通過的FULL當位置/材質對照，補局部右臂專用work單元。」

root依已授權NW8範圍執行一次新上下文試產；不是使用者接受，也不改原criterion。
'''
review=r/'reviews/ASTRA-initial-atlas-and-context.md';review.write_text(text,encoding='utf-8')
job=r/'attempts/R014-NW-FULL-CONTEXT-A01';assert len(list((r/'attempts').glob('*/request.json')))==2
proof=r/'contracts/context-model-trial-preflight.json';proof.write_text(json.dumps({'status':'MODEL_TRIAL_ALLOWED','recorded_at_utc':datetime.now(timezone.utc).isoformat(),
 'review':review.relative_to(p).as_posix(),'review_sha256':sha(review),'job':job.name,'prompt_sha256':sha(job/'prompt.txt'),'contract_sha256':sha(r/'contracts/context-intervention-v1.json'),
 'round_call_number':3,'round_cap':8,'scope':'one completecontext trial only'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
holdpath=p/'runtime/generation-hold.json';old=holdpath.read_bytes();(r/'history'/('hold-before-context-'+hashlib.sha256(old).hexdigest()+'.json')).write_bytes(old)
hold=json.loads(old)
for name in ['R014-NW-BODY-ATLAS-A01','R014-NW-RIGHT-ATLAS-A01']:
 hold['allowed_trial_jobs'].pop(name,None)
 if name not in hold.setdefault('completed_trial_jobs',[]):hold['completed_trial_jobs'].append(name)
hold['allowed_trial_jobs'][job.name]={'preflight':proof.relative_to(p).as_posix(),'preflight_sha256':sha(proof)}
holdpath.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (r/'WORKFLOW.md').open('a',encoding='utf-8') as f:f.write('\n\nS03–S05實測：BODY與RIGHT各回圖一張，1536×1024真RGBA。BODY姿勢可分但三格左手別UNKNOWN；RIGHT獨立部件被放大1.71–2.53倍並改肘形／加肩甲，原位V001八格組合保留為FAIL，不逐骨縮放。灰霧疑慮經真alpha深淺底排除大片可見雲，保留alpha微值。S06：按Astra實圖建議，改做一次整身上下文FULL六格；完整隱藏2D部件仍另列缺件，不以可見拆層冒充原完整層契約通過。\n\n[初輪複核](reviews/ASTRA-initial-atlas-and-context.md) · [失敗八格](previews/R014-V001/NW-contact-light.png) · [介入契約](contracts/context-intervention-v1.json)。\n')
print('One FULLcontext trial released;call3of8;initial isolated-arm failure retained.')
