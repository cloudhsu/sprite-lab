from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parent;old=r.parent/'R015/checks';rows=[]
for name in ['qa-directions.mjs','qa-docs.mjs']:
 source=old/name;target=r/'checks'/name
 text=source.read_text(encoding='utf-8')
 if name=='qa-docs.mjs':text=text.replace('R015','R016')
 with target.open('x',encoding='utf-8') as f:f.write(text)
 rows.append({'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'target':str(target),'change':'none;genericversionarguments' if name=='qa-directions.mjs' else 'R015 sections -> R016 sections'})
(r/'checks/browser-script-provenance.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
(r/'checks/browser-all-A01').mkdir(exist_ok=False)
