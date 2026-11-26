"""Keep global hold active; allow this exact reviewed one-image experiment."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
import numpy as np
root=Path(__file__).resolve().parent;project=root.parents[2];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
review=root/'reviews/ASTRA-guide-V02.json';data=json.loads(review.read_text(encoding='utf-8'))
assert data['status']=='MODEL_TRIAL_ALLOWED',data
rigpath=root/'guide-variants/V02/model/F05-left-hand-rig.json';rig=json.loads(rigpath.read_text(encoding='utf-8'))
assert abs(rig['upper_arm_length']-.31)<1e-9 and abs(rig['anatomical_forearm_length']-.235)<1e-9
assert abs(rig['shoulder_twist_relative_shortest_swing_deg'])<10
assert rig['forearm_extra_roll_deg']==rig['wrist_flex_extension_deg']==rig['wrist_radial_ulnar_deviation_deg']==0
assert abs(rig['basis_t_d_p_det']-1)<1e-9
files=[rigpath,review,root/'reviews/ASTRA-guide-V02.md',root/'guide-variants/V02/guides/F05-BODY-target.png',root/'guide-variants/V02/guides/LEFT-hand-NW-detail.png',root/'guide-variants/V02/guides/LEFT-arm-multiview.png']
preflight={'status':'MODEL_TRIAL_ALLOWED','job':'R008-NW-F05-BODY-A01','created_at_utc':datetime.now(timezone.utc).isoformat(),
 'root_review':'Actual guide/multi-view checked;fixedLEFT chirality,neutral wrist,moderate FK controls and separate true carpal semantics.',
 'Astra_review':'See exact retained review and JSON;not final art acceptance.',
 'root_math_checks_pass':True,'final_candidate_acceptance':False,'single_image_only':True,
 'limits':['Simplified hand and shoulder model,not medical certification.','Only off-hand pose changed,main lunge/body preserved.','Generated pixels must be re-reviewed;may fail.'],
 'evidence':[{'path':p.relative_to(project).as_posix(),'sha256':sha(p)} for p in files]}
path=root/'contracts/model-trial-preflight-v1.json'
with path.open('x',encoding='utf-8') as f:json.dump(preflight,f,ensure_ascii=False,indent=2);f.write('\n')
holdpath=project/'runtime/generation-hold.json';before=holdpath.read_bytes();history=root/'history'/('generation-hold-before-'+hashlib.sha256(before).hexdigest()+'.json');history.parent.mkdir(parents=True,exist_ok=True);history.write_bytes(before)
hold=json.loads(before);assert hold['active'] is True
hold['allowed_trial_jobs']={'R008-NW-F05-BODY-A01':{'preflight':path.relative_to(project).as_posix(),'preflight_sha256':sha(path),'single_use_via_attempt_exclusive_files':True}}
hold['note']='All other jobs remain held. This exact reviewed image-model trial is not a final review candidate.'
holdpath.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (root/'workflow-events.jsonl').open('x',encoding='utf-8') as f:f.write(json.dumps({'timestamp_utc':preflight['created_at_utc'],'step':'S04','status':'SINGLE_MODEL_TRIAL_ALLOWED','preflight':str(path),'final_candidate':False},ensure_ascii=False)+'\n')
print('One reviewed trial allowed; global generation hold remains active.')
