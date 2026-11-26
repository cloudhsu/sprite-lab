"""Freeze two authored atlas prompts; raw generation stays in the existing Luna role."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
r=Path(__file__).resolve().parent;p=r.parents[2]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:
  if isinstance(v,str):out.write(v)
  else:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
identity='Same silver-white layered short hair,navy fitted short coat with pale-gray edging,gray shoulder plates and gray forearm bracers,brown belt,dark trousers and fitted leather boots. Crisp dark line art,complete flat fills,two-step cel shading,consistent light and finish. Anatomical RIGHT is the sword hand;anatomical LEFT is always the empty hand.'
put(r/'prompts/identity-v1.txt',identity)
phases=[('F01','neutral guard,RIGHT fist at hip and sword hanging vertically down;left hand relaxed low'),
 ('F02','raise RIGHT fist to side of head;right elbow bent sideways;left balancing hand slightly raised'),
 ('F03','RIGHT hand and guard above crown of head,raised elbow;torso wound up;blade points upward'),
 ('F04','LEFT foot lifts forward toe slightly up;RIGHT sword begins overhead forward cut,hand high'),
 ('F06','hold LEFT lead lunge,RIGHT hand and sword continue forward-down;left arm balances'),
 ('F07','LEFT foot retracting with slight toe lift,hips rise;RIGHT fist returns to side,sword vertical down')]
shared='''Use case: sketch-to-render.
Create ONE transparent PNG,1536x1024,exactly3columns by2rows of512x512 cells. The first image is an EDIT TARGET,not a loose concept. Retain each cell's original empty margins,subject scale,absolute positions and camera. Do not enlarge small figures to fill cells. Do not rearrange,shift,crop,mirror,rotate or independently normalize any cell. No dividers,labels,reference panels,floor,checkerboard,cast shadows,glow or slash trail. All six cells belong to ONE NW attack animation,not six different characters.
Camera is the target's fixed orthographic30degree elevated NW back-three-quarter view. Match the real target projections and foreshortening,not the screen side inferred from names. Render organic2D clothing/anatomy,not the low-poly proxy. Preserve subject proportion and costume finish across the six cells. Image2 is the existing F05 sprite for IDENTITY/MATERIAL/LINE STYLE only,not its pose. Keep the target phase in every cell.

Cell order left-to-right,top-to-bottom:
'''
rows='\n'.join(f'{i+1}: {key};RIGHT=sword side,LEFT=empty side;{text}.' for i,(key,text) in enumerate(phases))
for role in ['BODY','RIGHT']:
 job=r/f'attempts/R014-NW-{role}-ATLAS-A01';job.mkdir(parents=True,exist_ok=False)
 refs=[('EDIT_TARGET_FIXED_3x2_ATLAS',r/f'guides/{role}-six-phase-atlas.png'),
       ('IDENTITY_STYLE_ONLY_NOT_POSE',r.parent/'R013/composites/R013-V003/NW-F05.png')]
 if role=='BODY':
  refs += [('SAME_LEFT_FOREARM_AND_HAND_SIX_PHASES_DETAIL_NOT_PLACEMENT',r/'guides/LEFT-six-phase-detail.png'),
           ('SAME_LASTS_ANATOMY_ONLY_NOT_PHASE',r.parent/'R013/guides/paired-lasts-multiview.png')]
  specific='''OUTPUT SCOPE: six BODY layers. Head,torso,both shoulder plates,both complete legs and boots,and ONE attached empty anatomicalLEFT upper arm/forearm/hand. The anatomicalRIGHT upper arm below its shoulder plate,RIGHT hand and sword are separate assets and must be ABSENT from this BODY atlas. Do not add a second free arm.
LEFT HAND: Image3 shows each SAME left forearm/hand in the target's exact output camera,corresponding to the six cells. Preserve thumb ROOT side,index-to-little finger order,palm versus dorsum and neutral wrist through the bracer. Do not mirror a gripping right hand onto the left arm. Natural fingers,not cylinders. Keep the hand's target location and size;the detail sheet is anatomy only.
FEET: Image4 explains the SAME LEFT/RIGHT shoe-last pair from extra views,not placement. Preserve each target's asymmetric medial waist,big-toe side,lateral edge and rounded heel,including toe-up LEFT foot inF04/F07. F01/F02/F03 feet remain at the same contacts;F06 retains F05's left lunge contact. Draw a natural continuous calf/ankle with fitted leather,not square blocks or two identical left shoes. Body/hand/foot forms must remain joined organically. The guide shaft is guidance,not a hard polygon silhouette.
'''
 else:
  refs += [('ANATOMICAL_RIGHT_GRIP_ONLY_NOT_VIEW_OR_SWORD_AXIS',r.parent/'R002/previews/RIGHT-A04-hand-detail.png')]
  specific='''OUTPUT SCOPE: six COMPLETE anatomicalRIGHT upper sleeves,elbows,GRAY forearm bracers,RIGHT gripping hands and complete swords. No head,torso,legs,left arm,shoulder armor or effects. These isolated full sources will later be hidden behind the BODY where geometrically correct;do NOT cut off or shorten hidden portions now.
RIGHT GRIP: Image3 is only an anatomicalRIGHT hand thumb-root/thenar/finger-wrap reference,not its palm-facing camera or vertical blade. Rotate the right anatomy naturally to each target grip,never mirror it. The four fingers wrap the handle,thumb opposes them,and wrist continues the bracer. Do not rotate the palm merely to expose the thumb.
SWORD: pommel,handle,guard center and blade form ONE rigid straight sword,all central axes collinear in EVERY CELL. Grip wraps that fixed handle. Do not attach a vertical handle to a diagonal blade. Preserve full source blade length even when it will later be occluded. F01/F07 point straight down in world space without outward flaring;F02/F03/F04 lift through the given distinct positions;F06 points forward-down after the cut.
'''
 prompt=identity+'\n\n'+shared+rows+'\n\n'+specific+'\nEXACT ORDERED INPUTS:\n'+'\n'.join(f'Image{i+1} [{label}]: {path}' for i,(label,path) in enumerate(refs))+'\n\nInspect only these supplied images. Exactly ONE new transparent raw PNG;no composition or additional variants.\n'
 put(job/'prompt.txt',prompt)
 put(job/'inputs.json',{'round':'R014','action':'atk01','direction':'NW','role':role,'frames':[f for f,_ in phases],
  'identity_block_sha256':sha(r/'prompts/identity-v1.txt'),'contract_sha256':sha(r/'contracts/production-v1.json'),
  'references':[{'order':i+1,'role':label,'path':str(path),'sha256':sha(path)} for i,(label,path) in enumerate(refs)],
  'expected_canvas':[1536,1024],'declared_grid':[3,2],'transparent_background':True,'backing_image_model':None})
put(r/'contracts/initial-queue.json',{'jobs':['R014-NW-BODY-ATLAS-A01','R014-NW-RIGHT-ATLAS-A01'],'session_policy':'same Luna,serial,resume exactsession','initial_calls':2,'status':'AWAITING_GUIDE_PREFLIGHT'})
sources=[p/'METHOD.md',p/'GOVERNANCE.md',p/'ART_BRIEF.md',p/'ANIMATION_REVIEW.md',p/'action-timeline.json',p/'tools/invoke_luna.py',p/'tools/export_locked_frame.py',
 Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-art-pipeline\SKILL.md'),Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\SKILL.md'),
 Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\references\codex-image-generation-dispatch.md')]
put(r/'checks/source-receipts.json',{'recorded_at_utc':datetime.now(timezone.utc).isoformat(),'sources':[{'path':str(f),'sha256':sha(f)} for f in sources],
 'reuse':'existing pose3d_renderer,left_frame,paired last meshes,invoke_luna,compose_locked,record_workflow_step,shared sprite QC',
 'round_owned_gap':'six-phase geometry assembly and atlas-to-layer provenance are project-specific;no shared tool supplies this character/action contract',
 'image_tool_available':'image_gen__imagegen via same Luna','Skill_modified':False})
sys.path.insert(0,str(p/'tools'));from record_workflow_step import record_event
for key in [f'F{i:02}' for i in range(1,9)]:
 record_event(p,{'event_id':'R014-GUIDE-'+key,'round_id':'R014','actor':'root','action':'atk01','direction':'NW','frame':key,'stage':'guide','execution':'DONE','verdict':'REVIEW',
  'owner_review':{'status':'NOT_REVIEWED','source':None},'run_label':'R014／atk01 NW完整八格','operation':'沿用相位rig、正向左掌指框架與左右非對稱鞋楦；保留本格完整right來源、深度及camera。',
  'reason':'先固定動作主題與完整部件，不能為可見性改手別、縮臂或縮劍；guide不等於人物美術。',
  'inputs':['evidence/experiments/R014/contracts/production-v1.json'],
  'outputs':[f'evidence/experiments/R014/guides/{key}/color-shading.png',f'evidence/experiments/R014/model/{key}-landmarks.json'],
  'checks':[{'name':'dynamic_guide_extent_24px_margin','verdict':'PASS','source':'evidence/experiments/R014/checks/guide-build.json'}]})
print('Two exact prompts frozen;8 guide stage receipts saved;no image calls yet.')
