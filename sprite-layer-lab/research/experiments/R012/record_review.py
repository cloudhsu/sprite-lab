"""Keep the new owner correction tied to the frozen old art, with no generation."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def revise(path,text):
 old=path.read_bytes();new=text.encode('utf-8')
 if old==new:return
 dest=r/'history'/(path.stem+'-'+sha(path)+path.suffix);dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():dest.write_bytes(old)
 path.write_bytes(new)
path=p/'METHOD.md';t=path.read_text(encoding='utf-8').replace('版本：0.15｜','版本：0.16｜',1)
t+='\n\n## 0.16 左右鞋本體與成對辨識\n\nFB-057補出R009-V002兩靴看起來都像左鞋。成對外觀FAIL，各靴鞋楦側別UNKNOWN，後靴不得當RIGHT通過。左右腿接點、檔名、鞋尖朝向或可重播不能代替鞋型側別。下一次導引須標各腳局部軸、拇趾側／第五趾側、內足弓、跟中心與踝軸，先驗一左一右本體再投影，不能只加L/R字樣或鏡像2D鞋補證。足部本體／成對、接腿位置、朝向／投影、脛踝可達性、尺度、接縫與落足分項記錄，raw與成品均須看。此輪只診斷，不重設R009兩次重產上限。[查核](evidence/experiments/R012/BOOT_PAIR_REVIEW.md)。\n' if '## 0.16 ' not in t else ''
revise(path,t)
path=p/'ANIMATION_REVIEW.md';t=path.read_text(encoding='utf-8').replace('版本：1｜','版本：1.1｜',1)
if 'FB-057' not in t:t+='\n\nFB-057新增：左右鞋成對／內外側／拇趾側與投影分項檢查，原R009-V002成對外觀FAIL／各鞋側別UNKNOWN，不得以接到正確腿當鞋型通過。[原始判讀](evidence/experiments/R012/BOOT_PAIR_REVIEW.md)。\n'
revise(path,t)
path=p/'ACTION_PRODUCTION_PLAN.md';t=path.read_text(encoding='utf-8').replace('版本：1.2｜','版本：1.3｜',1).replace('靴型／投影、RIGHT刃柄軸','靴型／左右鞋成對／投影、RIGHT刃柄軸',1);revise(path,t)
path=p/'EXPERIMENT_PLAN.md';t=path.read_text(encoding='utf-8').replace('版本：0.14｜','版本：0.15｜',1).replace('[METHOD.md](METHOD.md) 0.15','[METHOD.md](METHOD.md) 0.16',1)
if 'R012補記' not in t:t=t.replace('## 每階段可見','## R012補記左右鞋配對（FB-057）\n\n原R009-V002雙靴成對外觀遭使用者否決；兩靴像素側別UNKNOWN，不當RIGHT通過。先補有內外側差異的足部導引。本輪產圖0，不重設R009兩次上限；原主斬動作正評保留。[查核](evidence/experiments/R012/BOOT_PAIR_REVIEW.md)。\n\n## 每階段可見',1)
revise(path,t)
path=p/'viewer/catalog.json';catalog=json.loads(path.read_text(encoding='utf-8'));v=next(v for v in catalog['versions'] if v['id']=='R009-V002');v['label']='R009-V002 · 使用者否決雙靴左右腳／歷史失敗診斷'
f=v['directions']['NW']['frames'][0];f['verdict']='使用者否決左右鞋配對／鞋楦側別UNKNOWN／投影FAIL';f['note']='FB-057：兩靴看起來都像左鞋；右鞋不能當RIGHT通過。本輪不重評主斬與雙手；來源純淨技術結果保留。'
f['sources'].append({'label':'左右鞋新增回饋原話','path':'../evidence/decisions/FB-057-boot-pair-sidedness.md'})
revise(path,json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
def evidence(path,kind):return {'path':path,'kind':kind}
event={'event_id':'R012-NW-F05-BOOT-PAIR-REVIEW-001','round_id':'R012','actor':'root + astra_art_review (owner wording retained)','action':'atk01','direction':'NW','frame':'F05','stage':'frame_review','execution':'DONE','verdict':'FAIL',
 'run_label':'R012／左右鞋回饋複查（原R009-V002）',
 'amends_subject':{'round':'R009','version':'R009-V002','artifact':'evidence/experiments/R009/composites/R009-V002/NW-F05.png','sha256':'d5a21cecb550276e5bbfdc73c10cf1922a5eb73a5064fd9630bb653a35759aa6'},
 'operation':'使用者指出原R009-V002兩靴都像左鞋；成對外觀FAIL，各靴鞋楦側別UNKNOWN，後靴不能當RIGHT通過。',
 'reason':'前次只查圓鞋頭、投影及接縫，漏了左右鞋楦配對。這是舊圖新增複查，沒有新人物圖；主斬與雙手不重評。',
 'inputs':[evidence('evidence/experiments/R009/composites/R009-V002/NW-F05.png','REVIEWED_OLD_ART'),evidence('evidence/experiments/R009/attempts/R009-NW-F05-BOOT-STYLE-A02/raw.png','AI_RAW'),evidence('evidence/experiments/R009/attempts/R009-NW-F05-BOOT-STYLE-A02/prompt.txt','PROMPT')],
 'outputs':[evidence('evidence/experiments/R012/BOOT_PAIR_REVIEW.md','REVIEW'),evidence('evidence/experiments/R012/reviews/ASTRA-boot-sidedness.md','AI_REVIEW')],
 'checks':[{'name':'左右鞋成對外觀','verdict':'FAIL','source':'evidence/decisions/FB-057-boot-pair-sidedness.md'},{'name':'各靴LEFT或RIGHT像素支持','verdict':'UNKNOWN','source':'evidence/experiments/R012/reviews/ASTRA-boot-sidedness.md'}],
 'owner_review':{'status':'REJECTED','scope':'FRAME','scope_label':'此格雙靴左右腳外觀；不重評主斬與雙手','source':'evidence/decisions/FB-057-boot-pair-sidedness.md'}}
target=r/'inputs/boot-pair-review-event.json';target.parent.mkdir(parents=True,exist_ok=True)
with target.open('x',encoding='utf-8') as f:json.dump(event,f,ensure_ascii=False,indent=2);f.write('\n')
sys.path.insert(0,str(p/'tools'));from record_workflow_step import record_event
result=record_event(p,event)
from build_stage_board import build
data=build(p)
old=next(x for x in data['runs'] if x['id']=='R009');amend=[x for x in old['records'] if x.get('event_id')==event['event_id']]
assert len(amend)==1 and amend[0]['owner_review']['status']=='REJECTED'
assert old['records'][-1]['verdict']=='FAIL' and data['summary']['accepted_completed_clips']==0 and not data['warnings']
(r/'checks').mkdir(exist_ok=True)
check={'status':'PASS','canonical_events':1,'amendment_visible_once':True,'subject_sha256':event['amends_subject']['sha256'],'owner_status':'REJECTED','owner_scope':'BOOT_PAIR_APPEARANCE_ONLY','anatomical_side':'UNKNOWN','new_image_calls':0}
(r/'checks/amendment-visibility.json').write_text(json.dumps(check,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
ep=p/'evolution.jsonl';rows=[json.loads(line) for line in ep.read_text(encoding='utf-8').splitlines() if line.strip()]
if not any(x['event_id']=='EV-033' for x in rows):
 record={'event_id':'EV-033','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'OWNER_REJECTS_BOOT_PAIR_SIDEDNESS_AND_REVIEW_GAP_CONFIRMED','feedback':['FB-057'],'round':'R012','subject':'R009-V002/NW/F05','method_version':'0.16','pair_readability':'FAIL','shoe_side':'UNKNOWN','new_image_calls':0,'record':'evidence/experiments/R012/BOOT_PAIR_REVIEW.md','frozen_art_changed':False}
 with ep.open('a',encoding='utf-8') as f:f.write(json.dumps(record,ensure_ascii=False)+'\n')
print(json.dumps({'status':result['status'],'amendment_visible_once':True,'image_calls':0}))
