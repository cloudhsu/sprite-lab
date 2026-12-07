raise SystemExit('Historical batch initializer retired by MLAB-002. Refresh current TXT/PNG reader with python tools/devlog_series.py from repository root. No articles or images changed.')
"""Publication-specific evidence inventory; frozen experiment sources are read-only."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
r=Path(__file__).resolve().parent;p=r.parents[2];workspace=p.parent
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
out=p/'devlogs/20261126-fb-threads';out.mkdir(parents=True,exist_ok=False)
catalog=read(p/'viewer/catalog.json');versions=[]
for v in catalog['versions']:
 versions.append({'id':v['id'],'label':v.get('label'),'directions':{d:{'frames':[{'id':f.get('id'),'image':f.get('image'),'diagnostics':f.get('diagnostics',[])} for f in row.get('frames',[])],'contact_sheet':row.get('contact_sheet')} for d,row in v.get('directions',{}).items()}})
(r/'catalog-inventory.json').write_text(json.dumps(versions,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
facts={};sources=[]
for name in ['R001','R002','R003','R004','R005','R006','R007','R008','R009','R010','R011','R012','R013','R014','R015','R016']:
 base=p/'evidence/experiments'/name;facts[name]={}
 for filename in ['00_README.md','WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json']:
  f=base/filename
  if not f.is_file():continue
  facts[name][filename]=read(f) if f.suffix=='.json' else f.read_text(encoding='utf-8')
  sources.append({'path':f.relative_to(p).as_posix(),'sha256':sha(f),'use':'REPORT_READ_NOT_REPLAYED_FOR_PUBLICATION'})
for filename in ['METHOD.md','ART_BRIEF.md','GOVERNANCE.md','ANIMATION_REVIEW.md','ACTION_PRODUCTION_PLAN.md','action-timeline.json','direction-layers.json']:
 f=p/filename;facts[filename]=read(f) if f.suffix=='.json' else f.read_text(encoding='utf-8');sources.append({'path':filename,'sha256':sha(f),'use':'CURRENT_PROJECT_SOURCE'})
f=p/'evidence/amendments/R016-A002/implementation.json';facts['preview']=read(f);sources.append({'path':f.relative_to(p).as_posix(),'sha256':sha(f),'use':'REPORT_READ_NOT_BROWSER_RERUN'})
(r/'facts.json').write_text(json.dumps(facts,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(r/'source-receipt.json').write_text(json.dumps({'id':'DEVLOG-20261126-SOURCES-v1','created_utc':datetime.now(timezone.utc).isoformat(),'sources':sources,'scope':'Public draft package; no game/asset acceptance or publication.','writing_style_retrieval':'No suitable writing references found in the returned results. Current user wording and supplied development-story preference used; no claim of retrieved style match.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(r/'output-path.txt').write_text(out.relative_to(p).as_posix()+'\n',encoding='utf-8')
print(json.dumps({'output':str(out),'versions':len(versions),'source_records':len(sources)}))
