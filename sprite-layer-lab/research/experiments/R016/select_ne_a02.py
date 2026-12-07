from pathlib import Path
import json,importlib.util
import numpy as np
from PIL import Image
from isolate_ink_source import isolate
r=Path(__file__).resolve().parent
helper=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\scripts\sprite2d\sprite2d_pixels.py');spec=importlib.util.spec_from_file_location('shared_pixels',helper);pixels=importlib.util.module_from_spec(spec);spec.loader.exec_module(pixels)
raw=np.array(Image.open(r/'attempts/R016-NE-PAULDRON-A02/raw.png').convert('RGBA'));a=pixels.key_magenta(raw.copy(),90,160);rows=[]
layout=json.loads((r/'contracts/layout-NE.json').read_text(encoding='utf-8'))
for i,row in enumerate(layout['frames']):
 tile=Image.fromarray(a).crop(((i%4)*384,(i//4)*512,(i%4+1)*384,(i//4+1)*512)).resize((96,128),Image.Resampling.LANCZOS);full=Image.new('RGBA',(512,512));full.alpha_composite(tile,tuple(row['crop_native512'][:2]));arr,keep,metal=isolate(np.array(full),row['shoulder_expected_native512']);y,x=np.where(metal);target=np.array(Image.open(r/f'inputs/NE/{row["frame"]}/guide-cap-mask512.png'))>0;ty,tx=np.where(target);ob=[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)];ex=[int(tx.min()),int(ty.min()),int(tx.max()+1),int(ty.max()+1)];ratio=min((ex[2]-ex[0])/(ob[2]-ob[0]),(ex[3]-ex[1])/(ob[3]-ob[1]));rows.append({'frame':row['frame'],'actual_metal_bbox':ob,'target_metal_bbox':ex,'fit_ratio':ratio})
scale=round(float(np.median([v['fit_ratio'] for v in rows])),4)
selection={'NE':{'attempt':'R016-NE-PAULDRON-A02','rigid_registration':False,'ink_isolation':True,'uniform_component_scale':scale,'scale_basis':'median seven measured metal-to-guide bbox fit ratios,one same scale across all phases','observations':rows},'status':'SOURCE_SELECTED_FOR_COMPOSITION_NOT_ART_ACCEPTED'}
f=r/'contracts/source-selection-v1.json'
with f.open('x',encoding='utf-8') as out:json.dump(selection,out,ensure_ascii=False,indent=2);out.write('\n')
print(json.dumps(selection))
