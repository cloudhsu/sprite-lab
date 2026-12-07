"""Verify the scoped amendment, unchanged old sources and freeze the new review."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,shutil
from markdown_it import MarkdownIt
from urllib.parse import urlsplit,unquote
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
node=subprocess.run(['node','--check','viewer/progress.js'],cwd=p,capture_output=True);assert node.returncode==0
verified={}
for rid in ['R008','R009','R010','R011']:
 base=r.parent/rid;old=json.loads((base/'checkpoints/C001/inventory.json').read_text(encoding='utf-8'))
 for item in old['files']:assert sha(base/item['path'])==item['sha256'],(rid,item['path'])
 verified[rid]=len(old['files'])
engine=MarkdownIt('commonmark').enable('table');link_count=0
def targets(tokens):
 for token in tokens:
  if token.type in {'link_open','image'}:
   href=token.attrGet('href' if token.type=='link_open' else 'src')
   if href:yield href
  if token.children:yield from targets(token.children)
for doc in list(r.glob('*.md'))+list((r/'reviews').glob('*.md'))+list((r/'steps').glob('*.md')):
 for href in targets(engine.parse(doc.read_text(encoding='utf-8'))):
  parsed=urlsplit(href)
  if parsed.scheme or href.startswith('#'):continue
  assert (doc.parent/unquote(parsed.path)).resolve().exists(),(doc,href)
  link_count+=1
data=json.loads((p/'viewer/progress.json').read_text(encoding='utf-8'));old=next(v for v in data['runs'] if v['id']=='R009')
assert sum(v['event_id']=='R012-NW-F05-BOOT-PAIR-REVIEW-001' for v in old['records'])==1
assert old['records'][-1]['owner_review']['status']=='REJECTED' and data['summary']['accepted_completed_clips']==0
check={'status':'PASS','frozen_rounds_unchanged':verified,'source_links_checked':link_count,'new_image_calls':0,'new_art_QC':'NOT_RUN','JS_parse_exit_code':node.returncode,'canonical_amendment_in_old_subject':1}
(r/'checks/final-verification.json').write_text(json.dumps(check,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
outcome={'id':'R012-OUTCOME-v1','status':'SCOPED_OWNER_REJECTION_RECORDED','subject':'R009-V002/NW/F05','pair_readability':'FAIL','left_shoe_anatomical_side':'UNKNOWN','right_shoe_anatomical_side':'UNKNOWN','new_image_calls':0,'generation_retry_reset':False,'motion_hands_reassessed':False,'method_version':'0.16','next':'Create anatomically distinguishable left/right foot lasts and validate projected pair before any new bounded generation trial.'}
(r/'outcome.json').write_text(json.dumps(outcome,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
entry=r/'00_README.md';entry.write_text(entry.read_text(encoding='utf-8').replace('複查中／本輪產圖0次','複查已記錄／本輪產圖0次')+'\n[逐步紀錄](WORKFLOW.md) · [最終檢查](checks/final-verification.json) · [結論](outcome.json)\n',encoding='utf-8')
dest=r/'checkpoints/C001';assert not dest.exists();dest.mkdir(parents=True);copies=[]
for name in ['METHOD.md','ANIMATION_REVIEW.md','ACTION_PRODUCTION_PLAN.md','EXPERIMENT_PLAN.md','viewer/catalog.json','viewer/progress.json','PRODUCTION_PROGRESS.md','tools/build_stage_board.py','viewer/progress.js','viewer/workflow-content.html']:
 src=p/name;target=dest/'authority-and-views'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,target);copies.append({'project_path':name,'snapshot':target.relative_to(dest).as_posix(),'sha256':sha(src)})
files=[{'path':f.relative_to(r).as_posix(),'sha256':sha(f),'bytes':f.stat().st_size} for f in sorted(r.rglob('*')) if f.is_file() and 'checkpoints' not in f.relative_to(r).parts and '__pycache__' not in f.parts]
with (dest/'inventory.json').open('x',encoding='utf-8') as f:json.dump({'id':'R012-C001','created_at_utc':datetime.now(timezone.utc).isoformat(),'status':'REVIEW_AMENDMENT_NOT_NEW_ART','image_calls':0,'files':files,'authority_and_view_snapshots':copies},f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'status':'PASS','retained_files':len(files),'old_frozen_unchanged':verified,'image_calls':0}))
