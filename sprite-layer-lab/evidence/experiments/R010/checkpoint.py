"""Freeze this planning cutoff without touching earlier frozen rounds."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
r=Path(__file__).resolve().parent;p=r.parents[2];dest=r/'checkpoints/C001'
assert not dest.exists(),'Use a new checkpoint ID; never replace a cutoff.'
dest.mkdir(parents=True)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
names=['ACTION_PRODUCTION_PLAN.md','action-catalog.json','action-timeline.json','EXPERIMENT_PLAN.md','GOVERNANCE.md','00_START_HERE.md','METHOD.md','viewer/workflow-content.html','viewer/workflows.html','viewer/workflow-build.json','tools/build_workflow_report.py']
copies=[]
for name in names:
 src=p/name;target=dest/'authority-and-views'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,target)
 copies.append({'project_path':name,'snapshot':target.relative_to(dest).as_posix(),'sha256':sha(src)})
files=[]
for f in sorted(r.rglob('*')):
 if not f.is_file() or 'checkpoints' in f.relative_to(r).parts or '__pycache__' in f.parts:continue
 files.append({'path':f.relative_to(r).as_posix(),'sha256':sha(f),'bytes':f.stat().st_size})
inventory={'id':'R010-C001','created_at_utc':datetime.now(timezone.utc).isoformat(),'record_type':'planning_cutoff_inventory','status':'PLANNING_COMPLETE_NOT_ART_ACCEPTANCE','image_calls':0,'files':files,'authority_and_view_snapshots':copies}
with (dest/'inventory.json').open('x',encoding='utf-8') as f:json.dump(inventory,f,ensure_ascii=False,indent=2);f.write('\n')
ep=p/'evolution.jsonl';rows=[json.loads(v) for v in ep.read_text(encoding='utf-8').splitlines() if v.strip()]
if not any(v['event_id']=='EV-030' for v in rows):
 event={'event_id':'EV-030','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'ACTION_PRODUCTION_PLAN_REVIEWED_AND_PUBLISHED','round':'R010','plan_version':'1.1','catalog_version':2,'image_calls':0,'outcome':'evidence/experiments/R010/outcome.json','checkpoint':'evidence/experiments/R010/checkpoints/C001/inventory.json','next':'M0baseline then atk01 NW8; user requested planning first'}
 with ep.open('a',encoding='utf-8') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')
print(json.dumps({'checkpoint':'R010-C001','retained_files':len(files),'authority_snapshots':len(copies),'image_calls':0}))
