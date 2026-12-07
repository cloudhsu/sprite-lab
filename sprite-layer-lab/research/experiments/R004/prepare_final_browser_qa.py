from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parent
source=root/'checks/qa-guides3d-A02.mjs';code=source.read_text(encoding='utf-8')
needle="assert(location.hash.includes('inspection=lineart'),'Inspection deep link missing');"
assert code.count(needle)==1
code=code.replace(needle,"await wait(()=>location.hash.includes('inspection=lineart')&&location.hash.includes('direction=NW'));"+needle)
with (root/'checks/qa-guides3d-A03.mjs').open('x',encoding='utf-8',newline='\n') as f:f.write('// Debounced URL update; previous QA SHA256 '+hashlib.sha256(source.read_bytes()).hexdigest()+'\n'+code)
with (root/'checks/browser-A02-failure.json').open('x',encoding='utf-8') as f:json.dump({'status':'FAIL','scope':'LatestV04 browser UI after rapid448 stage changes','error':'Inspection deep link missing','actual_observed_probe':{'hash':'#version=R004-G3D-V04&direction=E&frame=7&inspection=complete','DOM_version':'R004-G3D-V04','DOM_frame':'NW / F03','DOM_inspection':'lineart','probe_after_one_new_change':'#version=R004-G3D-V04&direction=NW&frame=2&inspection=lineart'},'cause_interpretation':'Repeated history.replaceState calls hit browser navigation IPC rate limiting; images and model updated, URL lagged.','change':'Debounce URL writes200ms; visual rendering remains immediate. Final QA waits for stable deep-link update.','original_QA_retained':'qa-guides3d-A02.mjs'},f,ensure_ascii=False,indent=2)
