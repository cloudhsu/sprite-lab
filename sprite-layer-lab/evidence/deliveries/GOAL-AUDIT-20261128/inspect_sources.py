"""Read actual schema variants and runtime versions before the delivery audit."""
from pathlib import Path
import json,platform,importlib.metadata
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];APP=ROOT/'sprite-layer-lab'
rows=[];schemas={}
for folder in sorted((APP/'evidence/experiments').glob('R[0-9][0-9][0-9]')):
    p=folder/'checkpoints/C001/inventory.json'
    if not p.exists():continue
    v=json.loads(p.read_text('utf-8-sig'));fields=tuple(sorted(v));sid=schemas.setdefault(fields,len(schemas)+1);files=v.get('files',[]);rows.append({'round':folder.name,'schema':sid,'files':len(files),'first_path':files[0].get('path') if files else None})
versions={}
for name in ['Pillow','numpy','scipy']:
    try:versions[name]=importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:versions[name]=None
print(json.dumps({'Python':platform.python_version(),'packages':versions,'schemas':[{'id':id,'keys':list(keys)} for keys,id in schemas.items()],'inventories':rows},ensure_ascii=False))
