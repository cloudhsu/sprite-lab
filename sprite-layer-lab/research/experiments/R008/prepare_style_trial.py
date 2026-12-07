"""One local skin-style edit of the now-resolved LEFT hand, preserving pose."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
from PIL import Image
root=Path(__file__).resolve().parent;project=root.parents[2];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf-8') as f:
  if isinstance(v,str):f.write(v)
  else:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
source=root/'attempts/R008-NW-F05-BODY-A01/raw.png';box=[230,520,454,744];crop=Image.open(source).convert('RGBA').crop(box).resize((1254,1254),Image.Resampling.LANCZOS)
target=root/'inputs/A01-hand-style-edit-target.png';crop.save(target)
job=root/'attempts/R008-NW-F05-LEFT-HAND-STYLE-A02';job.mkdir(parents=True,exist_ok=False)
review='''# Astra即時回覆轉存：STYLE_MODEL_TRIAL_ALLOWED

來源：沿用Astra在本工作階段的訊息，root逐字轉存；不是root假稱獨立審查。

> STYLE_MODEL_TRIAL_ALLOWED：原生已辨 LEFT 作唯一手形目標，保留五甲面及朝向、拇指根／虎口、指序、外輪廓與腕口；可柔化掌背方角和淡化環帶線，回圖重新驗手別與輪廓，不能帶入候選資格。

只允許局部表面畫風修補，不改前臂旋轉、掌向或肘位。原BODY布局FAIL與整層校準均保留。
'''
review_path=root/'reviews/STYLE-trial-approval-message.md';put(review_path,review)
prompt=f'''Use case: precise-object-edit.
Image1 EDIT TARGET: {target}

Edit this exact1254x1254 crop in place. This is an already checked LEFT hand,seen from its DORSAL/back side. Wrist is on the right;four fingers extend to the left;the short thumb is above them. All five visible nail plates belong on this dorsal side. Preserve this exact handedness,palm orientation,thumb ROOT and thumb-index web,index-to-little-finger ordering,finger lengths and gentle curl. Preserve the hand's on-canvas size and the wrist/cuff position. Do not rotate,mirror,repose,make a fist,add fingers or expose the palm.

Change ONLY the skin rendering and small surface contours to match refined2D anime cel artwork: soft human knuckle shapes,tapered rounded fingers,a natural slightly tapered hand-back silhouette,subtle short crease marks,and smooth skin planes. The current rings around every phalanx are unwanted copied3D cylinder seams,not jewelry or anatomy. Remove those circumferential band lines and mechanical segmentation;retain only a few natural short joint creases. Gently soften the rectangular hand-back corners without moving the finger roots or wrist. Keep five light nail plates and their orientation clear. No metallic or robotic finger joints. Same warm skin color,crisp dark outline,two-step cel shading as the target gray cuff. Keep the gray bracer/cuff shape and every pixel outside the hand as closely as possible.

Output exactly one1254x1254 RGBA edited crop with genuine transparency and the SAME framing/margins. Do not zoom,recenter,crop or replace this with a new isolated portrait of a hand. No guide blocks,seam rings,bands,jewelry,text,background,glow or extra props. This is a surface-style repair;the current left-hand geometry and wrist orientation are the authority.'''
put(job/'prompt.txt',prompt);put(job/'inputs.json',{'scope':'LOCAL_STYLE_ONLY_ON_VERIFIED_LEFT','frame':'F05','part':'LEFT-HAND-STYLE',
 'ordered_references':[{'role':'Only edit target,verifiedLEFT from actualA01;not a new anatomy reference','path':str(target),'sha256':sha(target)}],
 'source_full_BODY':str(source),'source_full_BODY_sha256':sha(source),'source_crop_xyxy':box,'crop_target_size':[1254,1254],
 'mapping_to_source':'Uniform inverse of1254/224 enlargement;no rotation/mirror. OnlyinnerhandROIisadopted.',
 'source_replacement_roi_xyxy':[277,565,410,683],
 'not_a_final_candidate':True,'prior_issues_retained':['RAW_BODY_SCALE_FAIL','RETAINED_RIGHT_WEAPON_AXIS_REVIEW']})
preflight={'status':'MODEL_TRIAL_ALLOWED','trial_kind':'STYLE_ONLY','original_Astra_status':'STYLE_MODEL_TRIAL_ALLOWED','job':job.name,
 'created_at_utc':datetime.now(timezone.utc).isoformat(),'evidence':[{'path':review_path.relative_to(project).as_posix(),'sha256':sha(review_path)},{'path':target.relative_to(project).as_posix(),'sha256':sha(target)}],
 'same_anatomical_pose_required':True,'output_review_required':True,'final_candidate':False}
path=root/'contracts/style-model-trial-preflight-v1.json';put(path,preflight)
holdpath=project/'runtime/generation-hold.json';before=holdpath.read_bytes();hp=root/'history'/('generation-hold-before-style-'+hashlib.sha256(before).hexdigest()+'.json');hp.write_bytes(before)
hold=json.loads(before);assert hold['active'];hold['allowed_trial_jobs'][job.name]={'preflight':path.relative_to(project).as_posix(),'preflight_sha256':sha(path),'single_use_via_attempt_exclusive_files':True}
holdpath.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(job)
