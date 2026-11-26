"""Freeze R011 project workflow tooling/evidence and current readable views."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
r=Path(__file__).resolve().parent;p=r.parents[2];dest=r/'checkpoints/C001'
assert not dest.exists(),'Never overwrite a frozen cutoff.'
dest.mkdir(parents=True);sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
names=['WORKFLOW_VISIBILITY.md','ANIMATION_REVIEW.md','PRODUCTION_PROGRESS.md','ACTION_PRODUCTION_PLAN.md','action-catalog.json','action-timeline.json','workflow-stages.json','GOVERNANCE.md','EXPERIMENT_PLAN.md','00_START_HERE.md',
       'tools/record_workflow_step.py','tools/build_stage_board.py','tools/test_workflow_recording.py','tools/build_workflow_report.py',
       'viewer/index.html','viewer/app.js','viewer/report.js','viewer/progress.js','viewer/progress.css','viewer/motion-reference.js','viewer/progress.json','viewer/catalog.json','viewer/workflow-content.html','viewer/workflows.html','viewer/workflow-build.json']
copies=[]
for name in names:
 src=p/name;dst=dest/'authority-and-views'/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
 copies.append({'project_path':name,'snapshot':dst.relative_to(dest).as_posix(),'sha256':sha(src)})
files=[]
for f in sorted(r.rglob('*')):
 if not f.is_file() or 'checkpoints' in f.relative_to(r).parts or '__pycache__' in f.parts:continue
 files.append({'path':f.relative_to(r).as_posix(),'sha256':sha(f),'bytes':f.stat().st_size})
inventory={'id':'R011-C001','created_at_utc':datetime.now(timezone.utc).isoformat(),'record_type':'workflow_tooling_cutoff_inventory','status':'TOOLING_VERIFIED_NOT_NEW_ART_ACCEPTANCE','image_calls':0,'unit_tests':19,'browser_final':'A03_PASS','files':files,'authority_and_view_snapshots':copies}
with (dest/'inventory.json').open('x',encoding='utf-8') as f:json.dump(inventory,f,ensure_ascii=False,indent=2);f.write('\n')
ep=p/'evolution.jsonl';rows=[json.loads(line) for line in ep.read_text(encoding='utf-8').splitlines() if line.strip()]
if not any(v['event_id']=='EV-032' for v in rows):
 event={'event_id':'EV-032','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'VISIBLE_STAGE_WORKFLOW_AND_ANIMATION_REFERENCE_VERIFIED','round':'R011','feedback':['FB-055','FB-056'],'image_calls':0,'unit_tests':19,'browser':'A03_PASS','idle_three_sources':'PROPOSED_NOT_GENERATED','workflow':'WORKFLOW_VISIBILITY.md','animation_checks':'ANIMATION_REVIEW.md','checkpoint':'evidence/experiments/R011/checkpoints/C001/inventory.json','world_motion':'NOT_APPLIED_DATA_UNPROVIDED','old_frozen_evidence_unchanged':True}
 with ep.open('a',encoding='utf-8') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')
print(json.dumps({'checkpoint':'R011-C001','files':len(files),'source_snapshots':len(copies),'image_calls':0}))
