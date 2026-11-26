from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
review=r/'reviews/ASTRA-keyed-right-preflight.md';review.write_text('''# R014第4call實際靶圖複核

日期：2026-11-20｜審查：沿用Astra｜狀態：MODEL_TRIAL_ALLOWED，限此介入一次

實際靶圖在六格都保留洋紅BODY與雙肩甲，完整右袖、握手及劍畫在前方。F01/F07垂刃與F06穿越身體部位可追查。去色後逐格檢查指縫、護手、刃尖、肩端深淺底；若紫衣、殘墨、缺指或短刃，該格不放行。正式貼回仍依F02/03/04/07前後交錯。FULL只作體型／風格對照，未證右手側別或尺度。

FULL初輪另外問題：F01/F07露出原guide應遮的拳劍，F06雙手接近；全圖登錄不能修好。八格後右踝世界座標相同，允許試共用尺度與各格整人平移，但鞋跟代理不等於真踝或承重。
''',encoding='utf-8')
job=r/'attempts/R014-NW-RIGHT-CONTEXT-A02';assert len(list((r/'attempts').glob('*/request.json')))==3
proof=r/'contracts/keyed-right-model-trial-preflight.json';proof.write_text(json.dumps({'status':'MODEL_TRIAL_ALLOWED','recorded_at_utc':datetime.now(timezone.utc).isoformat(),
 'review':review.relative_to(p).as_posix(),'review_sha256':sha(review),'job':job.name,'prompt_sha256':sha(job/'prompt.txt'),
 'contract_sha256':sha(r/'contracts/keyed-right-intervention-v1.json'),'round_call_number':4,'round_cap':8},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
holdpath=p/'runtime/generation-hold.json';old=holdpath.read_bytes();(r/'history'/('hold-before-keyed-'+hashlib.sha256(old).hexdigest()+'.json')).write_bytes(old);hold=json.loads(old)
hold['allowed_trial_jobs'].pop('R014-NW-FULL-CONTEXT-A01',None)
hold.setdefault('completed_trial_jobs',[]).append('R014-NW-FULL-CONTEXT-A01')
hold['allowed_trial_jobs'][job.name]={'preflight':proof.relative_to(p).as_posix(),'preflight_sha256':sha(proof)}
holdpath.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Call4of8 released,onekeyedcompleteRIGHTcontexttrial.')
