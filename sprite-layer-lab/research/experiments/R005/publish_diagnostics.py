from pathlib import Path
import json
root=Path(__file__).resolve().parent;project=root.parents[2]
path=project/'viewer/catalog.json';catalog=json.loads(path.read_text(encoding='utf-8'))
assert not any(x['id'].startswith('R005-V') for x in catalog['versions'])
with (root/'checks/catalog-before-R005.json').open('x',encoding='utf-8') as f:json.dump(catalog,f,ensure_ascii=False,indent=2)
catalog['versions'].extend(json.loads((root/'catalog-entries.json').read_text(encoding='utf-8')))
path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('R005 three diagnostic variants published in same viewer.')
