"""Save the actual transformed layers and verify pixel-exact recomposition.

Existing renders/recipes stay immutable. Native source masks remain separately
available; per-frame masks here are the effective alpha of each rendered layer.
"""
from pathlib import Path
import json,hashlib,sys,copy
from datetime import datetime,timezone
import numpy as np
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
url=lambda p:'../'+p.relative_to(project).as_posix()
def put(p,value):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
labels={'UPPER':'上臂','FOREARM':'前臂','BLADE':'完整劍刃','HAND_GRIP_GUARD':'右手／握柄／護手','BODY_WITH_NEAR_EMPTY_LEFT_ARM':'身體／近側空左手'}
for version in sys.argv[1:]:
    index=json.loads((root/'composites'/version/'index.json').read_text(encoding='utf-8'))
    dest=root/'frame-layers'/version;dest.mkdir(parents=True,exist_ok=False)
    checks=[];contact=Image.new('RGB',(512*4,560*2),'#eaf0ec')
    for i,frame in enumerate(index['frames']):
        folder=dest/frame['id'];folder.mkdir()
        recipe_path=project/'viewer'/frame['composition_record']
        recipe=json.loads(recipe_path.read_text(encoding='utf-8'))
        size=tuple(recipe['canvas']);combined=Image.new('RGBA',size,(0,0,0,0));layers=[];items=[]
        for order,op in enumerate(recipe['operations'],1):
            base=project if op.get('path_base')=='project_root' else root
            source=(base/op['source_path']).resolve()
            assert sha(source)==op['source_sha256'],source
            im=Image.open(source).convert('RGBA')
            if 'source_to_cell_matrix' in op:
                m=np.asarray(op['source_to_cell_matrix']);inverse=np.linalg.inv(m[:,:2]);bias=-inverse@m[:,2]
                rendered=im.transform(size,Image.Transform.AFFINE,(inverse[0,0],inverse[0,1],bias[0],inverse[1,0],inverse[1,1],bias[1]),resample=Image.Resampling.BICUBIC)
            else:
                rendered=Image.new('RGBA',size,(0,0,0,0));rendered.alpha_composite(im,tuple(op['translation']))
            path=folder/f"{order:02}-{op['source_id']}.png";rendered.save(path)
            mask_path=path.with_name(path.stem+'-alpha.png');rendered.getchannel('A').save(mask_path)
            combined.alpha_composite(rendered)
            label=f"{order} · {labels[op['source_id']]}"
            layers.append({'id':op['source_id'],'label':label,'image':url(path),'sha256':sha(path)})
            items.append({'draw_order':order,'source_path':source.relative_to(project).as_posix(),'source_sha256':sha(source),'rendered_path':path.relative_to(root).as_posix(),'rendered_sha256':sha(path),'effective_alpha_path':mask_path.relative_to(root).as_posix(),'effective_alpha_sha256':sha(mask_path),'native_mask_path':op.get('source_mask_path'),'native_mask_sha256':op.get('source_mask_sha256')})
            frame['sources'].append({'label':f"{label} 逐格 alpha 遮罩",'path':url(mask_path)})
            frame['sources'].append({'label':f"{label} 原始部件",'path':url(source)})
        final_path=(project/'viewer'/frame['image']).resolve()
        equal=np.array_equal(np.asarray(combined),np.asarray(Image.open(final_path).convert('RGBA')))
        assert equal,f'Recomposition differs: {version} {frame["id"]}'
        record={'version':version,'frame':frame['id'],'source_recipe_sha256':sha(recipe_path),'layers':items,'recomposed_pixels_equal_existing_final':equal,'final_sha256':sha(final_path)}
        put(folder/'layers.json',record)
        frame['layers']=layers
        frame['sources'].append({'label':'逐格圖層與重組核對記錄','path':url(folder/'layers.json')})
        checks.append({'frame':frame['id'],'layers':len(items),'recomposed_pixels_equal_existing_final':equal})
        diagnostic=(project/'viewer'/next(x['image'] for x in frame['diagnostics'] if x['id']=='unoccluded')).resolve()
        bg=Image.new('RGBA',size,'#eaf0ec');bg.alpha_composite(Image.open(diagnostic).convert('RGBA'))
        contact.paste(bg.convert('RGB').resize((512,512),Image.Resampling.LANCZOS),((i%4)*512,(i//4)*560))
        ImageDraw.Draw(contact).text(((i%4)*512+16,(i//4)*560+526),frame['id']+' / '+version+' / complete arm',fill='#23443a')
    contact_path=root/'previews'/version/'NW-unoccluded-contact.png';contact.save(contact_path)
    put(dest/'index.json',index)
    put(root/'checks'/f'{version}-recomposition.json',{'timestamp_utc':datetime.now(timezone.utc).isoformat(),'version':version,'status':'PASS_PIXELS','scope':'Actual retained transformed layer RGBA recomposition only; no anatomy or aesthetic verdict.','frames':checks,'unoccluded_contact':contact_path.relative_to(root).as_posix()})
    print(json.dumps({'version':version,'frames':len(checks),'actual_layers':sum(x['layers'] for x in checks),'pixel_recomposition':'PASS'}))
