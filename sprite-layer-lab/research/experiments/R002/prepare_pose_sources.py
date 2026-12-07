from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,math
from datetime import datetime,timezone
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as stream:
        if isinstance(value,str):stream.write(value)
        else:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')
identity=project/'evidence/experiments/R001/attempts/R001-REF-NW-A01/raw.png'
body=project/'evidence/experiments/R001/layers/R001-BODY-A01.png'
hand=root/'attempts/R002-RIGHT-CONTEXT-CALIB-A04/raw.png'
calib_response=json.loads((hand.parent/'response.txt').read_text(encoding='utf-8'))
assert sha(hand)==sha(Path(calib_response['raw_source']))
put(root/'reviews/calibration-selection.json',{'selected':'R002-RIGHT-CONTEXT-CALIB-A04','scope':'Right-hand anatomy reference only, not NW camera or blade length authority.','selection_basis':['Existing Astra independent visible thumb/web/finger/body-ownership review','Root visible verification of the corrected palm-view orientation'],'owner_art_acceptance':'PENDING','rejected':'R002-RIGHT-HAND-CALIB-A02','unproduced':['R002-RIGHT-HAND-CALIB-A01','R002-RIGHT-HAND-CALIB-A03'],'hand_reference_sha256':sha(hand),'limits':'The wrist rotates in NW poses; do not transfer a fixed screen-side thumb rule without the actual hand view.'})
frames=[
 {'id':'K01','phase':'蓄勢／胸前遠側舉劍','elbow':[970,771],'wrist':[851,666],'grip':[824,602],'guard':[822,577],'tip':[972,172],'duration_ms':200},
 {'id':'K02','phase':'主斬／胸前向左上','elbow':[855,780],'wrist':[705,725],'grip':[635,705],'guard':[605,690],'tip':[185,600],'duration_ms':110},
 {'id':'K03','phase':'隨揮／遠側向左下','elbow':[855,780],'wrist':[695,785],'grip':[625,795],'guard':[590,810],'tip':[195,975],'duration_ms':240}
]
for frame in frames:
    frame['shoulder']=[900,600]
    frame['designed_lengths_px']={'upper':math.dist(frame['shoulder'],frame['elbow']),'forearm':math.dist(frame['elbow'],frame['wrist']),'wrist_to_grip':math.dist(frame['wrist'],frame['grip']),'blade':math.dist(frame['guard'],frame['tip'])}
    guide=Image.new('RGBA',(1254,1254),(247,249,247,255));d=ImageDraw.Draw(guide)
    d.polygon([(650,650),(900,600),(900,780),(860,835),(695,850)],fill='#edf0ed',outline='#ccd3cd',width=3)
    d.ellipse((620,280,860,515),outline='#ccd3cd',width=3)
    d.line([tuple(frame['shoulder']),tuple(frame['elbow'])],fill='#1d4166',width=58)
    d.line([tuple(frame['elbow']),tuple(frame['wrist'])],fill='#8e959e',width=48)
    d.line([tuple(frame['wrist']),tuple(frame['grip'])],fill='#d7ae87',width=42)
    d.line([tuple(frame['grip']),tuple(frame['guard'])],fill='#695343',width=14)
    d.line([tuple(frame['guard']),tuple(frame['tip'])],fill='#3684a6',width=15)
    for key in ['shoulder','elbow','wrist','grip','guard','tip']:
        x,y=frame[key];d.ellipse((x-7,y-7,x+7,y+7),fill='#c94e4e');d.text((x+12,y-18),'R '+key,fill='#243d32')
    d.text((45,38),frame['id']+' NW RIGHT ARM / COMPLETE SOURCE BEFORE BODY OCCLUSION',fill='#243d32')
    d.text((45,70),'upper ~185px | forearm ~160px | hand ~80px | full blade ~430px',fill='#243d32')
    d.text((45,102),'FINAL NW: ARM+SWORD FIRST, BODY LAST. Chest-front = away from camera.',fill='#243d32')
    path=root/'guides'/f"{frame['id']}-complete-source-v2.png";guide.save(path);frame['guide_path']=path.relative_to(root).as_posix();frame['guide_sha256']=sha(path)
contract={'id':'R002-NW-SOURCES-v1','frozen_at_utc':datetime.now(timezone.utc).isoformat(),'method_version':'0.6','method_sha256':sha(project/'METHOD.md'),'style_source_sha256':sha(identity),'right_hand_anatomy_reference_sha256':sha(hand),'body_source_sha256':sha(body),'direction_authority_sha256':sha(project/'direction-layers.json'),'direction':'NW','source_canvas_target':[1254,1254],'final_body_shoulder_target':[650,340],'complete_source_local_shoulder_design':[900,600],'frames':frames,'source_metrics':'Design values are guides, not observed generated landmarks. Independently measure actual hand, upper arm, forearm and complete blade before any body overlay.','physical_depth':'The character faces upper-left, visible surface is the back. Entire right arm and sword work on the chest-facing far side; body/near empty left arm are composited afterward. No arbitrary horizontal foreground limb mask.','hand_view':'Use A04 to preserve right-hand anatomy, not its front-facing body pose. In the working source, preserve palm-side identity while physically rotating the wrist; do not mirror the hand.','stack_bottom_to_top':['RIGHT_ARM_HAND_SWORD','BODY_WITH_NEAR_EMPTY_LEFT_ARM'],'unoccluded_diagnostics_required':True,'new_source_call_budget':3,'targeted_regeneration_limit':2,'owner_acceptance':'PENDING','original_failed_round':'R001','origin_kind':'PROJECT_SOURCE','origin_basis':'DOCUMENTED'}
contract_path=root/'contracts/NW-complete-sources-v1.json';put(contract_path,contract)
jobs=[]
for frame in frames:
    job=root/'attempts'/f"R002-NW-{frame['id']}-ARM-A01";job.mkdir(exist_ok=False);jobs.append(job.name)
    coords='; '.join(f"{key}={frame[key]}" for key in ['shoulder','elbow','wrist','grip','guard','tip'])
    prompt=f'''Create one complete modular right-arm/hand/sword source layer for a neutral 2D fantasy game animation study, key pose {frame['id']}.

Handedness is anatomical RIGHT. First reference, NW CHARACTER MATERIALS AND SCALE ONLY: {identity}
Second reference, VERIFIED RIGHT-HAND ANATOMY ONLY: {hand}
Third reference, COMPLETE LIMB LENGTH AND POSE GUIDE: {root/frame['guide_path']}
Inspect these actual images. Do not copy the first reference's old hand. The second reference confirms a right palm by a readable thumb base and four curled fingers; preserve that right-hand anatomy when physically rotating it to this pose, without mirroring it. Do not copy the second reference's front-view body pose or its shorter sword length.

Render the FULL navy upper sleeve from shoulder attachment through elbow, full cool-gray armored forearm to wrist, one correct right hand holding the same single-handed sword, and its COMPLETE blade. Upper arm must be comparable in length to the body reference's empty left upper arm, not a short sleeve stump. Keep upper arm about 185 pixels, forearm about 160, hand about 75-85, blade about 430 and grip about 85 at this character scale. All are whole-source dimensions before any body is overlaid. Do not enlarge the arm or hand just because it is isolated.

The relative joint pose is: {coords}. Exact whole-layer position can be adjusted later; the priority is a coherent shoulder-elbow-wrist chain, full segment proportions, correct thumb/web/index/finger arrangement, and a coherent grip. The pale body outline and guide labels are reference only and must NOT be drawn in the output.

The character faces NW (upper-left); the camera sees his BACK. In the FINAL composite this right arm works in FRONT OF HIS CHEST, which is the FAR SIDE FROM THE CAMERA. That does not mean viewer foreground. Body and the near empty left arm will be overlaid AFTER the right arm/sword. For THIS source image still show the COMPLETE arm, hand, grip and blade with no body occlusion. Do not shorten or omit the hidden lengths. No body or torso belongs in this source. Keep the complete limb internally reasonable before any placement.

Keep crisp dark outlines, fully filled navy and gray colors, two-step cel shading and the same lighting. Shoulder armor plate belongs to the body, so include a normal sleeve attachment overlap without another shoulder plate. One steel straight blade, plain guard and dark single-hand grip. One genuinely transparent RGBA layer, target 1254 by 1254, comfortable transparent margins. No extra hand, body, head, legs, text, guide colors, floor, shadow, glow or trails.
'''
    put(job/'prompt.txt',prompt)
    refs=[{'role':'NW_materials_and_scale_not_hand_anatomy','path':str(identity),'sha256':sha(identity)},{'role':'verified_right_hand_anatomy_not_camera_or_sword_length','path':str(hand),'sha256':sha(hand)},{'role':'complete_source_pose_and_length_design','path':str(root/frame['guide_path']),'sha256':frame['guide_sha256']}]
    put(job/'inputs.json',{'contract_path':'../../contracts/NW-complete-sources-v1.json','contract_sha256':sha(contract_path),'method_sha256':contract['method_sha256'],'pose_id':frame['id'],'ordered_references':refs,'generation_source_gate':'Hand anatomy and source segment scale before composition; actual outputs are not pre-approved.'})
put(root/'contracts/action-job-queue.json',{'jobs':jobs,'session_policy':'sequential same existing Luna session','calls_per_job':1,'automatic_extra_variants':False})
print('Three full-length NW right-arm jobs prepared from the verified A04 hand reference.')
