from pathlib import Path
import json
root=Path(__file__).resolve().parent;project=root.parents[2]
url=lambda p:'../'+p.relative_to(project).as_posix()
path=project/'viewer/catalog.json';catalog=json.loads(path.read_text(encoding='utf-8'))
assert not any(x['id']=='R004-G3D-V04' for x in catalog['versions'])
with (root/'checks/catalog-before-V03-V04.json').open('x',encoding='utf-8') as f:json.dump(catalog,f,ensure_ascii=False,indent=2)
labels={'01-RIGHT-BACK':'遠側右臂／劍片段','02-BODY':'身體／空左臂／雙腿','03-RIGHT-FRONT':'近側右臂／劍片段','04-LINES':'幾何輪廓線'}
for name in ['V03','V04']:
    base=root/'variants'/name;entry=json.loads((base/'catalog-entry.json').read_text(encoding='utf-8'));entry['scene_camera']=url(base/'projection/camera.json')
    entry['label']+='／'+('低位持劍輪廓修正' if name=='V03' else '低位持劍＋頸部體積補全')
    for direction in entry['directions'].values():
        for frame in direction['frames']:
            frame['scene_mesh']=url(base/f'model/{frame["id"]}-mesh.json')
            for mode in frame['diagnostics']:
                if mode['id']=='xray':mode['id']='unoccluded'
            for layer in frame['layers']:layer['label']=labels[layer['id']]
    catalog['versions'].append(entry)
path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
source=root/'checks/qa-guides3d.mjs'
with (root/'checks/qa-guides3d-A02.mjs').open('x',encoding='utf-8',newline='\n') as f:f.write(source.read_text(encoding='utf-8').replace('R004-G3D-V02','R004-G3D-V04'))
print('Published V03/V04; all prior previews retained.')
