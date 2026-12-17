"""Pure read-only source export; root already wrote the one-shot authorization."""
import argparse,hashlib,json
import face_trial_v5 as guard
p=argparse.ArgumentParser();p.add_argument('--job',required=True,choices=guard.JOBS);a=p.parse_args()
frozen=guard.verify();job=guard.BASE/'attempts'/a.job;claim=guard.read(job/'dispatch-claim.json');export=guard.read(job/'source-export.json')
if guard.sha(guard.HOLD)!=guard.read(guard.BASE/'checks/lease-A05.json')['leased_sha256']:raise ValueError('Lease changed')
source=frozen[job/'direct-call.js'];digest=hashlib.sha256(source).hexdigest()
if claim['preflight_sha256']!=guard.sha(guard.BASE/'preflight-v5.json') or claim['direct_script_sha256']!=digest:raise ValueError('Claim/source mismatch')
if export['job_id']!=a.job or export['source_sha256']!=digest or export['dispatch_claim_sha256']!=guard.sha(job/'dispatch-claim.json') or not export['exclusive_export']:raise ValueError('Root export authorization mismatch')
if (job/'raw.png').exists() or (job/'gui-result.json').exists():raise ValueError('Already generated')
print(json.dumps({'job_id':a.job,'sha256':digest,'source':source.decode('utf-8')},ensure_ascii=False))
