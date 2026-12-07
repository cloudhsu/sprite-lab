"""Bounded A02 alternative: isolate the RIGHT plate; remove opposite-shoulder lure."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image,ImageFilter
r=Path(__file__).resolve().parent;p=r.parents[2]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rel=lambda f:f.relative_to(p).as_posix()
read=lambda f:json.loads(f.read_text(encoding='utf-8'))
job=r/'attempts/R016-NE-PAULDRON-A02';job.mkdir(exist_ok=False)
out=r/'guides/NE-isolated-v3';out.mkdir(exist_ok=False)
layout=read(r/'contracts/layout-NE.json');target=Image.open(r/'guides/NE/CAP-and-socket-seven-context.png').convert('RGBA');a=np.array(target);rgb=a[:,:,:3].astype('int16');a[(np.minimum(rgb[:,:,0],rgb[:,:,2])-rgb[:,:,1])>25]=0
Image.fromarray(a).save(out/'RIGHT-cap-and-short-inner-socket-only.png')
style=Image.new('RGBA',(1536,1024));mappings=[]
for i,row in enumerate(layout['frames']):
 key=row['frame'];folder=r/f'inputs/NE/{key}';body=np.array(Image.open(folder/'BODY-original512.png').convert('RGBA'));core=np.array(Image.open(folder/'old-plate-core-mask512.png'))>0
 mask=np.array(Image.fromarray((core*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)))>0
 protect=np.array(Image.open(folder/'protected-head-mask512.png'))>0;mask&=~protect
 isolated=body.copy();isolated[~mask]=0
 if core.any():
  y,x=np.where(core);g=np.array(Image.open(folder/'guide-cap-mask512.png'))>0;gy,gx=np.where(g);dx,dy=np.rint([gx.mean()-x.mean(),gy.mean()-y.mean()]).astype(int)
 else:raise ValueError('NE old right steel style missing '+key)
 shifted=Image.new('RGBA',(512,512));shifted.alpha_composite(Image.fromarray(isolated),(int(dx),int(dy)))
 x0,y0,x1,y1=row['crop_native512'];tile=shifted.crop((x0,y0,x1,y1)).resize((384,512),Image.Resampling.NEAREST);style.alpha_composite(tile,((i%4)*384,(i//4)*512))
 mappings.append({'frame':key,'actual_right_plate_core_center':[float(x.mean()),float(y.mean())],'input_style_only_translation':[int(dx),int(dy)],'mask_dilation_native':4,'opposite_shoulder_removed':True})
style.save(out/'ONLY-actual-RIGHT-metal-and-edge-style.png')
(out/'style-isolation-record.json').write_text(json.dumps(mappings,indent=2)+'\n',encoding='utf-8')
prompt='''Same white-haired swordsman equipment: curved gray steel RIGHT shoulder pauldron, dark navy fabric, crisp dark line art, solid flat fills and two-step cel shading. Generate only the independent shoulder armor and its short inner/lower padded socket. No character, head, arms, hands, sword, opposite shoulder, background, haze, gradient or magenta.

Exactly ONE 1536x1024 transparent RGBA image. Four columns by two rows, 384x512 cells. F01,F02,F03,F04 / F05,F06,F07,EMPTY. Each cell has a FIXED 96x128 native crop enlarged4x. The gray metal is near x192,y200 in EVERY cell. Follow the actual gray target pixels, not a human silhouette. Do not relocate the armor towards the left edge of a cell. Leave the last cell completely transparent.

This is the ANATOMICAL RIGHT shoulder of a character facing northeast, seen from behind and their right side. The INNER attachment to the collar and upper back is on the LEFT / upper-left side of the pauldron in image space. The outer curved armor rim extends RIGHT / lower-right above the right upper-arm sleeve. Any small navy support must tuck LEFT towards the body and below the metal; absolutely no pointed fabric strap sticking RIGHT into empty air. The independent gray armor lies ABOVE the proximal sleeve in final assembly. Preserve phase-specific tilt, perspective and the metal footprint. Draw a curved steel shell with a clean ink rim, not a sphere, block or flat 3D render. Never mirror the character or borrow the opposite shoulder.

Image1 is an isolated edit target containing only the correct RIGHT cap and a short navy socket. Keep its per-cell METAL center, extent and perspective. Image2 contains ONLY the real RIGHT pauldron and a few pixels of nearby navy cloth, already aligned into these same crops; use its finish and right-side curved rim. There is no left pauldron in this reference. Image3 is the 3D full metal geometry for angle only. Complete every steel face and retain its full component, including portions later hidden during composition. No extra anatomy. Exactly one raw image call, no cleaned second variant.

INPUTS:
'''
refs=[]
for role,f in [('ISOLATED_RIGHT_CAP_EDIT_TARGET',out/'RIGHT-cap-and-short-inner-socket-only.png'),('ONLY_ACTUAL_RIGHT_CAP_STYLE_NOT_LEFT',out/'ONLY-actual-RIGHT-metal-and-edge-style.png'),('RIGHT_CAP_3D_ANGLE_ONLY',r/'guides/NE/CAP-geometry-only.png')]:
 prompt+=role+': '+str(f)+'\n';refs.append({'role':role,'path':str(f),'sha256':sha(f)})
(job/'prompt.txt').write_text(prompt,encoding='utf-8')
(job/'inputs.json').write_text(json.dumps({'attempt_id':job.name,'round_id':'R016','direction':'NE','frame_ids':[v['frame'] for v in layout['frames']],'references':refs,'change':'A01wrongside;isolatedRIGHTonly removesleft-shoulderstylelure;innerLEFTouterRIGHTexplicit','requested_orchestrator_model':'gpt-6-luna','backing_image_model':None},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(r/'contracts/queue-NE-repair.json').write_text(json.dumps({'jobs':[job.name]},indent=2)+'\n',encoding='utf-8')
print(job.name)
