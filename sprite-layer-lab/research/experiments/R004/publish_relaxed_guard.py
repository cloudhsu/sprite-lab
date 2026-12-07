from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parent;project=root.parents[2];base=root/'variants/V05'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
url=lambda p:'../'+p.relative_to(project).as_posix()
path=project/'viewer/catalog.json';catalog=json.loads(path.read_text(encoding='utf-8'))
assert not any(x['id']=='R004-G3D-V05' for x in catalog['versions'])
with (root/'checks/catalog-before-V05.json').open('x',encoding='utf-8') as f:json.dump(catalog,f,ensure_ascii=False,indent=2)
entry=json.loads((base/'catalog-entry.json').read_text(encoding='utf-8'));entry['scene_camera']=url(base/'projection/camera.json');entry['label']+='／自然下垂持劍'
entry['note']='動作已有使用者正向回饋；本版依回饋修正首尾自然垂劍，不再為露劍而向外張。仍是3D底稿，非完成美術。'
labels={'01-RIGHT-BACK':'遠側右臂／劍片段','02-BODY':'身體／空左臂／雙腿','03-RIGHT-FRONT':'近側右臂／劍片段','04-LINES':'幾何輪廓線'}
for direction in entry['directions'].values():
    direction['note']=entry['note']
    for frame in direction['frames']:
        frame['scene_mesh']=url(base/f'model/{frame["id"]}-mesh.json')
        for mode in frame['diagnostics']:
            if mode['id']=='xray':mode['id']='unoccluded'
        for layer in frame['layers']:layer['label']=labels[layer['id']]
catalog['versions'].append(entry);path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
old=root/'variants/V04';rig=json.loads((base/'model/rig-v5.json').read_text(encoding='utf-8'))
for i in [0,6,7]:assert rig['frames'][i]['blade_axis']==[0.,0.,-1.]
assert rig['frames'][0]['joints']['tip'][2]>.02
checks=[]
for i in range(2,7):
    key=f'F{i:02}';same=sha(old/f'model/{key}-mesh.json')==sha(base/f'model/{key}-mesh.json');assert same
    for view in entry['directions']:
        equal=sha(old/f'renders/{view}/{key}/color-shading.png')==sha(base/f'renders/{view}/{key}/color-shading.png');assert equal
        checks.append({'view':view,'frame':key,'3D_mesh_unchanged':same,'color_PNG_byte_identical_toV04':equal})
with (root/'checks/V05-isolated-rest-change.json').open('x',encoding='utf-8') as f:json.dump({'rest_blade_vertical_in_world':True,'tip_above_ground_scene_units':rig['frames'][0]['joints']['tip'][2],'attacking_phase_checks':checks,'scope':'Only F01/F07/F08 rest and recovery change; all40 attacking-view renders are byte-identical toV04.'},f,indent=2)
source=root/'checks/qa-guides3d-A03.mjs';code=source.read_text(encoding='utf-8').replace('R004-G3D-V04','R004-G3D-V05')
code=code.replace('for(let index=0;index<8;index++){','for(const index of [0,6,7]){')
code=code.replace("const modes=[...get('inspection').options].map(x=>x.value);assert(modes.length===7", "const modes=[...get('inspection').options].map(x=>x.value).filter(x=>['final','lineart','unoccluded'].includes(x));assert(modes.length===3")
with (root/'checks/qa-guides3d-A04.mjs').open('x',encoding='utf-8',newline='\n') as f:f.write('// Targeted rest-update UI check:3 affected phases x8 views x3 images. Full448-stage verification retained inA03.\n'+code)
print('V05 published;40 attacking renders unchanged, rest blade vertical and above floor.')
