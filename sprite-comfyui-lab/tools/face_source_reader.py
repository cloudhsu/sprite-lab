"""One-shot export of the same verified script bytes; no image/model call here."""
import argparse,hashlib,json
from datetime import datetime,timezone
import face_trial_v4 as guard
p=argparse.ArgumentParser();p.add_argument('--job',required=True,choices=guard.JOBS);a=p.parse_args()
frozen=guard.verify();job=guard.BASE/'attempts'/a.job;claim=guard.read(job/'dispatch-claim.json')
if guard.sha(guard.HOLD)!=guard.read(guard.BASE/'checks/lease-A04.json')['leased_sha256']:raise ValueError('Lease changed')
if claim['preflight_sha256']!=guard.sha(guard.BASE/'preflight-v4.json') or claim['direct_script_sha256']!=hashlib.sha256(frozen[job/'direct-call.js']).hexdigest():raise ValueError('Claim/source mismatch')
if (job/'raw.png').exists() or (job/'gui-result.json').exists():raise ValueError('Already generated')
source=frozen[job/'direct-call.js'];digest=hashlib.sha256(source).hexdigest()
guard.put(job/'source-export.json',{'job_id':a.job,'at_utc':datetime.now(timezone.utc).isoformat(),'source_sha256':digest,'dispatch_claim_sha256':guard.sha(job/'dispatch-claim.json'),'exclusive_export':True})
print(json.dumps({'job_id':a.job,'sha256':digest,'source':source.decode('utf-8')},ensure_ascii=False))
