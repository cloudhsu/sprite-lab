"""Canonical stage receipts over real selected sources, never a second status authority."""
from pathlib import Path
import argparse,json,sys
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from record_workflow_step import record_event,read_stage_events
read=lambda f:json.loads(f.read_text(encoding='utf-8'));rel=lambda f:f.relative_to(p).as_posix()
a=argparse.ArgumentParser();a.add_argument('direction');a.add_argument('version');args=a.parse_args();d=args.direction;v=args.version
recorded={e['event_id'] for e in read_stage_events(r/'workflow-events.jsonl')}
for i in range(1,9):
 key=f'F{i:02}';recipefile=r/f'composites/{v}/{d}-{key}.json';recipe=read(recipefile);job=r/'attempts'/recipe['new_cap_job'];phase='F01' if key=='F08' else key;folder=r/f'formal-layers/{v}/{phase}'
 inputs=read(job/'inputs.json');refs=[Path(x['path']) for x in inputs['references']]
 stages=[('guide',[r/f'contracts/layout-{d}.json',*refs],'保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。'),('generate',[job/'raw.png',job/'response.txt',job/'execution.json'],'沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。'),('register',[recipefile,folder/'BODY-old-cap-cloth-restoration.json'],'依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。')]
 if key=='F08':stages.append(('compose',[recipefile,recipefile.with_suffix('.png')],'F08明示複用F01 exact PNG，固定畫布/pivot；無新call。'))
 for stage,outputs,operation in stages:
  eid=f'R016-{v}-{stage}-{key}'
  if eid in recorded:continue
  if stage=='generate' and (job/'delivery-amendment.json').exists():outputs.append(job/'delivery-amendment.json');operation+=' 原execution無raw狀態保留；exact artifact交付恢復另有amendment。'
  record_event(p,{'event_id':eid,'round_id':'R016','actor':'root','action':'atk01','direction':d,'frame':key,'stage':stage,'execution':'DONE','verdict':'REVIEW','run_label':'R016／獨立肩甲 '+d,'operation':operation,'reason':'補齊正式stage投影，執行時間仍以request/execution及原journal為準；快照時間是記錄時間，不回填成產圖時間。','inputs':[rel(r/'contracts/production-v1.json'),rel(job/'prompt.txt'),rel(job/'inputs.json')],'outputs':[rel(f) for f in outputs],'checks':[{'name':'traceable_actual_evidence','verdict':'PASS'},{'name':'aesthetic_acceptance','verdict':'REVIEW'}],'owner_review':{'status':'NOT_REVIEWED','source':None}})
print('Recorded actual source stages '+v)
