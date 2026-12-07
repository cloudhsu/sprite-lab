"""Release only named, hash-bound R015 attempts after retained actual review."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,json,hashlib
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
a=argparse.ArgumentParser();a.add_argument('--review',required=True);a.add_argument('directions',nargs='+');args=a.parse_args()
review=r/args.review;assert review.is_file();text=review.read_text(encoding='utf-8');assert 'MODEL_TRIAL_ALLOWED' in text
jobs=[j for d in args.directions for j in json.loads((r/f'contracts/queue-{d}.json').read_text())['jobs']]
proof=r/'contracts'/('preflight-'+'-'.join(args.directions)+'.json');assert not proof.exists()
proof.write_text(json.dumps({'status':'MODEL_TRIAL_ALLOWED','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'review':{'path':review.relative_to(p).as_posix(),'sha256':sha(review)},'jobs':{j:{'prompt_sha256':sha(r/f'attempts/{j}/prompt.txt'),'inputs_sha256':sha(r/f'attempts/{j}/inputs.json')} for j in jobs},'contract_sha256':sha(r/'contracts/production-v1.json'),'art_acceptance':'NOT_REVIEWED'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
hp=p/'runtime/generation-hold.json';old=hp.read_bytes();hist=r/'history';hist.mkdir(exist_ok=True)
snapshot=hist/('hold-before-'+proof.stem+'-'+hashlib.sha256(old).hexdigest()+'.json');snapshot.write_bytes(old)
hold=json.loads(old)
for j in jobs:
 assert not (r/f'attempts/{j}/request.json').exists()
 hold['allowed_trial_jobs'][j]={'preflight':proof.relative_to(p).as_posix(),'preflight_sha256':sha(proof)}
hp.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Released '+str(len(jobs))+' exact jobs; global hold remains active.')
