from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parent;project=root.parents[2];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
job=root/'attempts/R009-NW-F05-BOOT-STYLE-A02';assert not (job/'request.json').exists()
review=root/'reviews/ASTRA-boots-A01.md';assert review.is_file()
pf={'status':'MODEL_TRIAL_ALLOWED','trial_kind':'SECOND_FINAL_BOUNDED_BOOT_REPAIR','job':job.name,
 'created_at_utc':datetime.now(timezone.utc).isoformat(),'scope':'OnlyNW/F05bootstyling/projection;not64framebatch.',
 'basis':'AstrareviewedA01footprojectiondriftandsecondtrialmethod;rootreviewedexplicitsole/shingraphicpositions.Guideonlysendsgeometry,noboxappearance.',
 'evidence':[{'path':p.relative_to(project).as_posix(),'sha256':sha(p)} for p in [review,root/'contracts/orientation-retry-v2.json',root/'inputs/sole-and-shin-position-guide.png']],
 'stop_after_call':True,'final_candidate':False}
path=root/'contracts/orientation-trial-preflight-v2.json';path.write_text(json.dumps(pf,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
hp=project/'runtime/generation-hold.json';old=hp.read_bytes();history=root/'history'/('hold-before-A02-'+hashlib.sha256(old).hexdigest()+'.json');history.write_bytes(old)
hold=json.loads(old);hold['allowed_trial_jobs']={job.name:{'preflight':path.relative_to(project).as_posix(),'preflight_sha256':sha(path),'single_use_via_attempt_exclusive_files':True}};hp.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Second and final boot trial allowed; no wider generation.')
