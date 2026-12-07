from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,math
from datetime import datetime,timezone
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name in ['guides','contracts','references','checks','layers','masks','composites','previews','reviews']:(root/name).mkdir(exist_ok=True)
guide=Image.new('RGBA',(1254,1254),(247,249,247,255));d=ImageDraw.Draw(guide)
d.line([(420,920),(605,920)],fill='#163a63',width=40);d.line([(605,920),(605,760)],fill='#8e969f',width=30)
d.rounded_rectangle((566,670,645,757),radius=24,outline='#bc5957',width=5)
d.line([(605,660),(605,230)],fill='#2484aa',width=12);d.line([(605,660),(605,745)],fill='#68513b',width=14);d.line([(565,660),(645,660)],fill='#404e57',width=12)
for label,point in [('R shoulder',(420,920)),('R elbow',(605,920)),('R wrist',(605,760)),('R palm UP',(605,710)),('blade tip',(605,230))]:
    x,y=point;d.ellipse((x-8,y-8,x+8,y+8),fill='#ba4b4b');d.text((x+18,y+12),label,fill='#213d34')
d.text((70,50),'RIGHT PALM FACES VIEWER, FINGERS POINT UP, THUMB BASE ON VIEWER LEFT',fill='#213d34')
d.text((70,85),'Body and shoulder plate are NOT in this isolated complete-arm source.',fill='#213d34')
path=root/'guides/RIGHT-CALIBRATION-target.png';guide.save(path)
left={'shoulder':[403,393],'elbow':[346,570],'wrist':[300,705]}
contract={'id':'R002-CALIB-v1','frozen_at_utc':datetime.now(timezone.utc).isoformat(),'method_version':'0.6','method_sha256':sha(project/'METHOD.md'),'direction_authority_sha256':sha(project/'direction-layers.json'),'scope':'Correct right-hand anatomy and complete arm/sword source before occlusion or action poses. Calibration is not a finished NW frame.','body_scale_source':{'path':'../R001/layers/R001-BODY-A01.png','sha256':sha(project/'evidence/experiments/R001/layers/R001-BODY-A01.png')},'left_arm_reference':{'points':left,'upper_projected_px':math.dist(left['shoulder'],left['elbow']),'forearm_projected_px':math.dist(left['elbow'],left['wrist']),'observation_basis':'Root manual approximate visible joint locations. Armor obscures exact anatomical centers; not independently detected landmarks or 3D physical lengths.','point_uncertainty_px':15},'calibration_design_targets_px':{'upper_arm':185,'forearm':160,'hand':[75,85],'blade':430,'grip':85},'acceptance':{'hand':'Under the explicitly palm-facing/fingers-up calibration view, right thumb base must be on viewer left, with identifiable thenar, thumb-index web and four curled fingers. Do not infer side from shoulder attachment or filenames.','source_completeness':'Whole upper arm, elbow, forearm, wrist, hand and entire sword must exist before any occlusion.','scale':'Compare actual independently observed generated segment proportions to the same body left-arm reference before composition. Missing landmarks are UNKNOWN, not copied from the guide.','later_pose_projection':'Record pose-specific foreshortening; do not require every projected limb/visible blade segment to share one pixel length.'},'budget':{'calibration_initial_calls':1,'bounded_targeted_regeneration_limit':2,'action_parts_not_started_until_calibration_review':True},'origin_kind':'PROJECT_SOURCE','origin_basis':'DOCUMENTED'}
with (root/'contracts/calibration-v1.json').open('x',encoding='utf-8') as stream:json.dump(contract,stream,ensure_ascii=False,indent=2)
snap=root/'contracts/source-snapshots';snap.mkdir(exist_ok=False)
for name in ['METHOD.md','ART_BRIEF.md','direction-layers.json']:(snap/name).write_bytes((project/name).read_bytes())
job=root/'attempts/R002-RIGHT-HAND-CALIB-A01'
inputs={'contract_path':'../../contracts/calibration-v1.json','contract_sha256':sha(root/'contracts/calibration-v1.json'),'method_sha256':sha(project/'METHOD.md'),'ordered_references':[{'role':'style_and_left_arm_scale_not_hand_anatomy','path':str(project/'evidence/experiments/R001/layers/R001-BODY-A01.png'),'sha256':sha(project/'evidence/experiments/R001/layers/R001-BODY-A01.png')},{'role':'right_arm_proportions_and_explicit_palm_facing_calibration','path':str(path),'sha256':sha(path)}]}
with (job/'inputs.json').open('x',encoding='utf-8') as stream:json.dump(inputs,stream,ensure_ascii=False,indent=2)
print('R002 calibration contract, guide and exact ordered references prepared.')
