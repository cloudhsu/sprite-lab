"""Read-only stage projection of project records for the one local viewer.

Canonical new observations stay in each round's workflow-events.jsonl. The R009
example is an explicit historical import, tied to its frozen inventory and never
promoted to a current successful sequence. No new images are generated here.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime,timezone
import hashlib,json
from record_workflow_step import read_stage_events,FRAME_STAGES

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def accepted_dispositions(runs):
 latest={}
 rows=sorted([(ev.get('recorded_at_utc',''),i,run,ev) for i,run in enumerate(runs) if run['kind']!='HISTORICAL_IMPORT' for ev in run['records']],key=lambda x:(x[0],x[1]))
 for _,_,run,ev in rows:
  owner=ev.get('owner_review',{});source=owner.get('source') or {}
  if ev.get('stage')!='archive' or ev.get('frame')!='CLIP' or ev.get('execution')!='DONE' or not ev.get('clip_evidence_verified'):continue
  if ev.get('archive_scope')!='DIRECTION_CLIP' or owner.get('scope')!='DIRECTION_CLIP' or source.get('integrity')!='OK':continue
  if not run['frame_ids'] or set(ev.get('frame_coverage',[]))!=set(run['frame_ids']):continue
  if owner.get('status') in {'ACCEPTED','ACCEPTED_WITH_FLAWS','REJECTED'}:latest[(run['action'],run['direction'])]=owner['status']
 return ({key for key,value in latest.items() if value in {'ACCEPTED','ACCEPTED_WITH_FLAWS'}},{key for key,value in latest.items() if value=='ACCEPTED_WITH_FLAWS'})

def aggregate_stage(records,frame_ids,stage):
 relevant=[v for v in records if v['stage']==stage]
 index=next((i for i in range(len(relevant)-1,-1,-1) if relevant[i]['frame']=='CLIP'),None)
 exact=relevant[index] if index is not None else None
 later=relevant[index+1:] if index is not None else relevant
 if exact and not later:return {**exact,'coverage':len(exact.get('frame_coverage',[])),'expected':len(frame_ids)}
 latest={f:exact for f in exact.get('frame_coverage',[]) if f in frame_ids} if exact else {}
 latest.update({v['frame']:v for v in later if v['frame']!='CLIP'})
 rows=[latest[f] for f in frame_ids if f in latest and latest[f]['execution'] in {'IN_PROGRESS','DONE','STOPPED'}]
 if not rows:return {'execution':'NOT_STARTED','verdict':'NOT_RUN','summary':'尚未執行','artifacts':[],'owner_review':{'status':'NOT_REVIEWED'},'coverage':0,'expected':len(frame_ids)}
 all_done=bool(frame_ids) and len(rows)==len(frame_ids) and all(v['execution']=='DONE' for v in rows)
 verdict='FAIL' if any(v['verdict']=='FAIL' for v in rows) else ('PASS' if all_done and all(v['verdict']=='PASS' for v in rows) else 'REVIEW')
 return {'execution':'DONE' if all_done else 'IN_PROGRESS','verdict':verdict,'summary':f'留存{len(rows)}/{len(frame_ids)}格的此階段紀錄；單格結果不當作整段完成。',
         'artifacts':[],'owner_review':{'status':'NOT_REVIEWED'},'coverage':len(rows),'expected':len(frame_ids),'partial':not all_done}

def build(project):
 p=relocate(Path(project)).resolve();defs=json.loads((p/'workflow-stages.json').read_text(encoding='utf-8'));catalog=json.loads((p/'action-catalog.json').read_text(encoding='utf-8'))
 warnings=[];sources=[];runs=[]
 def artifact(item):
  path=relocate(p/item.get('snapshot',item['path']));expected=item.get('sha256')
  integrity='MISSING' if not path.is_file() else ('HASH_MISMATCH' if expected and sha(path)!=expected else 'OK')
  if integrity!='OK':warnings.append({'path':lab_relative(path, p).as_posix(),'status':integrity})
  return {**item,'original_path':item['path'],'path':lab_relative(path, p).as_posix(),'integrity':integrity,'image':path.suffix.lower() in {'.png','.jpg','.jpeg','.webp'}}
 def stage_view(v):
  arts=[artifact(x) for key in ['outputs','inputs','sequence_frames'] for x in v.get(key,[])]
  for check in v.get('checks',[]):
   if isinstance(check.get('source'),dict):arts.append(artifact(check['source']))
  owner=dict(v.get('owner_review',{'status':'NOT_REVIEWED'}))
  if isinstance(owner.get('source'),dict):owner['source']=artifact(owner['source'])
  return {**v,'summary':v.get('operation',v.get('summary','')),'artifacts':arts,'owner_review':owner}
 for folder in sorted((relocate(p/'evidence/experiments')).glob('R[0-9][0-9][0-9]')):
  path=folder/'workflow-events.jsonl'
  events=read_stage_events(path)
  if not events:continue
  sources.append({'path':lab_relative(path, p).as_posix(),'sha256':sha(path),'kind':'CANONICAL_STAGE_EVENTS'})
  groups={}
  for event in events:groups.setdefault((event['action'],event['direction']),[]).append(stage_view(event))
  for (action,direction),rows in groups.items():
   frames=rows[0]['frame_ids'];round_id=folder.name
   runs.append({'id':round_id,'action':action,'direction':direction,'kind':'RECORDED','label':rows[0].get('run_label',round_id+'／實際步驟紀錄'),'frame_ids':frames,
                'records':rows,'clip_stages':{s['id']:aggregate_stage(rows,frames,s['id']) for s in defs['stages']},'journal':lab_relative(path, p).as_posix()})
 # One retained real example. Read measurements; do not infer art acceptance from existence.
 base=relocate(p/'evidence/experiments/R009');inv=base/'checkpoints/C001/inventory.json'
 if inv.exists():
  inventory=json.loads(inv.read_text(encoding='utf-8'));hashes={f['path']:f['sha256'] for f in inventory['files']}
  sources.append({'path':lab_relative(inv, p).as_posix(),'sha256':sha(inv),'kind':'FROZEN_HISTORICAL_IMPORT'})
  def old(rel,kind='RECORD'):
   path=base/rel
   return artifact({'path':lab_relative(path, p).as_posix(),'sha256':hashes[rel],'kind':kind})
  recipe=base/'composites/R009-V002/NW-F05.json'
  readlog=json.loads((base/'checks/R009-V002/clean-export-read-log.json').read_text(encoding='utf-8'))
  assert readlog['guide_raster_reads']==0
  rows=[]
  def historical(stage,execution,verdict,summary,files,checks=None):
   rows.append({'event_id':'IMPORT-R009-'+stage,'record_type':'HISTORICAL_IMPORT','frame':'F05','stage':stage,'execution':execution,'verdict':verdict,
                'summary':summary,'reason':'來自R009凍結紀錄；非本輪新產圖，未改寫原紀錄。','owner_review':{'status':'NOT_REVIEWED'},
                'artifacts':[old(*f) if isinstance(f,tuple) else old(f) for f in files],'checks':checks or [],'source_round':'R009'})
  historical('design','DONE','REVIEW','沿用NW/F05主斬動作；使用者動作正評不擴成完整八格驗收。',['reviews/OWNER-FB049-FB050.md'])
  guide=relocate(p/'evidence/experiments/R008/guide-variants/V02/guides/F05-full-guide.png')
  historical('guide','DONE','REVIEW','有3D與掌指導引；這格與其他相位的缺口仍保留。',[])
  inv8=json.loads((relocate(p/'evidence/experiments/R008/checkpoints/C001/inventory.json')).read_text(encoding='utf-8'))
  guide_hash=next(f['sha256'] for f in inv8['files'] if f['path']=='guide-variants/V02/guides/F05-full-guide.png')
  rows[-1]['artifacts']=[artifact({'path':lab_relative(guide, p).as_posix(),'sha256':guide_hash,'kind':'GUIDE_ONLY'})]
  historical('generate','DONE','FAIL','兩次雙靴回圖均改善方角，但投影未通過；呼叫回圖成功不等於美術成功。',[
   ('attempts/R009-NW-F05-BOOT-STYLE-A01/raw.png','AI_RAW'),('attempts/R009-NW-F05-BOOT-STYLE-A02/raw.png','AI_RAW'),
   ('attempts/R009-NW-F05-BOOT-STYLE-A02/prompt.txt','PROMPT'),('attempts/R009-NW-F05-BOOT-STYLE-A02/inputs.json','INPUTS'),
   ('attempts/R009-NW-F05-BOOT-STYLE-A02/execution.json','EXECUTION'),
   ('attempts/R009-NW-F05-BOOT-STYLE-A01/prompt.txt','PROMPT'),('attempts/R009-NW-F05-BOOT-STYLE-A01/inputs.json','INPUTS'),
   ('attempts/R009-NW-F05-BOOT-STYLE-A01/execution.json','EXECUTION'),('STATISTICS.md','STATISTICS')])
  historical('register','DONE','PASS','固定局部裁圖與非零座標；含3D預覽只供定位，不作成果。',[
   ('previews/R009-V002/registration-preview-WITH-GUIDE.png','REGISTRATION_PREVIEW'),('previews/R009-V002/locked-coordinates-DEBUG.png','COORDINATES'),('composites/R009-V002/NW-F05.json','RECIPE')])
  historical('compose','DONE','PASS','新透明畫布只讀正式五層；guide像素0、重播差異0、靴區外差異0。這是技術結果。',[
   ('composites/R009-V002/NW-F05.png','FINAL_TRIAL_NOT_ACCEPTED'),('checks/R009-V002/clean-export-read-log.json','CHECK'),('checks/R009-V002/recomposition.json','CHECK')])
  for layer in json.loads(recipe.read_text(encoding='utf-8'))['layers']:
   path=p/layer['source'];rows[-1]['artifacts'].append(artifact({'path':layer['source'],'sha256':layer['sha256'],'kind':'FORMAL_LAYER'}))
  historical('frame_review','DONE','FAIL','Astra發現鞋底斜向不符；仍保留edge-fringe等旗標，使用者未驗收新圖。',[
   ('reviews/ASTRA-boots-A02.md','AI_REVIEW'),('checks/actual-foot-dark-light.png','CONTRAST_PREVIEW'),('checks/technical-A01/report.json','AUTOMATIC_QC')])
  historical('sequence_review','NOT_STARTED','NOT_RUN','這份試驗只有單格，沒有完整八格連播結果。',[])
  historical('archive','DONE','NOT_APPLICABLE','失敗試驗已封存，來源與中間產物保留；封存不等於採用。',['00_README.md','SOURCE_CHAIN.md'])
  rows[-1]['artifacts'].append(artifact({'path':lab_relative(inv, p).as_posix(),'sha256':sha(inv),'kind':'FROZEN_INVENTORY'}))
  frames=[f'F{i:02}' for i in range(1,9)]
  runs.append({'id':'R009','action':'atk01','direction':'NW','kind':'HISTORICAL_IMPORT','label':'R009／歷史F05修靴失敗範例','frame_ids':frames,'records':rows,
               'clip_stages':{s['id']:aggregate_stage(rows,frames,s['id']) for s in defs['stages']},'journal':lab_relative(inv, p).as_posix(),
               'art_view':'?view=art#version=R009-V002&direction=NW&frame=0&inspection=final'})
 # New reviews may annotate a frozen subject. Add the amendment as a new
 # visible journal entry; the retained old event and source files stay intact.
 for source_run in list(runs):
  if source_run['kind']=='HISTORICAL_IMPORT':continue
  for event in list(source_run['records']):
   subject=event.get('amends_subject')
   if not subject:continue
   for target in runs:
    if target['kind']!='HISTORICAL_IMPORT' or target['id']!=subject.get('round') or target['action']!=event['action'] or target['direction']!=event['direction']:continue
    expected=next((a['sha256'] for v in target['records'] for a in v.get('artifacts',[]) if relocate(p/a.get('original_path','')).resolve()==relocate(p/subject.get('artifact','')).resolve()),None)
    if expected!=subject.get('sha256'):raise ValueError('Review amendment subject hash does not match retained artifact')
    target['label']=f"{subject['round']}／歷史{event['frame']}：新增使用者否決，見逐格檢查"
    target['records'].append({**event,'summary':f"新增回饋（{source_run['id']}，原{subject['version']}）："+event['summary']})
    target['clip_stages']={s['id']:aggregate_stage(target['records'],target['frame_ids'],s['id']) for s in defs['stages']}
 accepted,accepted_flaws=accepted_dispositions(runs)
 for action in catalog['actions']:action['completed_approved_directions']=sum(a==action['id'] for a,d in accepted)
 data={'id':'SPRITE-STAGE-BOARD-v1','generated_at_utc':datetime.now(timezone.utc).isoformat(),'source_authority':'Per-round retained workflow events and explicit frozen legacy imports; UI is read-only.',
       'actions':catalog['actions'],'directions':catalog['directions'],'stages':defs['stages'],'runs':runs,'warnings':warnings,'sources':sources,
       'summary':{'planned_directional_clips':catalog['counts']['planned_directional_clips'],'accepted_completed_clips':len(accepted),'accepted_with_flaws_clips':len(accepted_flaws),
                  'note':'已留存／技術通過／使用者接受分開記。歷史單格不算完整方向動畫。'}}
 (p/'viewer/progress.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 md=['# 製作進度與階段紀錄','','文件ID：DOC-PROGRESS-VIEW｜狀態：由原始紀錄產生的閱讀視圖｜更新：'+data['generated_at_utc'],'',
     '規則：[WORKFLOW_VISIBILITY.md](WORKFLOW_VISIBILITY.md)。原始實際步驟在各輪workflow-events，使用者判斷在原始回饋；本檢視不新增接受。','',
     '| 動作 | 格數方案 | 已接受完整方向 |','| --- | --- | --- |']
 for a in data['actions']:
  count=str(a['frame_count'])+'格' if a.get('frame_count') else (str(a['proposed_frame_count'])+'格試驗／未定稿' if a.get('proposed_frame_count') else '待設計')
  md.append(f"| {a['id']} | {count} | {a['completed_approved_directions']}/8 |")
 md+=['','## 實際可追溯紀錄','']
 for run in runs:
  md+=['',f"### {run['action']}／{run['direction']}／{run['label']}",'',f"[原始紀錄]({run['journal']})",'']
  for row in run['records']:md.append(f"- {row['frame']}／{row['stage']}：{row['execution']}、{row['verdict']}。{row['summary']}")
 (p/'PRODUCTION_PROGRESS.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
 return data

if __name__=='__main__':
 result=build(relocate(Path(__file__)).resolve().parents[1]);print(json.dumps({'runs':len(result['runs']),'integrity_warnings':len(result['warnings']),'output':'viewer/progress.json'}))
