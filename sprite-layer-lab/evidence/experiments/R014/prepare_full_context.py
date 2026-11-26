"""One bounded context intervention after isolated-arm scale failure."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:
  if isinstance(v,str):out.write(v)
  else:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
contract=json.loads((r/'contracts/production-v1.json').read_text(encoding='utf-8'));keys=contract['new_unique_phases']
atlas=Image.new('RGBA',(1536,1024))
for i,key in enumerate(keys):atlas.alpha_composite(Image.open(r/f'guides/{key}/color-shading.png').resize((512,512),Image.Resampling.LANCZOS),((i%3)*512,(i//3)*512))
target=r/'guides/FULL-six-phase-atlas.png';atlas.save(target)
put(r/'contracts/context-intervention-v1.json',{'id':'R014-CONTEXT-INTERVENTION-v1','created_at_utc':datetime.now(timezone.utc).isoformat(),
 'amends':'production-v1.json','reason':'Actual isolatedRIGHT atlas enlarged limb/sword and added shoulderplates;BODY independent draw also shows scale drift. Do not shrink bones or weapon independently.',
 'scope':'One full-context atlas of the same six phases;retain failed separated-source V001. F05 retained,F08reusesF01,criteria/timing/canvas unchanged.',
 'new_call_budget':1,'round_total_cap':8,'call_number':3,'intended_output':'Coherent fullfigures,then reversible visible-part partitions of SAME AI raster if selected.',
 'limits':'Visible-part partitions do not prove complete occluded2D arm/sword source. Retain full3D chain metadata and record hidden2DsourceUNKNOWN. This is production repair,not a controlled A/B success-rate study.',
 'edit_target_sha256':sha(target),'criteria_relaxed':False})
refs=[('EDIT_TARGET_SIX_FULL_PHASES',target),('IDENTITY_STYLE_ONLY_NOT_POSE',r.parent/'R013/composites/R013-V003/NW-F05.png'),
 ('SAME_LEFT_ARM_ANATOMY_ONLY',r/'guides/LEFT-six-phase-detail.png'),('ANATOMICAL_RIGHT_GRIP_ONLY_NOT_CAMERA',r.parent/'R002/previews/RIGHT-A04-hand-detail.png'),
 ('PAIRED_LASTS_ANATOMY_ONLY',r.parent/'R013/guides/paired-lasts-multiview.png')]
identity=(r/'prompts/identity-v1.txt').read_text(encoding='utf-8')
prompt=identity+'''

Use case: sketch-to-render. Edit Image1 IN PLACE into finished2D sprite artwork. Output ONE genuine-transparent1536x1024 PNG containing six COMPLETE figures in the same3x2 grid,512x512 fixed cells. Same character,one NW overhead slash animation.
The six whole figures and their swords MUST STAY at Image1's exact positions,scale,limb proportions and30degree elevated orthographic NW camera. Preserve every cell's transparent margins;do not enlarge figures to fill their cells. Image2 supplies only identity,outfit,ink weight and complete two-step cel finish,not its main-slash pose. Keep organic hair/clothing shapes and smooth anatomy instead of proxy blocks.

Cell1 F01: anatomicalRIGHT hand by hip,sword naturally vertical downward. LEFT hand empty and relaxed. Stable feet.
Cell2 F02: RIGHT elbow bent out and grip rises beside head,sword upward. LEFT hand empty balancing. Same feet asF01.
Cell3 F03: RIGHT grip/guard above crown,high elbow,blade overhead. LEFT hand empty,neutral wrist,foreshortened fingers naturally overlapping.
Cell4 F04: LEFT knee and foot lifting forward,toe slightly up;RIGHT hand high begins forward cut. LEFT hand empty balancing.
Cell5 F06: LEFT lead foot in deep planted lunge,RIGHT rear leg supports;RIGHT hand and blade follow forward-down after impact. LEFT hand empty balancing.
Cell6 F07: hips recover,LEFT foot retracts;RIGHT fist returns to side with blade vertically down. LEFT hand empty relaxed.

Sword is attached to anatomicalRIGHT hand ONLY. Respect actual target depth: far right arm and full sword may be correctly hidden by torso/head/legs;do not move them to the left arm or invent visibility. The body provides scale and attachment context: upper arm and forearm must match the same character's opposite arm,not grow into a large detached sleeve. Pommel,handle,guard center and blade share ONE straight rigid central axis. Never bend the hilt to copy a fist. The complete3D blade length is unchanged even when much of its2D projection is hidden.
Image3 gives SAME anatomicalLEFT forearm/palm/finger structures in each target phase and camera. Preserve wrist alignment,thumb-root side and index-to-little ordering;no mirrored right palm or forced palm rotation to expose thumb. Fingers can naturally overlap inF03. Image4 is right-grip anatomy only,not its camera. Image5 explains opposite medial/lateral shoe-last sides,not placement. LEFT front shoe and RIGHT rear shoe must form a real pair,continuous with calves;follow lifted/grounded angle of Image1.

No effects,weapon trails,cast shadow,floor,gray mist,visible background,reference panels,grid lines,labels,markers,extra hands or extra weapons. Exactly six complete figures,one per original fixed cell. No drawing the anatomy reference as a seventh panel.

ORDERED INPUTS:
'''+ '\n'.join(f'Image{i+1} [{label}]: {path}' for i,(label,path) in enumerate(refs))+'\nInspect only these supplied images. Generate exactly ONE raw transparent PNG.\n'
job=r/'attempts/R014-NW-FULL-CONTEXT-A01';job.mkdir(parents=True,exist_ok=False)
put(job/'prompt.txt',prompt);put(job/'inputs.json',{'action':'atk01','direction':'NW','frames':keys,'intervention':'complete_context_after_isolated_arm_scale_failure',
 'contract_sha256':sha(r/'contracts/context-intervention-v1.json'),'references':[{'order':i+1,'role':label,'path':str(path),'sha256':sha(path)} for i,(label,path) in enumerate(refs)],
 'expected_canvas':[1536,1024],'grid':[3,2],'transparent_background':True,'backing_image_model':None})
print(str(job))
