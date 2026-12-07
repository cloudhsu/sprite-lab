"""Record the provisional idle count and current progress-view authority."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2]
def revise(path,text):
 old=path.read_bytes();new=text.encode('utf-8')
 if old==new:return
 dest=r/'history'/(path.stem+'-'+hashlib.sha256(old).hexdigest()+path.suffix);dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists():dest.write_bytes(old)
 path.write_bytes(new)
path=p/'action-catalog.json';catalog=json.loads(path.read_text(encoding='utf-8'));catalog['version']=3
catalog['source_feedback']=list(dict.fromkeys(catalog['source_feedback']+['FB-055']))
catalog['authority']='Action IDs, scope, production order and frame-count proposals. Actual execution/review facts come from per-round workflow events; atk01 phases from action-timeline.json.'
for a in catalog['actions']:
 a.pop('completed_approved_directions',None)
 if a['id']=='idle':a.update({'proposed_frame_count':3,'frame_count_status':'THREE_FRAME_TRIAL_PROPOSED_NOT_FINAL','trial_plan':'evidence/experiments/R011/IDLE_THREE_FRAME_TRIAL.md'})
catalog['current_generation_policy']='R011 builds the stage view and idle proposal; image calls0. Later production uses its own actual input contract; frozen R009 failed-trial limits are not reset.'
revise(path,json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
path=p/'ACTION_PRODUCTION_PLAN.md';text=path.read_text(encoding='utf-8').replace('版本：1.1｜','版本：1.2｜',1)
text=text.replace('格數待循環設計；PLANNED','先試3格，待實際循環判斷是否足夠；PLANNED',1)
text+='\n\n## 每階段可見與逐步保存（FB-055）\n\n從[製作進度](http://127.0.0.1:8765/viewer/?view=progress)依動作／方向／實驗／格／階段選取；[可見流程規則](WORKFLOW_VISIBILITY.md)說明每步的產物、紀錄與判讀。idle新增3格試案，不改atk01八格。實際完成／接受來自逐步事件與原始審閱，不由規劃索引猜測；此輪無新人物圖。\n' if '## 每階段可見' not in text else ''
revise(path,text)
path=p/'GOVERNANCE.md';text=path.read_text(encoding='utf-8').replace('版本：0.4｜','版本：0.5｜',1)
if '## 11.' not in text:text+='''
## 11. 可見階段與紀錄投影（FB-055）

共用階段名稱由workflow-stages.json維護。新增實際階段事件仍追加各輪workflow-events，不另維護一份手填進度；每筆保存執行狀態、檢查判讀、使用者接受及原始依據，並保留輸入／輸出當時bytes與hash。相同事件ID重送不可重複計數，衝突用新事件更正。已凍結輪次不再追加，補充另輪引用。

PRODUCTION_PROGRESS.md與viewer/progress.json是唯讀衍生視圖，不是第二個接受權威。舊紀錄不能冒充新格式逐步事件；匯入須標歷史範例／來源輪次與凍結hash。單格完成不能使整段完成，封存與機械重播不能使美術接受。原動作索引只管規劃，實際完整方向接受依明確整段審閱來源計數。

網頁不執行產圖或代替使用者審閱。團隊按已授權範圍繼續工作，不設逐階段使用者核准關卡；未定且影響後續的選擇再集中詢問。[使用方式與工具邊界](WORKFLOW_VISIBILITY.md)。
'''
revise(path,text)
path=p/'EXPERIMENT_PLAN.md';text=path.read_text(encoding='utf-8').replace('版本：0.13｜','版本：0.14｜',1).replace('[GOVERNANCE.md](GOVERNANCE.md) 0.4','[GOVERNANCE.md](GOVERNANCE.md) 0.5',1)
if 'idle三格試案' not in text:text=text.replace('## 全動作安排','## 每階段可見與idle三格試案（2026-11-19）\n\nidle先以3張來源姿勢試驗，待連播再決定，不作最終格數。R011只建置可見流程與記錄工具，產圖0。各輪逐步事件／收據同步呈現在同一viewer，歷史F05案例分開標示；[流程說明](WORKFLOW_VISIBILITY.md)。\n\n## 全動作安排',1)
revise(path,text)
path=p/'00_START_HERE.md';text=path.read_text(encoding='utf-8').replace('版本：0.11｜','版本：0.12｜',1)
if '最新可用檢視：' not in text:text=text.replace('當前新增：','最新可用檢視：[製作進度／依動作方向與階段看產物](http://127.0.0.1:8765/viewer/?view=progress)。[idle三格試案](evidence/experiments/R011/IDLE_THREE_FRAME_TRIAL.md)及[階段記錄流程](WORKFLOW_VISIBILITY.md)已建立；本輪無新人物圖。\n\n當前新增：',1)
revise(path,text)
ep=p/'evolution.jsonl';events=[json.loads(line) for line in ep.read_text(encoding='utf-8').splitlines() if line.strip()]
if not any(e['event_id']=='EV-031' for e in events):
 event={'event_id':'EV-031','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'OWNER_REQUESTS_STAGE_VISIBILITY_AND_IDLE_THREE_FRAME_TRIAL','feedback':['FB-055'],'round':'R011','idle_proposed_frames':3,'idle_final_frames':None,'image_calls':0,'record':'WORKFLOW_VISIBILITY.md','historical_frozen_rounds_modified':False}
 with ep.open('a',encoding='utf-8') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')
event={'event_id':'R011-IDLE-NW-DESIGN-001','round_id':'R011','actor':'root','action':'idle','direction':'NW','frame':'CLIP','stage':'design','execution':'PLANNED','verdict':'REVIEW',
       'operation':'依使用者建議建立idle三張來源姿勢的試驗提案，尚未產圖。','reason':'先試基本持劍、吸氣微抬、吐氣回落；是否足夠留待實際連播。atk01基準修正與NW八格仍先執行。',
       'inputs':[{'path':'evidence/decisions/FB-055-stage-visibility.md','kind':'OWNER_REQUEST'},{'path':'action-catalog.json','kind':'PLAN_INDEX'}],
       'outputs':[{'path':'evidence/experiments/R011/IDLE_THREE_FRAME_TRIAL.md','kind':'DESIGN_PROPOSAL'}],
       'checks':[{'name':'三格循環自然度','verdict':'NOT_RUN'}],'owner_review':{'status':'NOT_REVIEWED','source':None}}
target=r/'inputs/idle-design-event.json';target.parent.mkdir(parents=True,exist_ok=True)
with target.open('x',encoding='utf-8') as f:json.dump(event,f,ensure_ascii=False,indent=2);f.write('\n')
print('idle3 proposed; current plan/governance updated; real design event prepared, image calls0.')
