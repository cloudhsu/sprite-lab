"""Record actual final existing Astra delivery-content approval."""
from pathlib import Path
import json,hashlib
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];APP=ROOT/'sprite-layer-lab'
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
requirements=read(BASE/'checks/requirements.json');assert len(requirements['requirements'])==25 and sum(len(q['evidence']) for q in requirements['requirements'])==90
for q in requirements['requirements']:
    for row in q['evidence']:assert sha(ROOT/row['path'])==row['sha256']
p=BASE/'reviews/astra-final-handoff.json'
with p.open('x',encoding='utf8') as f:
    json.dump({'status':'APPROVED_RESEARCH_DELIVERY_CONTENT_WITH_KNOWN_QUALITY_LIMITS','source':'Root transcription of actual existing /root/astra_art_review final response; not a verbatim quote','reviewed':{'handoff_sha256':sha(APP/'DELIVERY_HANDOFF.md'),'request_sha256':sha(BASE/'REQUEST.md'),'requirements_sha256':sha(BASE/'checks/requirements.json'),'requirement_rows':25,'evidence_references_hash_verified':90},'findings':['No missing required deliveryevidence found againstfulloriginalrequest','Freshreplay64main+1local exactlyequal;48inventories19001entries195snapshots receipt scope clear','64exposures56poses and17uniqueDrows19Dfacets arequalitylimited,notallcorrect','R053only65pointS/F02candidate,notappliedS8;live1x/hand/boot/weightbearingunknown;ownerNOT_REVIEWED','All55covers inspected in3sheets, largestseries theme;55posts330images6published49draft','ENTRY0.46correctlypointsMETHOD0.39 andretainsR016used0.16history'],'root_remaining_gate':'FreshUIandfinalcommit/push/remote readback are rootresponsibility; reviewerdoesnotdeclaregoalcomplete','formal_skill_export':'NOT_PERFORMED','owner_review':{'status':'NOT_REVIEWED'}},f,ensure_ascii=False,indent=2);f.write('\n')
print('EXISTING_ASTRA_FINAL_HANDOFF_APPROVAL_RECORDED')
