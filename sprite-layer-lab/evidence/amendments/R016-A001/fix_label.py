"""Post-freeze display-only correction; keep R016-C001 and all artifacts intact."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
a=Path(__file__).resolve().parent;p=a.parents[2]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
catfile=p/'viewer/catalog.json';old=catfile.read_bytes();cat=json.loads(old);row=next(v for v in cat['versions'] if v['id']=='R016-V002');before=row['label'];assert before.startswith('R016-V001')
(a/'catalog-before.json').write_bytes(old);row['label']='R016-V002 · 八方向／獨立肩甲覆袖根';catfile.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
proof={'id':'R016-A001','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'scope':'viewer/catalog.json one displayed option label only','reason':'The round-owned assembler parameterized the data ID but retained a literal V001 display label. V002 IDs, files, hashes and deep links were already correct.','before_label':before,'after_label':row['label'],'before_catalog_sha256':hashlib.sha256(old).hexdigest(),'after_catalog_sha256':sha(catfile),'frozen_subject':'evidence/experiments/R016/checkpoints/C001/inventory.json','frozen_subject_sha256':sha(p/'evidence/experiments/R016/checkpoints/C001/inventory.json'),'round_files_modified':False,'sprite_pixels_modified':False,'new_image_calls':0,'future_reuse_fix':'Use the version variable in the assembler display label;do not rerun/edit the frozen R016 script.'}
(a/'amendment.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
ep=p/'evolution.jsonl';assert not any(json.loads(x).get('event_id')=='EV-038' for x in ep.read_text(encoding='utf-8').splitlines() if x.strip())
with ep.open('a',encoding='utf-8') as f:f.write(json.dumps({'event_id':'EV-038','type':'R016_DISPLAY_LABEL_AMENDMENT','follows':'EV-037','record':'evidence/amendments/R016-A001/amendment.json','subject':'R016-V002','sprite_pixels_modified':False,'R016_C001_modified':False},ensure_ascii=False)+'\n')
print('R016-V002 display label corrected;frozen artifacts unchanged')
