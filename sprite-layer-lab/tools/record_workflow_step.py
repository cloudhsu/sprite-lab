"""Project-owned stage recorder over the existing per-round event journal.

The static viewer never writes decisions. This single writer snapshots evidence,
appends an idempotent event and emits its readable Markdown receipt. Existing
frozen rounds/legacy events are not rewritten. This is not a Skill-export schema.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime,timezone
import argparse,hashlib,json,os,re,shutil

FRAME_STAGES={'guide','generate','register','compose','frame_review'}
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()

def read_stage_events(path):
 if not path.exists():return []
 rows=[json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
 return [v for v in rows if v.get('record_type')=='SPRITE_STAGE_EVENT_V1']

def record_event(project,event):
 project=relocate(Path(project)).resolve();event=json.loads(json.dumps(event,ensure_ascii=False))
 registry=json.loads((project/'workflow-stages.json').read_text(encoding='utf-8'))
 catalog=json.loads((project/'action-catalog.json').read_text(encoding='utf-8'))
 for key in ['event_id','round_id','actor','action','direction','frame','stage','execution','verdict','operation','reason','inputs','outputs','checks']:
  if key not in event:raise ValueError('Missing field: '+key)
 if not re.fullmatch(r'R\d{3}',event['round_id']):raise ValueError('Invalid round ID')
 if not re.fullmatch(r'[A-Za-z0-9_-]{3,100}',event['event_id']):raise ValueError('Invalid event ID')
 if event['stage'] not in {s['id'] for s in registry['stages']}:raise ValueError('Unknown stage')
 if event['execution'] not in registry['execution_states'] or event['verdict'] not in registry['verdicts']:raise ValueError('Invalid execution/verdict')
 if event['direction'] not in catalog['directions']:raise ValueError('Unknown direction')
 action=next((a for a in catalog['actions'] if a['id']==event['action']),None)
 if action is None:raise ValueError('Unknown action')
 frame_count=action.get('frame_count') or action.get('proposed_frame_count')
 frame_ids=[f'F{i:02}' for i in range(1,frame_count+1)] if frame_count else []
 if event.get('frame_contract'):
  contract_path=relocate(project/event['frame_contract']).resolve();lab_relative(contract_path, project)
  contract=json.loads(contract_path.read_text(encoding='utf-8'))
  if contract.get('action')!=event['action'] or contract.get('direction')!=event['direction'] or contract.get('status')!='FROZEN_TRIAL':raise ValueError('Invalid frozen frame contract')
  if frame_count and contract['frame_ids']!=frame_ids:raise ValueError('Frozen frame contract contradicts current action count')
  frame_ids=contract['frame_ids']
 if event.get('frame_ids') is not None and event['frame_ids']!=frame_ids:raise ValueError('Event cannot redefine frame contract')
 if len(frame_ids)!=len(set(frame_ids)) or any(not re.fullmatch(r'F\d{2}',f) for f in frame_ids):raise ValueError('Invalid frame IDs')
 if event['frame']!='CLIP' and event['frame'] not in frame_ids:raise ValueError('Frame is outside this trial')
 whole=event['frame']=='CLIP' and event['execution']=='DONE' and (event['stage'] in FRAME_STAGES or event['stage']=='sequence_review' or (event['stage']=='archive' and event.get('archive_scope')=='DIRECTION_CLIP'))
 if event['stage']=='archive' and event['frame']=='CLIP' and event['execution']=='DONE' and event.get('archive_scope') not in {'TRIAL','DIRECTION_CLIP'}:raise ValueError('Declare archive_scope: TRIAL or DIRECTION_CLIP')
 if whole:
  if not frame_ids or set(event.get('frame_coverage',[]))!=set(frame_ids):raise ValueError('Whole-clip completion requires explicit full frame coverage')
 if not event['operation'].strip() or not event['reason'].strip():raise ValueError('Operation and reason required')
 if event['execution']=='DONE' and not event['outputs']:raise ValueError('Completed step needs retained output')
 owner=event.setdefault('owner_review',{'status':'NOT_REVIEWED','source':None})
 if owner['status'] not in registry['owner_review_states']:raise ValueError('Invalid owner status')
 if owner['status'] in {'ACCEPTED','ACCEPTED_WITH_FLAWS','REJECTED'} and not owner.get('source'):raise ValueError('Owner decision needs its original source')
 if owner['status'] in {'ACCEPTED','ACCEPTED_WITH_FLAWS','REJECTED'}:
  if owner.get('scope') not in {'FRAME','DIRECTION_CLIP','TRIAL'}:raise ValueError('Owner decision needs explicit scope')
  if owner['scope']=='DIRECTION_CLIP' and not (whole and event['stage']=='archive'):raise ValueError('Full-direction review requires completed full clip evidence')
 receipts=[]
 def receipt(value,role):
  item={'path':value} if isinstance(value,str) else dict(value)
  path=relocate(project/item['path']).resolve()
  try:lab_relative(path, project)
  except ValueError:raise ValueError('Evidence path escapes project')
  if not path.is_file():raise ValueError('Missing evidence: '+item['path'])
  if path.name=='workflow-events.jsonl':raise ValueError('Do not snapshot the journal into itself')
  digest=sha(path)
  if item.get('sha256') and item['sha256']!=digest:raise ValueError('Evidence hash mismatch')
  result={'path':lab_relative(path, project).as_posix(),'kind':item.get('kind','RECORD'),'sha256':digest,'bytes':path.stat().st_size,'role':role}
  receipts.append((path,result));return result
 event['inputs']=[receipt(v,'input') for v in event['inputs']]
 event['outputs']=[receipt(v,'output') for v in event['outputs']]
 if event.get('frame_contract'):event['frame_contract']=receipt(event['frame_contract'],'frame_contract')
 if whole:
  manifests=[item for item in event['outputs'] if item['kind']=='SEQUENCE_MANIFEST']
  if not manifests:raise ValueError('Whole clip requires retained SEQUENCE_MANIFEST')
  manifest=json.loads((project/manifests[0]['path']).read_text(encoding='utf-8'))
  if manifest.get('action')!=event['action'] or manifest.get('direction')!=event['direction'] or [f['id'] for f in manifest['frames']]!=frame_ids:raise ValueError('Manifest does not cover the ordered full frame contract')
  if manifest.get('playback'):
   playback=manifest['playback']
   if any(f.get('id') not in frame_ids or f.get('duration_ms',0)<=0 for f in playback):raise ValueError('Invalid playback exposures')
   if event['action']=='atk01' and [f['id'] for f in playback]!=frame_ids:raise ValueError('atk01 playback must preserve authoritative phase order')
  event['sequence_frames']=[]
  for frame in manifest['frames']:
   if frame.get('duration_ms',0)<=0:raise ValueError('Manifest frame needs positive duration')
   frame_receipt=receipt({'path':frame['image'],'sha256':frame.get('sha256'),'kind':'SEQUENCE_FRAME'},'sequence_frame')
   from PIL import Image
   with Image.open(project/frame_receipt['path']) as image:image.verify()
   event['sequence_frames'].append(frame_receipt)
  if event['stage'] in {'sequence_review','archive'} and not any(c.get('name')=='sequence_playback' and c.get('verdict') in {'PASS','FAIL','REVIEW'} and c.get('source') for c in event['checks']):raise ValueError('Record actual sequence_playback check with retained source')
  event['clip_evidence_verified']=True
 for check in event['checks']:
  if check.get('verdict') not in registry['verdicts'] or not check.get('name'):raise ValueError('Invalid check')
  if check.get('source'):check['source']=receipt(check['source'],'check')
 if owner.get('source'):owner['source']=receipt(owner['source'],'owner_review')
 event['frame_ids']=frame_ids
 event['catalog_sha256']=sha(project/'action-catalog.json');event['stage_registry_sha256']=sha(project/'workflow-stages.json')
 legacy_fingerprint=hashlib.sha256(json.dumps(event,sort_keys=True,ensure_ascii=False).encode('utf-8')).hexdigest()
 request={k:v for k,v in event.items() if k not in {'catalog_sha256','stage_registry_sha256'}}
 fingerprint=hashlib.sha256(json.dumps(request,sort_keys=True,ensure_ascii=False).encode('utf-8')).hexdigest()
 base=relocate(project/'evidence/experiments'/event['round_id']);journal=base/'workflow-events.jsonl'
 if any((base/'checkpoints').glob('*/inventory.json')):raise ValueError('Frozen round; append an amendment in a new round instead')
 base.mkdir(parents=True,exist_ok=True)
 lock=base/'.workflow-step.lock'
 with lock.open('x',encoding='utf-8') as f:f.write(event['event_id'])
 try:
  existing=read_stage_events(journal)
  for row in existing:
   if row['event_id']==event['event_id']:
    if row['request_fingerprint'] not in {fingerprint,legacy_fingerprint}:raise ValueError('Conflicting duplicate event ID')
    return {'status':'ALREADY_RECORDED','event':row}
   if (row['action'],row['direction'])==(event['action'],event['direction']) and row['frame_ids']!=frame_ids:raise ValueError('Frame contract changed; use a new round')
  def snapshot(source,digest):
   target=relocate(base/'step-evidence'/(digest+source.suffix.lower()))
   target.parent.mkdir(parents=True,exist_ok=True)
   if target.exists():
    if sha(target)!=digest:raise ValueError('Snapshot corruption')
   else:
    pending=target.with_suffix(target.suffix+'.pending')
    try:
     shutil.copyfile(source,pending)
     if sha(pending)!=digest:raise ValueError('Evidence changed during capture')
     pending.replace(target)
    finally:
     if pending.exists():pending.unlink()
   return target
  for source,item in receipts:
   target=snapshot(source,item['sha256'])
   item['snapshot']=lab_relative(target, project).as_posix()
  event.update({'record_type':'SPRITE_STAGE_EVENT_V1','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'request_fingerprint':fingerprint})
  # Copy the two mutable definition inputs as well; source versions remain retrievable.
  (relocate(base/'step-evidence')).mkdir(parents=True,exist_ok=True)
  for definition in ['action-catalog.json','workflow-stages.json']:
   src=project/definition;snapshot(src,event['catalog_sha256'] if definition=='action-catalog.json' else event['stage_registry_sha256'])
  steps=base/'steps';steps.mkdir(exist_ok=True)
  text=[f"# {event['event_id']}｜{event['action']}／{event['direction']}／{event['frame']}",'',
        f"來源：workflow-events.jsonl｜時間：{event['recorded_at_utc']}｜執行者：{event['actor']}｜階段：{event['stage']}",'',
        f"執行：{event['execution']}｜判讀：{event['verdict']}｜使用者：{owner['status']}",'',
        '## 操作與原因','',event['operation'],'',event['reason'],'','## 留存來源','']
  for _,item in receipts:text.append(f"- {item['role']}／{item['kind']}：[原路徑](../../../.. /{item['path']})；SHA256 `{item['sha256']}`；[固定快照](../step-evidence/{relocate(Path(item['snapshot'])).name})".replace('../../../.. /','../../../../'))
  text+=['','## 檢查','']+[f"- {c['name']}：{c['verdict']}" for c in event['checks']]
  (steps/(event['event_id']+'.md')).write_text('\n'.join(text)+'\n',encoding='utf-8')
  with journal.open('a',encoding='utf-8') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n');f.flush();os.fsync(f.fileno())
  return {'status':'RECORDED','event':event}
 finally:lock.unlink()

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--event',required=True);args=parser.parse_args()
 result=record_event(relocate(Path(__file__)).resolve().parents[1],json.loads(relocate(Path(args.event)).read_text(encoding='utf-8')))
 from build_stage_board import build
 build(relocate(Path(__file__)).resolve().parents[1])
 print(json.dumps({'status':result['status'],'event_id':result['event']['event_id']},ensure_ascii=False))
