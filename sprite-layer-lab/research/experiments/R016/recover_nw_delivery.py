"""Recover exact NW artifact and restore N from its exact artifact; no generation."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,shutil
r=Path(__file__).resolve().parent
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
n=r/'attempts/R016-N-PAULDRON-A01';nw=r/'attempts/R016-NW-PAULDRON-A01'
assert not (nw/'raw.png').exists()
ns=Path(read(n/'response.txt')['raw_source']);nws=Path(read(nw/'response.txt')['raw_source'])
expected=read(r/'checks/R016-N-V001/composition.json')['raw_sha256']
assert sha(ns)==expected and sha(n/'raw.png')==sha(nws)!=expected
wronghash=sha(n/'raw.png');hist=r/'history'/('N-raw-overwritten-by-NW-'+wronghash+'.png');shutil.copyfile(n/'raw.png',hist)
shutil.copyfile(nws,nw/'raw.png');shutil.copyfile(ns,n/'raw.png')
assert sha(n/'raw.png')==expected and sha(nw/'raw.png')==wronghash
record={'status':'EXACT_CALL_DELIVERY_RECOVERED','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'reason':'NW worker copied its exact NW artifact into the prior N destination. No image generation retry. NW execution raw_exists=false remains unchanged. N restored from its own exact retained artifact.','N_source':str(ns),'N_restored_sha256':expected,'NW_source':str(nws),'NW_recovered_sha256':wronghash,'overwritten_bytes_preserved_at':str(hist),'original_NW_execution':read(nw/'execution.json'),'response_destination_error_retained':True}
(nw/'delivery-amendment.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(r/'checks/N-NW-raw-delivery-recovery.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(record))
