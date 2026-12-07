from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
a=Path(__file__).resolve().parent;p=a.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();read=lambda f:json.loads(f.read_text(encoding='utf-8'))
assert read(a/'browser-check.json')['status']=='PASS'
r=p/'evidence/experiments/R016';inventory=read(r/'checkpoints/C001/inventory.json')
for row in inventory['files']:assert sha(r/row['path'])==row['sha256'],row['path']
files=['viewer/index.html','viewer/app.js','viewer/style.css','viewer/composite-preview.js','tools/build_workflow_report.py','00_START_HERE.md']
after=[]
for name in files:
 source=p/name;target=a/'after'/name;target.parent.mkdir(parents=True,exist_ok=True);assert not target.exists();shutil.copyfile(source,target);after.append({'path':name,'sha256':sha(source),'snapshot':target.relative_to(a).as_posix()})
html=(p/'viewer/workflow-content.html').read_text(encoding='utf-8');assert 'method-R016-A002-preview' in html and '各層半透明' in html
data={'id':'R016-A002-IMPLEMENTATION-v1','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'status':'IMPLEMENTED_BROWSER_VERIFIED','owner_acceptance':'NOT_REVIEWED','default_opacity':0.5,'opacity_range':[0.1,1],'default_layer_xray':True,'source_policy':'unscoped_source_layers when available,else actual positioned recipe layers;never flatten ORIGINAL-outside-repair over the xray','fixed_paste_coordinates':True,'original_downloads_unchanged':True,'left_animation_unchanged':True,'diagnostic_opacity_unchanged':True,'new_image_calls':0,'frozen_R016_files_read_back_unchanged':len(inventory['files']),'browser_check':'browser-check.json','workflow_html_section_verified':'method-R016-A002-preview','after_files':after}
(a/'implementation.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
ep=p/'evolution.jsonl';assert not any(json.loads(x).get('event_id')=='EV-039' for x in ep.read_text(encoding='utf-8').splitlines() if x.strip())
with ep.open('a',encoding='utf-8') as f:f.write(json.dumps({'event_id':'EV-039','recorded_at_utc':data['recorded_at_utc'],'type':'RIGHT_PREVIEW_TRANSLUCENCY_AND_LAYER_XRAY','follows':'EV-038','request':'evidence/amendments/R016-A002/request.json','record':'evidence/amendments/R016-A002/implementation.json','default_opacity':0.5,'new_image_calls':0,'sprite_pixels_modified':False,'frozen_R016_unchanged':True,'owner_acceptance':'NOT_REVIEWED'},ensure_ascii=False)+'\n')
items=[{'path':f.relative_to(a).as_posix(),'sha256':sha(f)} for f in sorted(a.rglob('*')) if f.is_file() and f.name!='SHA256SUMS']
(a/'SHA256SUMS').write_text(''.join(x['sha256']+'  '+x['path']+'\n' for x in items),encoding='utf-8')
for item in items:assert sha(a/item['path'])==item['sha256']
print(json.dumps({'amendment':'R016-A002','browser':'PASS','frozen_R016_unchanged':len(inventory['files']),'retained_amendment_files':len(items),'new_image_calls':0}))
