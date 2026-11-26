"""Keep a keyed whole-body context while painting a complete unoccluded arm."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
import numpy as np
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
read=lambda f:json.loads(f.read_text(encoding='utf-8'))
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:
  if isinstance(v,str):out.write(v)
  else:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
keys=read(r/'contracts/production-v1.json')['new_unique_phases'];atlas=Image.new('RGBA',(1536,1024))
for i,key in enumerate(keys):
 body=np.array(Image.open(r/f'guides/{key}/BODY.png').convert('RGBA'));occupied=body[:,:,3]>0;body[:]=0;body[occupied]=[255,0,255,255]
 context=Image.fromarray(body);context.alpha_composite(Image.open(r/f'guides/{key}/RIGHT.png').convert('RGBA'))
 atlas.alpha_composite(context.resize((512,512),Image.Resampling.LANCZOS),((i%3)*512,(i//3)*512))
target=r/'guides/RIGHT-with-magenta-context.png';atlas.save(target)
refs=[('EDIT_TARGET_CONTEXT_MAGENTA_AND_COMPLETE_RIGHT_ON_TOP',target),
 ('APPEARANCE_AND_WHOLE_CHARACTER_CONTEXT_ONLY_NOT_ANATOMY_TRUTH',r/'attempts/R014-NW-FULL-CONTEXT-A01/raw.png'),
 ('RIGHT_GRIP_ANATOMY_ONLY_NOT_CAMERA',r.parent/'R002/previews/RIGHT-A04-hand-detail.png')]
prompt=(r/'prompts/identity-v1.txt').read_text(encoding='utf-8')+'''

Use case: precise-object-edit / sketch-to-render. Edit Image1 IN PLACE. Output one1536x1024 RGBA PNG,3x2 fixed512square cells. This is a layered production work image,not a final full character sheet.
Image1 contains a solid brightMAGENTA body-shaped placeholder in each cell,and a COMPLETE RIGHT arm/hand/sword drawn ON TOP of that placeholder. MAGENTA is a removable registration/context layer. Keep its exact body silhouette,scale and position,FLAT #FF00FF,no shading,no border,no clothing,no face. Keep outside this work image genuinely transparent. Do not convert the magenta placeholder into a purple character.

PAINT ONLY the gray/navy RIGHT arm/hand/sword in Image1 into finished2D art: complete upper sleeve from shoulder attachment,elbow,gray bracer,anatomicalRIGHT gripping hand,straight handle/pommel/guard/full blade. Keep EXACT projected shoulder/elbow/hand/guard/tip positions and lengths in Image1. The full body-shaped placeholder provides the correct character SCALE: arm and sword must remain proportionate to it,not enlarged to fill the cell. No new shoulder armor: both shoulder plates belong to the magentaBODY. Start the sleeve at its anatomical shoulder attachment. Do not copy a shoulder plate into the elbow or bracer.

All RIGHT art is deliberately VISIBLE ABOVE magenta,including segments that will later hide behind the torso. Do not erase,shorten or occlude any of this source arm or blade. Retain all magenta outside the painted right source. Render no actual head,torso,LEFT arm,legs,boots,extra hands or extra weapons. This work sheet will be de-keyed into a complete source later,and separately composited under the actualBODY.

Image2 is only the same character's clothing/line style and whole-body scale context;its hidden anatomy is NOT evidence to copy. Image1 wins all pose and scale conflicts. Image3 is anatomicalRIGHT thumb root/finger-wrap only,not a palm-facing or upright sword camera. Do not mirror hands. Grip follows the fixed target handle;pommel/handle/guard/blade stay collinear as ONE rigid sword. No bending the handle to match a copied fist.

Cell order F01,F02,F03 / F04,F06,F07. RIGHT owns sword in every cell. F01/F07 lowered arm and straight-down sword. F02 bent raised elbow. F03 raised upper arm nearly straight up,grip above head. F04 high raised arm beginning forward cut. F06 follows down-forward with the original bent arm. Do not copy the exaggerated elbow shapes of the rejected isolated-arm atlas.

Keep crisp outlines and clean alpha on the RIGHT source;no magenta spill,no diffuse glow or mist. Do not outline the magenta context. No labels,dividers,floor,shadow,trail,geometry dots or reference panels. Exactly one work image,not a second cleaned variant.

INPUTS:
'''+ '\n'.join(f'Image{i+1} [{label}]: {path}' for i,(label,path) in enumerate(refs))+'\nInspect only these supplied images;exactly one raw generation.\n'
job=r/'attempts/R014-NW-RIGHT-CONTEXT-A02';job.mkdir(parents=True,exist_ok=False)
put(job/'prompt.txt',prompt);put(job/'inputs.json',{'action':'atk01','direction':'NW','frames':keys,'role':'COMPLETE_RIGHT_WITH_KEYED_CONTEXT',
 'references':[{'order':i+1,'role':label,'path':str(path),'sha256':sha(path)} for i,(label,path) in enumerate(refs)],
 'expected_canvas':[1536,1024],'grid':[3,2],'key_context':'#FF00FF','transparent_outside_context':True,'not_a_final_sprite':True,'backing_image_model':None})
put(r/'contracts/keyed-right-intervention-v1.json',{'id':'R014-KEYED-RIGHT-v1','created_at_utc':datetime.now(timezone.utc).isoformat(),'round_call_number':4,'max_calls_this_intervention':1,
 'original_failure':'isolatedright_scale_elbow_armorFAIL','new_independent_variable':'solid keyed fullbody context,completeRIGHT drawnonTOP for hidden source inspection',
 'criterion_unchanged':['correctRIGHTgrip','full projected shoulder-elbow-grip lengths','one rigid straight sword','noactualshoulderplateinRIGHT','samecellposition','noinkorcolorresidueafterkey'],
 'key_uncertainty':'singlekey cannot uniquely recover semi-alpha truecolors;inspect every grip/guard/tip/shoulder over lightdark;do not widen tolerances to accept failures',
 'edit_target_sha256':sha(target),'source_reference_limits':'FULLisstyle/scalecontextonly;not validatedrightanatomy or occlusion.'})
print(str(job))
