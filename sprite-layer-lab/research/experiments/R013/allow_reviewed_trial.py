"""Allow only the specifically reviewed new geometry trial in the same Luna."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
review=r/'reviews/ASTRA-asymmetric-boot-guide.md';text=review.read_text(encoding='utf-8')
assert 'MODEL_TRIAL_ALLOWED' in text and '無標記' in text
assert not list((r/'attempts').glob('*/request.json')),'This preflight only permits the first actual call'
proof=r/'contracts/model-trial-preflight-v1.json'
record={'status':'MODEL_TRIAL_ALLOWED','scope':'OneNW/F05rawonly','review':str(review),'review_sha256':sha(review),'contract_sha256':sha(r/'contracts/trial-v1.json'),'known_open_issue':'Newlastsoleboundarydiffersfromoldgraphicproxy;rear+11.8finalpxatonefixedx. Preserveunresolvedresidualandverifyactualregistration/seam,notpassbyguideexistence.','recorded_at_utc':datetime.now(timezone.utc).isoformat()}
with proof.open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
holdpath=p/'runtime/generation-hold.json';old=holdpath.read_bytes();dest=r/'history'/('generation-hold-'+hashlib.sha256(old).hexdigest()+'.json');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(old)
hold=json.loads(old);hold['allowed_trial_jobs']={'R013-NW-F05-PAIRED-BOOTS-A01':{'preflight':proof.relative_to(p).as_posix(),'preflight_sha256':sha(proof),'single_use_via_attempt_exclusive_files':True}};hold['note']='One reviewed R013 asymmetric-boot raw trial; all other unreviewed jobs held. R009 limit unchanged.'
holdpath.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Allowed one reviewed asymmetric paired-boot trial only.')
