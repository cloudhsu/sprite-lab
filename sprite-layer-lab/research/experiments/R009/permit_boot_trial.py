from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parent;project=root.parents[2];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
review=root/'reviews/ASTRA-boot-provenance-and-frame-workflow.md';assert 'BOOT_STYLE_MODEL_TRIAL_ALLOWED' in review.read_text(encoding='utf-8')
job=root/'attempts/R009-NW-F05-BOOT-STYLE-A01'
prompt=job/'prompt.txt';text=prompt.read_text(encoding='utf-8')
text='NW F05: leading anatomicalLEFT foot in the left tile,rear anatomicalRIGHT foot in the right tile. No hands or weapons.\n'+text
prompt.write_text(text,encoding='utf-8')
preflight={'status':'MODEL_TRIAL_ALLOWED','reviewer_status':'BOOT_STYLE_MODEL_TRIAL_ALLOWED','job':job.name,
 'created_at_utc':datetime.now(timezone.utc).isoformat(),'scope':'OnlybothbootsofexistingNW/F05.Nochangeacceptedpose/hands/sword.',
 'root_review':'Actualtarget/refcropviewed;originalblockbootsconfirmedintheAIrawandguide-freeexport.',
 'evidence':[{'path':p.relative_to(project).as_posix(),'sha256':sha(p)} for p in [review,root/'checks/guide-free-replay.json',root/'inputs/boot-edit-target.png',root/'inputs/organic-boot-material-reference.png']],
 'new_frame_acceptance':False,'other_63_frames_not_run':True}
pf=root/'contracts/boot-trial-preflight-v1.json'
with pf.open('x',encoding='utf-8') as f:json.dump(preflight,f,ensure_ascii=False,indent=2);f.write('\n')
holdpath=project/'runtime/generation-hold.json';old=holdpath.read_bytes();history=root/'history'/('hold-before-'+hashlib.sha256(old).hexdigest()+'.json');history.parent.mkdir(parents=True,exist_ok=True);history.write_bytes(old)
hold=json.loads(old);hold['allowed_trial_jobs']={job.name:{'preflight':pf.relative_to(project).as_posix(),'preflight_sha256':sha(pf),'single_use_via_attempt_exclusive_files':True}}
hold['note']='OneNW/F05bootstyletrialallowed;allotherunreviewedgenerationheld.';holdpath.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('One scoped boot repair allowed; accepted pose and hands retained.')
