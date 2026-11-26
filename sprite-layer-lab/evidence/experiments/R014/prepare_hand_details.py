"""High-resolution hand sources for native atlas cells too small to judge.

Both jobs remain serial in the same Luna; no automatic call release here.
"""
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
keys=json.loads((r/'contracts/production-v1.json').read_text(encoding='utf-8'))['new_unique_phases']
grips={'RIGHT':[(272,291),(288,195),(273,169),(237,169),(183,269),(265,271)],
       'LEFT':[(205,321),(207,286),(218,272),(186,276),(169,287),(192,305)]}
ref=Image.open(r.parent/'R013/composites/R013-V003/NW-F05.png').convert('RGBA')
style=r/'inputs/canonical-hand-hilt-style.png';style.parent.mkdir(parents=True,exist_ok=True);ref.crop((375,470,495,585)).save(style)
for role in ['RIGHT','LEFT']:
 atlas=Image.new('RGBA',(1536,1024));mapping=[]
 for index,(key,center) in enumerate(zip(keys,grips[role])):
  native=r/f'derived/RIGHT-CONTEXT-A02/{key}-native.png' if role=='RIGHT' else r/f'formal-layers/R014-V001/{key}/BODY-native-cell.png'
  cx,cy=center;box=[cx-48,cy-48,cx+48,cy+48];tile=Image.open(native).convert('RGBA').crop(box).resize((512,512),Image.Resampling.LANCZOS);atlas.alpha_composite(tile,((index%3)*512,(index//3)*512))
  mapping.append({'frame':key,'source':native.relative_to(p).as_posix(),'source_sha256':sha(native),'source_box':box,'native_crop_size':96,'detail_tile_size':512,
   'detail_to_native_scale':96/512,'center_proxy':center,'center_is_visual_not_joint':True})
 target=r/f'guides/{role}-HAND-six-detail-target.png';atlas.save(target)
 refs=[('EDIT_TARGET_SIX_MATCHED_CAMERA_HAND_DETAILS',target)]
 if role=='RIGHT':refs += [('RIGHT_HAND_ANATOMY_ONLY_NOT_CAMERA',r.parent/'R002/previews/RIGHT-A04-hand-detail.png'),('CANONICAL_SWORD_HILT_AND_MATERIAL_ONLY',style)]
 else:refs += [('SAME_LEFT_FOREARM_HAND_3D_POSES_NOT_MATERIAL',r/'guides/LEFT-six-phase-detail.png'),('CORRECT_LEFT_DORSAL_HAND_MATERIAL_ONLY',r.parent/'R013/formal-layers/R013-V002/NW-F05/LEFT-HAND.png')]
 common='''Use case: precise-object-edit. ONE transparent1536x1024 PNG,3x2 fixed512x512 cells. These are high-resolution HAND DETAILS in six different poses,not full figures. Edit Image1 IN PLACE;keep each original hand's precise on-canvas size,wrist/bracer orientation,camera angle,pose,location and ink style. Do not recenter,enlarge or mirror any cell. Crop/placement is already established. These closeups will be pasted back into their exact original sprite positions.
Cell order F01,F02,F03 / F04,F06,F07. Keep natural anatomy and neutral continuous wrist;do not rotate a palm or spread/open fingers merely to display a thumb. Correct wrong morphology while preserving the existing forearm direction and natural degree of finger curl. Render coherent organic finger joints and knuckles,thumb ROOT/thenar opposition,index-to-little ordering and visible palm/dorsum landmarks. Preserve naturally hidden details instead of inventing a second hand. No extra fingers or duplicated thumbs.
'''
 if role=='RIGHT':
  specific='''Every cell is the anatomicalRIGHT gripping hand from the far-side weapon arm. Image2 explains RIGHT-hand topology only,not its palm-facing camera or vertical sword pose. Keep Image1's six actual view angles and grip orientations. Wrap four fingers around the single fixed handle with the RIGHT thumb opposing the index/middle area;preserve the thumb's anatomical root through the wrist. The reference fist must be rotated in3D conceptually,never mirrored.
Image3 defines the SAME sword as the existing character:gray straight blade,short transverse guard,dark grip,and round gray pommel when visible. The guard,grip,pommel and blade stay on ONE straight central axis in each tile. Do not tilt the handle under a fixed blade or attach an extra pommel to the side. Keep the original blade line/guard point at their exact locations. If pommel is naturally hidden by the hand or wrist,it stays hidden;do not twist the grip to reveal it.
Only refine RIGHT hand and existing hilt surfaces,with clean neutral dark outlines. Preserve the cuff/bracer and surrounding arm/blade pixels. Remove purple edge contamination,using garment/skin/steel material correctly;no magenta hue. Do not invent larger gloves,shoulder armor,body or a second arm.
'''
 else:
  specific='''Every cell is the EMPTY anatomicalLEFT hand. It does not hold a weapon. Image2 shows the SAME LEFT anatomy in the SAME six phase cameras,including forearm continuation and thumb-root versus little-finger side. Use that structure,not the old ambiguous simplified finger ink. Image3 is a correct LEFT dorsal hand's skin/line finish only,not a pose to copy.
Keep natural LEFT thumb opposition and the visible thumb-index web only when the target camera exposes it. The palm/dorsum and finger fan must agree with a LEFT forearm;do not paste a RIGHT-hand silhouette on the left arm. F01/F07 lowered fingers are relaxed,F03 is foreshortened with natural finger overlap. Do not force an unnaturally open palm or wrist twist to make handedness obvious. Keep exactly one continuous left wrist and cuff. Refine hand skin/fingers only;preserve existing forearm bracer direction and no added weapon.
'''
 prompt=common+'\n'+specific+'\nNo background,glow,mist,labels,panels,grid lines,anatomy dots,floor or cast shadows. Preserve transparent margins and same complete finish in every tile.\n\nINPUTS:\n'+'\n'.join(f'Image{i+1} [{label}]: {path}' for i,(label,path) in enumerate(refs))+'\nInspect only these supplied files. ExactlyONErawimage.\n'
 name=f'R014-NW-{role}-HAND-DETAIL-A01';job=r/'attempts'/name;job.mkdir(parents=True,exist_ok=False)
 put(job/'prompt.txt',prompt);put(job/'inputs.json',{'action':'atk01','direction':'NW','part':role+'HAND_DETAIL','frames':keys,'source_mapping':mapping,
  'references':[{'order':i+1,'role':label,'path':str(path),'sha256':sha(path)} for i,(label,path) in enumerate(refs)],'target_canvas':[1536,1024],'transparent_background':True,'backing_image_model':None})
 put(r/f'contracts/{role}-hand-detail-layout.json',{'role':role,'mappings':mapping,'source_fixed_cells':True,'adoption':'OnlyhandandhiltROIafterreview;notfullbracer/frameoverwrite','F06_LEFT_adoption':'NOT_NEEDED_ifF05bodyholdselected' if role=='LEFT' else None})
put(r/'contracts/hand-detail-intervention-v1.json',{'id':'R014-HAND-DETAIL-v1','created_at_utc':datetime.now(timezone.utc).isoformat(),'call_numbers':[5,6],'round_cap':8,
 'root_cause':'Native source hand10-20px does not expose independent thumb/thenar/order;highres samecamera detail sources required.',
 'new_intervention':'96nativesquarecrop to512detail;RIGHTgrip/hilt andLEFTemptyhand separate jobs;sameoriginalphasecamera/forearmtangent',
 'criteria_not_relaxed':['correct hand side from actual pixels','neutral wrist and no forced visibility','one rigid hilt/blade','preserve morphology/scale when mappedback','outsideadoptionROIunchanged'],
 'no_acceptance_from_filename':True,'max_failed_detail_repair_calls_per_defect':2,'current_scope':'onecallperrole;reviewbeforeadoption'})
print('Two hand-detail jobs prepared;no call release yet.')
