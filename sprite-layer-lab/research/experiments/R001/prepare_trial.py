"""Freeze the first three-pose layering experiment and its exact input files."""
from pathlib import Path
import json, hashlib
from datetime import datetime, timezone
from PIL import Image, ImageDraw

round_dir=Path(__file__).resolve().parent
project=round_dir.parents[2]
now=datetime.now(timezone.utc).isoformat()
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def put(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as stream:
        if isinstance(value,str):stream.write(value)
        else:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')
for name in ['contracts','references','guides','layers','masks','composites','previews','checks','reviews']:
    (round_dir/name).mkdir(exist_ok=True)
reference=round_dir/'attempts'/'R001-REF-NW-A01'/'raw.png'
im=Image.open(reference)
assert im.mode=='RGBA'
assert im.size==(1254,1254)
report=json.loads((reference.parent/'response.txt').read_text(encoding='utf-8'))
source=Path(report['raw_source'])
assert sha(reference)==sha(source)
actual_prompt=json.loads((reference.parent/'response.txt').read_text(encoding='utf-8'))['actual_submitted_prompt']
assert actual_prompt.strip()==(reference.parent/'prompt.txt').read_text(encoding='utf-8').strip()
put(round_dir/'references'/'REF-NW-A01.json',{'id':'REF-NW-A01','path':'../attempts/R001-REF-NW-A01/raw.png','sha256':sha(reference),'dimensions':list(im.size),'mode':im.mode,'alpha_extrema':list(im.getchannel('A').getextrema()),'png_metadata':im.info,'origin_kind':'MODEL_EXPERIMENT','origin_basis':'DOCUMENTED','review_state':'SELECTED_FOR_METHOD_TRIAL_BY_ROOT_NOT_OWNER_ART_ACCEPTANCE','known_limit':'More slender than the provisional five-head proportion; retained as a known style gap. Not a completed animation frame.','exact_call_source_hint':report['raw_source'],'raw_copy_hash_verified':True})
put(round_dir/'attempts'/'R001-REF-NW-A01'/'binding-note.json',{'reference_stage':'exploratory_reference_before_formal_pose_trial','contract_frozen_before_reference_call':False,'limits':'No contemporaneous formal pose contract existed for this reference call. Do not backfill this as a contracted final-frame run. The exact prompt, wrapper, events and raw bytes are retained.','actual_prompt_matches_authored':True,'origin_kind':'MODEL_EXPERIMENT','origin_basis':'DOCUMENTED'})

poses=[
 {'id':'K01','phase':'蓄勢／握點隱藏','shoulder':[650,360],'elbow':[700,445],'wrist':[605,375],'grip':[610,360],'tip':[780,90],'duration_ms':200,'front_split_y':None,'expected_occlusion':'Right wrist and grip behind torso; only the blade outside the body silhouette is visible.'},
 {'id':'K02','phase':'主斬／穿越前後','shoulder':[650,360],'elbow':[710,480],'wrist':[515,535],'grip':[510,525],'tip':[200,675],'duration_ms':110,'front_split_y':455,'expected_occlusion':'Upper arm behind body, forearm/hand and blade cross in front. Use the same arm source for rear and front regions.'},
 {'id':'K03','phase':'隨揮／握點露出','shoulder':[650,360],'elbow':[600,500],'wrist':[410,600],'grip':[400,590],'tip':[130,875],'duration_ms':240,'front_split_y':470,'expected_occlusion':'Shoulder stays behind armor; lower forearm, right grip and sword are in front. Left hand remains empty in the unchanged body layer.'}
]
identity='Short layered silver-white hair; the same navy fitted short coat, cool-gray simple armor, brown belt, dark trousers and boots as the character reference. Crisp consistent dark outlines, complete flat color fills and restrained two-step cel shading. Identical finish and lighting. No gradients, no painterly texture, no sketch lines.'
method_hash=sha(project/'METHOD.md')
snapshot_dir=round_dir/'contracts'/'source-snapshots'
snapshot_dir.mkdir(exist_ok=False)
snapshots=[]
for name in ['METHOD.md','GOVERNANCE.md','ART_BRIEF.md','EXPERIMENT_PLAN.md']:
    dest=snapshot_dir/name
    dest.write_bytes((project/name).read_bytes())
    snapshots.append({'source':name,'path':dest.relative_to(round_dir).as_posix(),'sha256':sha(dest),'relative_link_base':'project_root'})
for pose in poses:
    guide=Image.new('RGBA',(1254,1254),(247,249,247,255))
    draw=ImageDraw.Draw(guide)
    draw.polygon([(390,330),(610,250),(670,380),(590,570),(440,590)],fill=(220,225,222,255),outline=(165,178,169,255),width=3)
    draw.ellipse((360,25,590,255),outline=(180,190,183,255),width=4)
    draw.line([(495,590),(360,960),(290,1215)],fill=(190,198,192,255),width=6)
    draw.line([(550,590),(710,870),(745,1090)],fill=(190,198,192,255),width=6)
    points=[tuple(pose[key]) for key in ['shoulder','elbow','wrist','grip']]
    draw.line(points,fill=(195,68,70,255),width=12)
    draw.line([tuple(pose['grip']),tuple(pose['tip'])],fill=(47,112,163,255),width=10)
    for key in ['shoulder','elbow','wrist','grip','tip']:
        x,y=pose[key];draw.ellipse((x-10,y-10,x+10,y+10),fill=(195,68,70,255));draw.text((x+15,y-20),key,fill=(30,50,40,255))
    guide_path=round_dir/'guides'/f"{pose['id']}-target.png"
    guide.save(guide_path)
    pose['guide_path']=guide_path.relative_to(round_dir).as_posix();pose['guide_sha256']=sha(guide_path)
put(round_dir/'contracts'/'pose-contract-v1.json',{'id':'R001-POSE-v1','frozen_at_utc':now,'method_version':'0.3','method_sha256':method_hash,'style':'line art plus two-step cel shading','source_snapshots':snapshots,'canvas':[1254,1254],'pivot':[515,1175],'view':'NW','delivery_frames':['K01','K02','K03'],'frames':poses,'layer_policy':'Per-frame variable grouping. This controlled first experiment reuses a static body including empty left arm; the full right arm/hand/sword group changes per pose. Display fragments can split the same source behind/in front. No fixed universal layer count.','scope_limit':'Three key poses for arm ownership and occlusion, not the complete six/eight-frame animation. Static lower-body and left-arm motion intentionally isolate the arm/composition variable.','guide_origin_kind':'SYNTHETIC','guide_origin_basis':'DOCUMENTED','guide_limits':'Manual target coordinates, not measured landmarks in generated outputs and not verified 3D anatomy. Actual outputs must be independently inspected.','criteria':{'right_hand_ownership':'Required: source arm follows declared right shoulder/elbow/wrist/grip; empty left hand stays in body source.','occlusion':'Required: composite matches this pose occlusion; source can verify a hidden grip.','seams':'Required: no obvious shoulder gaps, duplicate parts or transparency holes at actual display and enlarged review.','registration':'Fixed canvas, no per-frame alpha-bbox centering. Global canvas scale permitted only when measured raw dimensions differ; record the transform.','manual_anchor_tolerance_px':24,'safety':'No alpha content touching the outermost canvas edge.','temporal':'Inspect all three key-pose transitions; do not declare full-motion quality from this sparse sequence.'},'call_budget':{'body':1,'arms':3,'initial_total':4,'regenerations_in_this_queue':0},'metrics':{'denominator':3,'first_composite_pass_count':None,'final_composite_pass_count':None,'unknown_unreviewed_and_missing_not_pass':True,'cost_and_layer_count':'secondary observations only'},'origin_kind':'PROJECT_SOURCE','origin_basis':'DOCUMENTED'})
contract=round_dir/'contracts'/'pose-contract-v1.json'
body_job=round_dir/'attempts'/'R001-BODY-A01'
body_job.mkdir(exist_ok=False)
put(body_job/'prompt.txt',f'''Use case: precise-object-edit
Asset: reusable BODY_BASE transparent layer for a layered NW sword-swing experiment.
Anatomical handedness invariant: the character's RIGHT arm is the weapon arm; LEFT hand remains empty. Anatomy is not picture side.
Identity block: {identity}

Input image 1 (edit target): {reference}
Use the image as the exact identity, camera, lighting, scale, pose and canvas reference. Inspect it before editing.

Remove ONLY the anatomical RIGHT arm below the right shoulder armor, its right hand, and its entire sword. That is the arm on the picture's right, extending from the upper-right shoulder to the right-hand sword grip. Preserve the right shoulder armor on the body as an overlap cover; close the body/sleeve attachment cleanly below that plate. This body layer intentionally has no right upper arm, forearm, hand or sword.
Keep the rest of the character: head, hair, torso, coat, belt, legs, boots and the EMPTY LEFT arm/hand exactly in their original positions and proportions. Do not move the feet or crop to the new visible bounding box. This layer is allowed to contain several anatomical parts; there is no universal three-layer requirement.

Output one RGBA layer on a genuinely transparent background, on the same 1254 by 1254 canvas. Keep the full original canvas coordinate system. No guides, text, background, floor, cast shadow, extra hand, weapon fragments, slash effects, trails or glow. Do not fill the removed arm region with a checkerboard pattern. The body and empty left hand must stay registered for all three poses.
''')
put(body_job/'inputs.json',{'contract_path':'../../contracts/pose-contract-v1.json','contract_sha256':sha(contract),'method_sha256':method_hash,'ordered_references':[{'role':'edit_target_identity_and_registration','path':str(reference),'sha256':sha(reference)}],'expected_image_calls':1})
for pose in poses:
    job=round_dir/'attempts'/f"R001-NW-{pose['id']}-ARM-A01"
    job.mkdir(exist_ok=False)
    guide=round_dir/pose['guide_path']
    target=', '.join(f"{key}={pose[key]}" for key in ['shoulder','elbow','wrist','grip','tip'])
    put(job/'prompt.txt',f'''Use case: stylized-concept
Asset: isolated anatomical RIGHT arm, right hand and its single sword for NW key pose {pose['id']} ({pose['phase']}).
Handedness invariant: only the anatomical RIGHT hand holds the sword. Trace RIGHT shoulder to elbow to wrist to grip. The left hand is NOT in this output.
Identity block: {identity}

Input image 1 (identity/style reference, not an edit target): {reference}
Input image 2 (pose/coordinate guide only): {guide}
Inspect both actual images. The pale torso/head/legs and colored guide marks in image 2 are reference geometry only, NOT part of the output.

Render one complete isolated RIGHT upper arm, forearm, gauntlet, right hand gripping the same sword, including the portions that will later be hidden by the separate body layer. Its navy sleeve and cool gray forearm armor match image 1. Keep a short overlap extension at the shoulder, but omit the shoulder plate because that is owned by BODY_BASE. Preserve the same single straight blade, simple crossguard and dark grip design. This is one connected source group, not separate newly invented blades for front/back fragments.

Use the FULL 1254 by 1254 canvas coordinates shown in the guide. Do not enlarge or center the isolated arm to fill the canvas. Target projected points in pixels are {target}. These are image-plane projection targets for THIS pose, not an instruction to change the sword's design length. Follow the red anatomical chain and the blue sword axis; include none of the guide lines or lettering in the result.

Final composition intent: {pose['expected_occlusion']} Do NOT pre-erase the arm or blade where the body will occlude it. Do NOT move an anatomically hidden hand into view. This is the unoccluded working source layer; body occlusion is applied later by a separate reproducible composition recipe. Natural finger-over-grip overlap within this arm group is allowed.

Output exactly one genuinely transparent RGBA image of only the declared right-arm/hand/sword group, on the shared full canvas. No torso, head, left arm, legs, floor, cast shadow, colored guide marks, text, extra hands, extra sword, slash arc, trail, glow or impact effects. Keep the complete arm and blade inside the canvas with transparent margin.
''')
    put(job/'inputs.json',{'contract_path':'../../contracts/pose-contract-v1.json','contract_sha256':sha(contract),'method_sha256':method_hash,'pose_id':pose['id'],'ordered_references':[{'role':'identity_style','path':str(reference),'sha256':sha(reference)},{'role':'pose_projection_targets','path':str(guide),'sha256':sha(guide)}],'expected_image_calls':1})
catalog_path=project/'viewer'/'catalog.json'
catalog=json.loads(catalog_path.read_text(encoding='utf-8'))
version=catalog['versions'][0]
version['reference']={'image':'../evidence/experiments/R001/attempts/R001-REF-NW-A01/raw.png','note':'已產出的共用 NW 參考，非完成動畫格。角色比例較暫定五頭身修長，保留此已知差異。'}
version['status']='GENERATING_LAYERS'
version['directions']['NW']['status']='GENERATING_LAYERS'
version['directions']['NW']['note']='共用參考已產出。試驗製作三個關鍵姿勢，並保留每格所有來源與合成。'
catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':'PREPARED','reference_verified':True,'pose_contract_sha256':sha(contract),'raw_jobs':4,'final_frame_denominator':3,'viewer':'http://127.0.0.1:8765/viewer/'},ensure_ascii=False))
