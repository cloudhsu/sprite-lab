"""Close the workflow implementation with real checks and immutable source cut."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlsplit,unquote
import hashlib,json,subprocess,sys,shutil
from markdown_it import MarkdownIt
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
now=lambda:datetime.now(timezone.utc).isoformat()
# Real replay of the already captured planning request: no new event/asset count.
before=(r/'workflow-events.jsonl').read_bytes()
run=subprocess.run([sys.executable,'-X','utf8','tools/record_workflow_step.py','--event','evidence/experiments/R011/inputs/idle-design-event.json'],cwd=p,capture_output=True)
(r/'checks/idempotent-real-run.txt').write_bytes(run.stdout+run.stderr)
assert run.returncode==0,(run.stdout,run.stderr)
assert json.loads(run.stdout)['status']=='ALREADY_RECORDED' and (r/'workflow-events.jsonl').read_bytes()==before
browser=json.loads((r/'checks/browser-stage-A03.json').read_text(encoding='utf-8'));assert browser['status']=='PASS'
units=json.loads((r/'checks/code-A01/code-checks.json').read_text(encoding='utf-8'));assert units['unittest_exit_code']==0
assert 'Ran 19 tests' in (r/'checks/code-A01/recorder-unittest.txt').read_text(encoding='utf-8')
for rel in ['WORKFLOW_VISIBILITY.md','ANIMATION_REVIEW.md','ACTION_PRODUCTION_PLAN.md']:
 assert (p/rel).is_file()
docs=[p/name for name in ['WORKFLOW_VISIBILITY.md','ANIMATION_REVIEW.md','ACTION_PRODUCTION_PLAN.md','PRODUCTION_PROGRESS.md']]+list(r.glob('*.md'))+list((r/'steps').glob('*.md'))+list((r/'reviews').glob('*.md'))
engine=MarkdownIt('commonmark').enable('table');links=[]
def visit(tokens):
 for token in tokens:
  if token.type in {'link_open','image'}:
   href=token.attrGet('href' if token.type=='link_open' else 'src')
   if href:yield href
  if token.children:yield from visit(token.children)
for doc in docs:
 for href in visit(engine.parse(doc.read_text(encoding='utf-8'))):
  parts=urlsplit(href)
  if parts.scheme or href.startswith('#'):continue
  target=(doc.parent/unquote(parts.path)).resolve();target.relative_to(p);assert target.exists(),(doc,href)
  links.append({'source':doc.relative_to(p).as_posix(),'target':target.relative_to(p).as_posix()})
verified={}
for rid in ['R008','R009','R010']:
 base=r.parent/rid;inventory=json.loads((base/'checkpoints/C001/inventory.json').read_text(encoding='utf-8'))
 for item in inventory['files']:assert sha(base/item['path'])==item['sha256'],(rid,item['path'])
 verified[rid]=len(inventory['files'])
check={'status':'PASS','created_at_utc':now(),'unit_tests':19,'browser':'checks/browser-stage-A03.json','local_links_checked':len(links),'links':links,'old_frozen_round_files_unchanged':verified,'real_event_retry':'ALREADY_RECORDED_NO_APPEND','new_image_calls':0,'new_image_QC':'NOT_RUN'}
(r/'checks/final-verification.json').write_text(json.dumps(check,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (r/'workflow-events.jsonl').open('a',encoding='utf-8') as f:
 for sid,op in [('S01','Inspectexistingviewer/eventcontract;retainFB055andinitialidle3proposal'),('S02','Implementstagecapturewithimmutablesnapshotsandtrueidleproposalreceipt'),('S03','ImplementreadsidestageviewandexplicitretainedR009sample'),('S04','Astrareview;fixcoverage/review/sourcelinks;19unittestsandactualbrowserA03PASS'),('S05','AddFB056animationQCchecklistandfixedground/pivotoverlay;verifyoldfrozenbytes')]:
  f.write(json.dumps({'step_id':'R011/'+sid,'recorded_at_utc':now(),'actor':'root','execution':'DONE','operation':op,'retrospective_software_implementation_summary':True,'evidence':'checks/final-verification.json','new_image_calls':0},ensure_ascii=False)+'\n')
outcome={'id':'R011-OUTCOME-v1','status':'WORKFLOW_VIEW_IMPLEMENTED_AND_VERIFIED','new_image_calls':0,'new_character_images':0,'idle_proposed_sources':3,'idle_final_frames':None,'unit_tests_passed':19,'browser_PASS':'checks/browser-stage-A03.json','workflow':'WORKFLOW_VISIBILITY.md','motion_review':'ANIMATION_REVIEW.md','owner_new_art_acceptance':'NOT_REVIEWED','ground_overlay':'Declaredcamera/rootreference;noimagepixelsmoved;notanindependentmeasurementPASS','world_motion_preview':'NOT_APPLIED;dataunprovided','old_evidence_preserved':verified,'skill_files_modified':False,'skill_exchange_export':'NOT_PERFORMED','next':'M0baselineandNWfullatk01;usenewroundfortheactualartstageevents'}
(r/'outcome.json').write_text(json.dumps(outcome,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
wf=r/'WORKFLOW.md';old=wf.read_bytes();history=r/'history'/('WORKFLOW-'+sha(wf)+'.md');history.write_bytes(old)
wf.write_text(wf.read_text(encoding='utf-8').replace('實作／測試完成，封存檢查中','COMPLETE／本輪工具與檢視完成，人物新圖0'),encoding='utf-8')
readme=r/'00_README.md';old=readme.read_bytes();(r/'history'/('00_README-'+sha(readme)+'.md')).write_bytes(old)
readme.write_text(readme.read_text(encoding='utf-8').replace('實作中／產圖0次','工具與檢視完成／產圖0次')+'\n[實際最終檢查](checks/final-verification.json) · [本輪結論](outcome.json)\n',encoding='utf-8')
print(json.dumps({'status':'PASS','links':len(links),'frozen_files_verified':verified,'image_calls':0}))
