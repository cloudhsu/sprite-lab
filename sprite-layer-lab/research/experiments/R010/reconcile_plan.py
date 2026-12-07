"""Integrate review changes into live planning authorities; preserve old bytes."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2]
def revise(path,new):
 old=path.read_bytes();data=new.encode('utf-8')
 if old==data:return
 dest=r/'history'/(path.stem+'-'+hashlib.sha256(old).hexdigest()+path.suffix)
 dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():dest.write_bytes(old)
 path.write_bytes(data)
catalogpath=p/'action-catalog.json';c=json.loads(catalogpath.read_text(encoding='utf-8'))
c['version']=2;c['readable_plan']='ACTION_PRODUCTION_PLAN.md'
orders={'atk01':1,'atk02':2,'atk03':3,'idle':4,'move':5,'dash':6,'cast':7,'hurt':8}
for action in c['actions']:
 action['production_order']=orders[action['id']]
 if action['id']=='idle':action.update({'anchor_preparation_milestone':'M0','full_loop_delivery_milestone':'M4'})
 if action['id']=='cast':action['purpose']='Right hand keeps holding the sword; anatomically LEFT hand casts without holding a prop. Preparation, release and recovery; gestures, spell type and frame count fixed in its future contract. Magic VFX separate from character.'
c['production_order_note']='production_order sorts complete action-set delivery: atk01,atk02,atk03,idle,move,dash,cast,hurt. Only idle anchor preparation begins concurrently in M0; its full loop does not block atk01.'
c['combo']['atk01_standalone_timing_ms']=745;c['combo']['transition_extra_frame_cells']=None
revise(catalogpath,json.dumps(c,ensure_ascii=False,indent=2)+'\n')
planpath=p/'EXPERIMENT_PLAN.md';t=planpath.read_text(encoding='utf-8')
t=t.replace('版本：0.12｜','版本：0.13｜',1)
t=t.replace('用途：用少量困難格判斷方法是否值得擴大','用途：安排代表格試驗、atk01八方向及後續全動作製作',1)
marker='## 當前決定與後續範圍（2026-11-19）'
new='''## 全動作安排（FB-052～054，2026-11-19）

本次先排規劃，生成0。現有揮劍定名atk01；後續idle（idel別名）、move、dash、atk02／atk03可接三段攻擊、cast、hurt，各按八方向安排。清單／順序權威是[action-catalog.json](action-catalog.json)，跨動作閱讀安排是[ACTION_PRODUCTION_PLAN.md](ACTION_PRODUCTION_PLAN.md)，不另外複製各格相位規格。

製作先完成atk01的NW八格再其餘七方向，接著atk02／03連段，再完成idle循環、move／dash、cast／hurt。idle起終錨點在M0並行，不等完整待機集才做atk01。cast先定右手持劍、左手不持物施法；其餘未定幀數／手勢／玩法窗口在對應契約再定，不攔住前階段。

8動作×8方向是64段方向動畫；目前只有atk01確定每方向8格、共64邏輯格。其他動作總格數未知，連段補格另計。保留atk01既有單段回收尾格，連段另由隨揮／接點銜接，不在每段間回idle。

[R010實際步驟](evidence/experiments/R010/WORKFLOW.md) · [實際準備度](evidence/experiments/R010/READINESS.md)。以下原有單格→64格範圍專指atk01，歷史內容保持當時語境。

'''
if '## 全動作安排' not in t:t=t.replace(marker,new+marker,1)
revise(planpath,t)
entrypath=p/'00_START_HERE.md';t=entrypath.read_text(encoding='utf-8')
t=t.replace('版本：0.10｜','版本：0.11｜',1)
marker='先看[單格NW/F05八步說明]'
insert='當前新增：[全動作製作規劃](ACTION_PRODUCTION_PLAN.md)，依使用者要求先安排idle、move、dash、atk01／02／03、cast、hurt及三段銜接。本輪R010只做規劃／盤點，生成0；[統一HTML最前方](http://127.0.0.1:8765/viewer/?view=workflow)可閱讀。下一個實作里程碑仍是目前atk01的NW完整八格，再完成其餘七方向。\n\n'
if '當前新增：[全動作製作規劃]' not in t:t=t.replace(marker,insert+marker,1)
revise(entrypath,t)
evpath=p/'evolution.jsonl';rows=[json.loads(l) for l in evpath.read_text(encoding='utf-8').splitlines() if l.strip()]
if not any(x['event_id']=='EV-029' for x in rows):
 ev={'event_id':'EV-029','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'OWNER_EXPANDS_ACTION_SCOPE_AND_REQUESTS_PLANNING_FIRST','round':'R010','feedback':['FB-052','FB-053','FB-054'],'actions':['idle','move','dash','atk01','atk02','atk03','cast','hurt'],'scope':'8directions per action;64directional clips, total sprite cells unknown','generation_calls':0,'current_next_implementation':'M0baseline then M1atk01 NW8','record':'ACTION_PRODUCTION_PLAN.md','frozen_rounds_modified':False}
 with evpath.open('a',encoding='utf-8') as f:f.write(json.dumps(ev,ensure_ascii=False)+'\n')
print('Reviewed plan order/cast clarified; current plan0.13/entry0.11 and EV-029 updated. Image calls0.')
