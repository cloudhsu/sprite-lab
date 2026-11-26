"""Exact call source resolution, with explicit hash-bound event amendment only."""
from pathlib import Path
import hashlib,json
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def resolve_image_source(job):
 job=Path(job);response=json.loads((job/'response.txt').read_text(encoding='utf-8'));raw=job/'raw.png';source=Path(response['raw_source'])
 if source.is_file() and sha(source)==sha(raw):return source,{'status':'EXACT_RESPONSE_SOURCE_HASH_MATCH'}
 proof=job/'source-provenance-amendment.json'
 if not proof.is_file():raise ValueError('Missing or mismatched exact call source; no global/latest fallback: '+str(source))
 data=json.loads(proof.read_text(encoding='utf-8'));assert data['status']=='VERIFIED_EVENT_AND_RAW_MATCH'
 for name,key in [('response.txt','response_sha256'),('events.jsonl','events_sha256'),('raw.png','raw_sha256')]:assert sha(job/name)==data[key]
 source=Path(data['verified_source']);assert source.is_file() and sha(source)==data['verified_source_sha256']==sha(raw)
 return source,{'status':'EXPLICIT_EVENT_AMENDMENT','amendment_path':str(proof),'amendment_sha256':sha(proof),'reported_source':response['raw_source'],'verified_source':str(source),'reason':data['reason']}
