from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,sys,re
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from resolve_image_source import resolve_image_source
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();read=lambda f:json.loads(f.read_text(encoding='utf-8'));now=lambda:datetime.now(timezone.utc).isoformat()
assert read(r/'checks/browser-all-A02/report.json')['status']=='PASS';assert read(r/'checks/browser-docs-A01.json')['status']=='PASS';assert read(r/'checks/selected-set-A02/replay-locality-export.json')['logical_frames']==64
assert not read(p/'viewer/progress.json')['warnings']
proofs=[]
for job in sorted((r/'attempts').iterdir()):
 if not (job/'execution.json').exists():continue
 source,proof=resolve_image_source(job);req=read(job/'request.json');inputs=read(job/'inputs.json');authored=(job/'prompt.txt').read_text(encoding='utf-8');response=read(job/'response.txt');assert hashlib.sha256(authored.encode()).hexdigest()==req['authored_prompt_sha256']
 for ref in inputs['references']:assert sha(Path(ref['path']))==ref['sha256']
 reported=response.get('actual_submitted_prompt');proofs.append({'attempt':job.name,'raw_sha256':sha(job/'raw.png'),'exact_source':str(source),'source_resolution':proof,'requested_runner_sha256':req['runner_sha256'],'worker_reported_prompt_equal_ignoring_terminal_newlines':isinstance(reported,str) and reported.rstrip('\r\n')==authored.rstrip('\r\n'),'backing_image_model':response.get('exact_backing_image_model_if_exposed'),'delivery_amendment':str(job/'delivery-amendment.json') if (job/'delivery-amendment.json').exists() else None})
assert len(proofs)==7
(r/'checks/final-call-provenance.json').write_text(json.dumps({'status':'7_EXACT_CALL_ARTIFACTS_VERIFIED','calls':proofs,'limits':'Prompt self-report retained;not provider-signed metadata. No backing model exposed.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
old={}
for name in ['R008','R009','R010','R011','R012','R013','R014','R015']:
 base=r.parent/name;cut=base/'checkpoints/C001';inv=read(cut/'inventory.json')
 for item in inv['files']:assert sha(base/item['path'])==item['sha256'],(name,item['path'])
 for item in inv.get('authority_and_view_snapshots',[]):assert sha(cut/item['snapshot'])==item['sha256']
 old[name]={'status':'PASS','unchanged_files':len(inv['files'])}
(r/'checks/old-cutoffs-readback.json').write_text(json.dumps(old,indent=2)+'\n',encoding='utf-8')
active=[r/f for f in ['00_README.md','WORKFLOW.md','STATISTICS.md','ASSESSMENT.md']]+list((r/'reviews').glob('*.md'))+list((r/'steps').glob('*.md'));links=0;future=[]
for doc in active:
 for link in re.findall(r'\[[^\]]*\]\(([^)]+)\)',doc.read_text(encoding='utf-8')):
  if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:',link) or link.startswith('#'):continue
  target=(doc.parent/link.split('#')[0].split('?')[0]).resolve()
  if target==r/'checkpoints/C001/inventory.json':future.append(str(target));continue
  assert target.is_file(),(doc,link);links+=1
(r/'checks/active-markdown-links.json').write_text(json.dumps({'status':'ACTIVE_LINKS_PASS_PENDING_OWN_C001_REFERENCE','links_verified':links,'deferred_until_inventory_written':future,'scope':'Active round entry/workflow/statistics/assessment,reviews,step receipts;history snapshots keep original document bases.'},indent=2)+'\n',encoding='utf-8')
outcome=read(r/'outcome.json');outcome['source_bundle_status']='LOCAL_FROZEN_C001';(r/'outcome.json').write_text(json.dumps(outcome,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
event={'event_id':'EV-037','recorded_at_utc':now(),'type':'INDEPENDENT_PAULDRON_OVER_PROXIMAL_SLEEVE','round':'R016','follows':'EV-036','feedback':'evidence/experiments/R016/feedback.json','before':'R015-V001','after':'R016-V002','repaired_directions':['N','NE','E','SE','S','NW'],'repaired_frames':48,'retained_W_SW_frames':16,'actual_image_calls':7,'exact_artifacts':7,'provider_no_image':0,'delivery_recovery':1,'selected_raw_calls':6,'discarded_raw_calls':1,'mechanical64':'PASS','guide_raster_reads':0,'browser64':'PASS','owner_acceptance':'NOT_REVIEWED','art':'REVIEW_NE_DOUBLE_RIM_NW_EDGE_STYLE','method_version_used':'0.16','recipe_promoted':False,'outcome':'evidence/experiments/R016/outcome.json','checkpoint':'evidence/experiments/R016/checkpoints/C001/inventory.json','Skill_modified':False,'Skill_exported':False}
ep=p/'evolution.jsonl';assert not any(json.loads(x).get('event_id')=='EV-037' for x in ep.read_text(encoding='utf-8').splitlines() if x.strip())
with ep.open('a',encoding='utf-8') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')
cut=r/'checkpoints/C001';cut.mkdir(parents=True,exist_ok=False)
names=['METHOD.md','ART_BRIEF.md','GOVERNANCE.md','EXPERIMENT_PLAN.md','ANIMATION_REVIEW.md','WORKFLOW_VISIBILITY.md','PRODUCTION_PROGRESS.md','ACTION_PRODUCTION_PLAN.md','action-catalog.json','action-timeline.json','actors.json','evolution.jsonl','workflow-stages.json','00_START_HERE.md','direction-layers.json','review-readiness.json','tools/invoke_luna.py','tools/run_luna_queue.py','tools/export_locked_frame.py','tools/resolve_image_source.py','tools/record_workflow_step.py','tools/build_stage_board.py','tools/build_workflow_report.py','viewer/index.html','viewer/app.js','viewer/report.js','viewer/progress.js','viewer/motion-reference.js','viewer/catalog.json','viewer/progress.json','viewer/workflows.html','viewer/workflow-content.html','viewer/workflow-build.json','runtime/generation-hold.json']
copies=[]
for name in names:
 file=p/name;target=cut/'authority-and-views'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(file,target);copies.append({'project_path':name,'snapshot':target.relative_to(cut).as_posix(),'sha256':sha(target)})
files=[{'path':f.relative_to(r).as_posix(),'sha256':sha(f),'bytes':f.stat().st_size} for f in sorted(r.rglob('*')) if f.is_file() and 'checkpoints' not in f.relative_to(r).parts and '__pycache__' not in f.parts]
inventory={'id':'R016-C001','created_at_utc':now(),'status':'LOCAL_FROZEN_NOT_ART_ACCEPTANCE','version':'R016-V002','frames':64,'repaired_frames':48,'retained_W_SW_frames':16,'image_calls':7,'exact_artifacts':7,'delivery_recovery':1,'old_cutoffs':old,'owner_acceptance':'NOT_REVIEWED','files':files,'authority_and_view_snapshots':copies};(cut/'inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(cut/'SHA256SUMS').write_text(''.join(v['sha256']+'  ../../'+v['path']+'\n' for v in files)+''.join(v['sha256']+'  '+v['snapshot']+'\n' for v in copies),encoding='utf-8')
for item in files:assert sha(r/item['path'])==item['sha256']
for item in copies:assert sha(cut/item['snapshot'])==item['sha256']
for f in future:assert Path(f).is_file()
result={'checkpoint':'R016-C001','files':len(files),'snapshots':len(copies),'round_bytes':sum(v['bytes'] for v in files),'all_hashes_read_back':True,'old_cutoffs_unchanged':True,'active_md_links_verified':links+len(future),'owner_acceptance':'NOT_REVIEWED','art':'REVIEW'};(p/'runtime/R016-closeout-readback.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
