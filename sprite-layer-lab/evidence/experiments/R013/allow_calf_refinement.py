from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
review=r/'reviews/ASTRA-calf-refinement-preflight.md';assert 'MODEL_TRIAL_ALLOWED' in review.read_text(encoding='utf-8')
assert len(list((r/'attempts').glob('*/request.json')))==1
job=r/'attempts/R013-NW-F05-CALF-JOINS-A02';assert not (job/'request.json').exists()
proof=r/'contracts/calf-trial-preflight-v2.json'
with proof.open('x',encoding='utf-8') as f:json.dump({'status':'MODEL_TRIAL_ALLOWED','call_number':2,'stop_after_this_call':True,'review_sha256':sha(review),'contract_sha256':sha(r/'contracts/calf-refinement-v2.json'),'recorded_at_utc':datetime.now(timezone.utc).isoformat()},f,ensure_ascii=False,indent=2);f.write('\n')
holdpath=p/'runtime/generation-hold.json';old=holdpath.read_bytes();(r/'history'/('generation-hold-before-A02-'+hashlib.sha256(old).hexdigest()+'.json')).write_bytes(old);hold=json.loads(old)
hold.setdefault('completed_trial_jobs',[]).append('R013-NW-F05-PAIRED-BOOTS-A01')
hold['allowed_trial_jobs']={job.name:{'preflight':proof.relative_to(p).as_posix(),'preflight_sha256':sha(proof),'single_use_via_attempt_exclusive_files':True}}
hold['note']='FinalR013calf-onlytrial;pairedfootpixelsprotectedatcomposition.Nomorecallsafterthisone.'
holdpath.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Allowed final calf-only raw call2of2.')
