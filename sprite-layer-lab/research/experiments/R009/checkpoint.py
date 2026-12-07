"""Freeze an append-only round cutoff and snapshots of current authority/views."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
r=Path(__file__).resolve().parent;p=r.parents[2];dest=r/'checkpoints/C001'
assert not dest.exists(),'Checkpoint is immutable; create another numbered cutoff.'
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
# Validate the previous round was not overwritten by current records/report refresh.
prior=r.parent/'R008';old=json.loads((prior/'checkpoints/C001/inventory.json').read_text(encoding='utf-8'))
for file in old['files']:
 path=prior/file['path'];assert path.is_file() and sha(path)==file['sha256'],str(path)
dest.mkdir(parents=True)
snapshots=['METHOD.md','EXPERIMENT_PLAN.md','00_START_HERE.md','SINGLE_FRAME_WALKTHROUGH.md','GOVERNANCE.md','action-timeline.json','direction-layers.json','tools/export_locked_frame.py','tools/build_workflow_report.py','viewer/catalog.json','viewer/workflow-content.html','viewer/workflows.html','viewer/workflow-build.json','runtime/generation-hold.json']
external=[]
for rel in snapshots:
 path=p/rel;target=dest/'authority-and-views'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,target)
 external.append({'project_path':rel,'snapshot':target.relative_to(dest).as_posix(),'sha256':sha(path)})
files=[]
for path in sorted(r.rglob('*')):
 if not path.is_file():continue
 rel=path.relative_to(r)
 if 'checkpoints' in rel.parts or '__pycache__' in rel.parts:continue
 files.append({'path':rel.as_posix(),'sha256':sha(path),'bytes':path.stat().st_size})
inventory={'id':'R009-C001','created_at_utc':datetime.now(timezone.utc).isoformat(),'record_type':'trial_cutoff_inventory','art_status':'BOOT_PROJECTION_FAIL_NOT_FINAL_CANDIDATE','workflow_status':'CLEAN_TRANSPARENT_EXPORT_AND_REPLAY_PASS','image_calls':2,'raw_returned':2,'logical_frame_cases':1,'retained_composite_revisions':2,'method_version':'0.15','files':files,'authority_and_view_snapshots':external,'prior_R008_cutoff_files_verified':len(old['files']),'scope':'This inventory freezes byte identities of retained originals/intermediates. Artistic FAIL and previous unresolved findings remain. No Skill file edited.'}
with (dest/'inventory.json').open('x',encoding='utf-8') as f:json.dump(inventory,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'checkpoint':inventory['id'],'retained_round_files':len(files),'authority_snapshots':len(external),'R008_unchanged_verified':len(old['files'])}))
