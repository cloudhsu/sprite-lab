"""SW head-camera reference only. No sprite frame generation in preparation."""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import subprocess
import sys
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
JOB='POSE-R007-SW-HEAD-A01'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True);assert not path.exists()
    path.write_bytes(obj if isinstance(obj,bytes)else(obj.encode()if isinstance(obj,str)else(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()))


sources=[('B-full.png',APP/'evidence/experiments/R001/attempts/POSE-R001-SE-F05-B-A01/raw.png'),
 ('SW-F01-volume.png',APP/'evidence/experiments/R006/inputs/SW/F01-volume.png'),('SW-F01-projected.json',APP/'evidence/experiments/R006/inputs/SW/F01-joints.json'),
 ('world-F01.json',ROOT/'sprite-layer-lab/evidence/experiments/R014/model/F01-landmarks.json'),('projector.py.snapshot',ROOT/'sprite-layer-lab/evidence/experiments/R004/pose3d_renderer.py'),
 ('owner-feedback.json',APP/'evidence/amendments/OWNER-SW-FACING-20261130/feedback.json'),('actors.json',APP/'evidence/experiments/R004/inputs/actors.json'),('parent-hold-before.json',ROOT/'sprite-layer-lab/runtime/generation-hold.json')]
for name,path in sources:save(BASE/'inputs'/name,path.read_bytes())
save(BASE/'inputs/source-index.json',[{'source':str(p),'copy':'inputs/'+n,'sha256':sha(p)}for n,p in sources])
(BASE/'guides').mkdir(exist_ok=True)
style_window=(650,530,815,682)
Image.open(BASE/'inputs/B-full.png').crop(style_window).save(BASE/'guides/B-head-style.png')
world=json.loads((BASE/'inputs/world-F01.json').read_text(encoding='utf-8'));cam=world['camera'];head=world['joints']['head'];forward=[head[0]+.30,head[1],head[2]]
spec=importlib.util.spec_from_file_location('existing_projector',ROOT/'sprite-layer-lab/evidence/experiments/R004/pose3d_renderer.py');projector=importlib.util.module_from_spec(spec);spec.loader.exec_module(projector)
xyz=projector.camera_project([head,forward],-135,cam['pitch_degrees']);points=[[float(v[0]*cam['scale_px_per_unit']+cam['origin'][0]),float(v[1]*cam['scale_px_per_unit']+cam['origin'][1])]for v in xyz]
existing=json.loads((BASE/'inputs/SW-F01-projected.json').read_text(encoding='utf-8'))['projected_joints']['head'];assert max(abs(a-b)for a,b in zip(points[0],existing))<1e-6
cx,cy=points[0];window=(round(cx)-32,round(cy)-40,round(cx)+32,round(cy)+40)
source=Image.open(BASE/'inputs/SW-F01-volume.png').convert('RGBA').crop(window);white=Image.new('RGBA',source.size,'white');white.alpha_composite(source)
guide=Image.new('RGB',(768,768),'white');guide.paste(white.convert('RGB').resize((384,480),Image.Resampling.NEAREST),(192,100));draw=ImageDraw.Draw(guide);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23)
draw.text((28,20),'SW HEAD CAMERA: front-left three-quarter',font=font,fill='#244b45')
draw.text((28,54),'Only orientation, not gray proxy shape or materials.',font=font,fill='#244b45')
# The face-forward arrow stays below the complete head/neck silhouette.
start=(600,600);dx=points[1][0]-points[0][0];dy=points[1][1]-points[0][1];norm=math.hypot(dx,dy);end=(start[0]+280*dx/norm,start[1]+280*dy/norm)
draw.line([start,end],fill='#a3442a',width=5)
angle=math.atan2(dy,dx)
for sign in [-1,1]:draw.line([end,(end[0]-24*math.cos(angle+sign*.45),end[1]-24*math.sin(angle+sign*.45))],fill='#a3442a',width=5)
draw.text((30,614),'Nose / face-front points SCREEN LEFT',font=font,fill='#a3442a')
draw.text((30,648),'and toward viewer, not right (SE).',font=font,fill='#a3442a')
guide.save(BASE/'guides/SW-head-orientation.png')
save(BASE/'checks/head-projection.json',{'style_crop':list(style_window),'technical_head_crop':list(window),'technical_uniform_scale':6,'yaw':-135,'pitch':cam['pitch_degrees'],'world_head':head,'face_forward_world_point':forward,'projected_512':points,'head_matches_existing_SW_projection':True,'arrow_outside_silhouette':True,'meaning':'Face-front vector only, not eye gaze or an observed bone.'})
prompt='''Generate ONE NEW head and very short neck reference of the SAME accepted white-haired young adult swordsman as Reference1, in finished clean dark 2D linework and two-step cel shading. One head only on a transparent square1254x1254 RGBA canvas; full hair and short neck fit with margin. No shoulders/body/arms/hands/weapon, no extra views, labels, arrows, frame or gray 3D proxy surfaces.
Reference1 supplies identity: the same silver-white layered hair, blue eyes, face shape, age and drawing style. Its SE/right-facing direction is NOT the target. Reference2 supplies the SW head-camera orientation ONLY.
SW here is FRONT-LEFT THREE-QUARTER, not S frontal and not W pure profile. Turn the WHOLE face and skull toward screen-left and toward the viewer: the nose tip and face midline point LEFT, with unequal but still visible cheeks/eyes consistent with three-quarter view. Ear, jaw and short neck must support that same turn. Merely shifting pupils left while the nose still points right is wrong. Keep identity recognizable, hair design plausibly rotated in 3D, not a pasted/mirrored whole character. No backward head twist.
The technical direction arrow is outside the head silhouette and must not be output. The generated head itself must show SW without relying on the arrow. Do not reproduce Reference1's SE-facing nose or the gray proxy shape. Exactly one head candidate; no alternates or cleaned retry.'''
packet={'prompt':prompt,'transparent_background':True,'referenced_image_paths':[str(BASE/'guides/B-head-style.png'),str(BASE/'guides/SW-head-orientation.png')]}
job=BASE/'attempts'/JOB;save(job/'prompt.txt',prompt+'\n');save(job/'tool-packet.json',packet)
save(job/'inputs.json',{'job_id':JOB,'lab_id':'pose','experiment':'R007','direction':'SW','output_kind':'HEAD_REFERENCE_ONLY_NOT_SPRITE_FRAME','references':[{'path':p,'sha256':sha(Path(p))}for p in packet['referenced_image_paths']],'output_path':str(job/'raw.png'),'requested_model':'gpt-6-luna','backing_image_model':'UNKNOWN'})
old=BASE.parent/'R003';guard=(old/'dispatch.py').read_text(encoding='utf-8').replace("JOBS = {'F04': 'POSE-R003-SE-F04-A01'}","JOBS = {'SW': 'POSE-R007-SW-HEAD-A01'}");save(BASE/'dispatch.py',guard)
test=(old/'test_dispatch.py').read_text(encoding='utf-8').replace('R003','R007').replace('r003','r007').replace("JOBS['F04']","JOBS['SW']").replace("validate('F04'","validate('SW'");save(BASE/'test_dispatch.py',test)
wrapper=(old/'attempts/POSE-R003-SE-F04-A01/function-call.js').read_text(encoding='utf-8').replace('R003','R007').replace('--arm F04','--arm SW').replace('POSE-R007-SE-F04-A01',JOB);save(job/'function-call.js',wrapper)
save(BASE/'contract.json',{'id':'POSE-R007-CONTRACT-v1','purpose':'SW HEAD ORIENTATION REFERENCE, NOT A SPRITE FRAME OR LAYER COMPOSITE','trigger':'Owner confirms R006-SW face points SE; per-cell owner scope unspecified',
 'hypothesis':'An explicit camera-specific head cue can yield a usable SW directional identity reference for a later whole-atlas generation; no causal claim from one head.',
 'fixed':['accepted B identity pixels in declared head crop','same SW orthographic yaw/pitch and world face-forward vector','original Luna session','transparent raw retained'],
 'budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0,'repair_calls':0},
 'checks':['head itself has left-pointing nose/midline with front-three-quarter cheek/eye visibility','ear/jaw/neck support same turn, not only pupils looking left','recognizable accepted B identity','full head/short neck only, native alpha and no guide leakage','hidden direction or identity UNKNOWN, not pass'],
 'gate':'Only if existing Astra independently confirms both SW direction and identity: prepare a separate R008 full SW atlas packet including this exact head raw/hash. This contract does not permit R008 calls.',
 'stops':['hash/hold/role/destination mismatch','any moderation: stop, no prompt alteration/retry','one call exhausted','direction or identity insufficient: stop at head reference, do not dispatch R008'],
 'comparison':'historical SW atlas vs later extra-head-context atlas will also have uncontrolled model variation; not a general success rate',
 'owner_review':'NOT_REVIEWED','backing_image_model':'UNKNOWN','layer_research':'PAUSED_BY_OWNER'})
run=subprocess.run([sys.executable,'-X','utf8','-m','unittest','-v','test_dispatch.py'],cwd=BASE,capture_output=True,text=True);save(BASE/'checks/guard-unittest.json',{'exit_code':run.returncode,'stdout':run.stdout,'stderr':run.stderr});assert run.returncode==0
files=[p for p in BASE.rglob('*')if p.is_file()and'__pycache__'not in p.parts]
save(BASE/'contracts/preflight-candidate.json',{'id':'POSE-R007-PREFLIGHT-v1','status':'AWAITING_EXACT_ASTRA_REVIEW','budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0,'repair_calls':0},'job_ids':[JOB],'bound_files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}for p in sorted(files)],'parent_hold_before_sha256':sha(BASE/'inputs/parent-hold-before.json')})
print(json.dumps({'candidate':sha(BASE/'contracts/preflight-candidate.json'),'bound_files':len(files),'new_calls':0}))
