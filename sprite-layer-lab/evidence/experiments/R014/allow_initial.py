"""Permit only the two hash-bound, actually reviewed R014 initial jobs."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
review='''# R014 guide 實圖複核

日期：2026-11-20｜審查：沿用 astra_art_review｜來源：本輪代理回覆，非使用者接受

MODEL_TRIAL_ALLOWED，限 R014 NW atk01 初輪 BODY、RIGHT 各一張六相位 atlas。實看四張導引及兩份契約，F02抬肘、F03握點過頭、F04前膝高抬、F05前踏主斬、F06隨揮與F07回收均可區分；完整RIGHT中F01/F07有垂劍，合體可被遮。

關鍵風險：F03空左手幾乎沿前臂方向，指群互遮；RIGHT導引握拳很小，回圖須以放大原生指形及可信握手參照判側。F02/03/04/07有實際前景交接，不可整臂硬塞後或把3D外框當硬剪刀。F04–F05–F06要用沿用正式F05實播檢查尺寸、刀尖軌跡、前腳落點。

本輪只允許首輪2次；其他修正須看實際缺陷及新的定向契約，不會自動釋放其餘6次上限。
'''
path=r/'reviews/ASTRA-guide-preflight.md';path.parent.mkdir(parents=True,exist_ok=True);path.write_text(review,encoding='utf-8')
jobs=json.loads((r/'contracts/initial-queue.json').read_text(encoding='utf-8'))['jobs']
proof=r/'contracts/initial-model-trial-preflight.json'
proof.write_text(json.dumps({'status':'MODEL_TRIAL_ALLOWED','recorded_at_utc':datetime.now(timezone.utc).isoformat(),
 'review':{'path':path.relative_to(p).as_posix(),'sha256':sha(path)},'only_jobs':jobs,
 'prompt_hashes':{name:sha(r/'attempts'/name/'prompt.txt') for name in jobs},'contract_sha256':sha(r/'contracts/production-v1.json'),
 'no_full_art_acceptance':True},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
holdpath=p/'runtime/generation-hold.json';old=holdpath.read_bytes();(r/'history').mkdir(exist_ok=True)
(r/'history'/('hold-before-initial-'+hashlib.sha256(old).hexdigest()+'.json')).write_bytes(old)
hold=json.loads(old)
for name in jobs:hold.setdefault('allowed_trial_jobs',{})[name]={'preflight':proof.relative_to(p).as_posix(),'preflight_sha256':sha(proof)}
holdpath.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Exactly2initialjobs released under active global hold;later calls remain held.')
