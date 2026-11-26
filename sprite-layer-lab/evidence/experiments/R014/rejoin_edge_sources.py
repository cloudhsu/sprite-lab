"""Bounded source-pixel RGB copies, not new paint or expanded chroma-keying."""
from pathlib import Path
import hashlib,json,math
import numpy as np
from PIL import Image
r=Path(__file__).resolve().parent;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
src=r/'derived/RIGHT-CONTEXT-A02';dst=r/'derived/RIGHT-CONTEXT-A02-EDGES';dst.mkdir(parents=True,exist_ok=False)
keys=json.loads((r/'contracts/production-v1.json').read_text(encoding='utf-8'))['new_unique_phases'];rows=[];atlas=Image.new('RGBA',(1536,1024))
for index,key in enumerate(keys):
 path=src/(key+'-native.png');a=np.array(Image.open(path).convert('RGBA'));out=a.copy();rgb=a[:,:,:3].astype('int16');alpha=a[:,:,3];excess=np.minimum(rgb[:,:,0],rgb[:,:,2])-rgb[:,:,1]
 bad=(alpha>=32)&(excess>60)&(rgb[:,:,0]>100)&(rgb[:,:,2]>100);good=(alpha>=160)&(excess<=15)
 mappings=[];unresolved=[]
 for y,x in np.argwhere(bad):
  candidates=[]
  for dy in range(-3,4):
   for dx in range(-3,4):
    qy,qx=int(y+dy),int(x+dx)
    if not(0<=qy<512 and 0<=qx<512) or not good[qy,qx]:continue
    green_delta=abs(int(rgb[qy,qx,1])-int(rgb[y,x,1]))
    if green_delta>32:continue
    # Nearest clean material first; green is unaffected by a pure-magenta mix.
    score=dx*dx+dy*dy+green_delta*.04;candidates.append((score,qy,qx))
  if not candidates:unresolved.append([int(x),int(y)]);continue
  _,qy,qx=min(candidates);out[y,x,:3]=a[qy,qx,:3]
  color=a[qy,qx,:3].astype('int16');material='skin' if color[0]-color[1]>=20 and color[1]-color[2]>=5 else 'steel' if color.mean()>=90 and np.ptp(color)<50 else 'dark_ink_or_cloth'
  mappings.append({'destination_xy':[int(x),int(y)],'source_xy':[qx,qy],'source_RGBA':a[qy,qx].tolist(),'destination_alpha_retained':int(a[y,x,3]),'material_proxy':material})
 changed=np.any(a!=out,axis=2);assert not (changed&~bad).any();assert np.array_equal(a[:,:,3],out[:,:,3])
 Image.fromarray(out).save(dst/(key+'-native.png'));Image.fromarray(out).resize((1254,1254),Image.Resampling.LANCZOS).save(dst/(key+'-complete.png'));Image.fromarray((changed*255).astype('uint8')).save(dst/(key+'-source-copy-mask.png'))
 atlas.alpha_composite(Image.fromarray(out),((index%3)*512,(index//3)*512))
 rows.append({'frame':key,'source_sha256':sha(path),'output_sha256':sha(dst/(key+'-native.png')),'original_flagged_pixels':int(bad.sum()),'source_copy_pixels':int(changed.sum()),
  'outside_mask_RGBA_difference':0,'alpha_difference':0,'mappings':mappings,'unresolved_flagged_pixels':unresolved})
atlas.save(dst/'atlas.png')
for name,color in [('light','#eef2ef'),('dark','#202934')]:
 bg=Image.new('RGBA',atlas.size,color);bg.alpha_composite(atlas);bg.convert('RGB').save(dst/('keyed-'+name+'.png'))
report={'id':'R014-SOURCED-EDGE-REJOIN-v1','operation':'CopyRGBfromsamepartwithin3nativepixels,keepdestinationalpha;no newcolorsdrawn,nochangedhandcontour,lengthorpose',
 'mask_rule':'alpha>=32,magentaexcess>60,R/B>100;fixedatreviewed282pixels','selection_rule':'opaqueishcleanneighbor,magentaexcess<=15,green_delta<=32,nearestspatial+green;unmatchedremainunresolved',
 'new_generation_calls':0,'total_source_copy_pixels':sum(v['source_copy_pixels'] for v in rows),'unresolved_pixels':sum(len(v['unresolved_flagged_pixels']) for v in rows),'rows':rows,
 'limits':'Approximate material/color repair,not originalcolorrecovery or handanatomyacceptance. No keythreshold widening.'}
(r/'checks/RIGHT-CONTEXT-A02-source-edge-rejoin.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='rows'}))
