"""Seal delivery evidence, keeping mutable-consumer snapshots and scope explicit."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,shutil,subprocess
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];APP=ROOT/'sprite-layer-lab'
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert read(BASE/'reviews/astra-final-handoff.json')['status']=='APPROVED_RESEARCH_DELIVERY_CONTENT_WITH_KNOWN_QUALITY_LIMITS'
assert read(BASE/'checks/browser.json')['status']=='PASS_CURRENT_HANDOFF_MAIN_AND_READER'
assert subprocess.check_output(['git','diff','333811d90ceb69a92fb5b6d80cf398cfd23a0b08','--name-only','--','sprite-layer-lab/devlogs','sprite-layer-lab/evidence/publications/DEVLOG-20261126/publication-status.json'],cwd=ROOT)==b''
consumers=[]
for source,name in [('DELIVERY_HANDOFF.md','DELIVERY_HANDOFF-1.0.md'),('00_START_HERE.md','ENTRY-after-0.46.md'),('tools/README.md','tools-README-after.md')]:
    p=BASE/'inputs'/name;assert not p.exists();shutil.copyfile(APP/source,p);consumers.append({'path':source,'sha256':sha(p),'snapshot':p.relative_to(BASE).as_posix(),'scope':'Mutablecurrentconsumer; immutable exactsnapshot inthisdelivery'})
files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__'not in p.parts and p.name!='baseline-manifest.json' and 'git'not in p.relative_to(BASE).parts]
p=BASE/'baseline-manifest.json'
with p.open('x',encoding='utf8') as f:json.dump({'id':'LAYER-DELIVERY-20261128','status':'SEALED_DELIVERY_CONTENT_WITH_KNOWN_ART_LIMITS','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'source_research_commit':'333811d90ceb69a92fb5b6d80cf398cfd23a0b08','method_baseline':'0.39','requirements':25,'evidence_references':90,'scope':'Projectresearchdelivery, notCloudSkillExchange export orartacceptance. Includes onlyfiles presentatsealing;latergitreceiptsappend in git/','files':files,'current_consumers':consumers,'final_gate':'Rootfinalcommit/push/ref+allchangedbytesreadback before goalcomplete. Gitself-reference notembeddedintoitsowncommit.','owner_review':{'status':'NOT_REVIEWED'},'formal_skill_export':'NOT_PERFORMED','corrections':'Append amendment ornewdelivery, do not rewrite these sealed bytes'},f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'status':'SEALED_DELIVERY_CONTENT','files':len(files),'manifest_sha256':sha(p),'quality':'PARTIAL','owner':'NOT_REVIEWED'}))
