"""Verify actual R001 artifacts, replay every composition, retain checkpoint C001."""
from pathlib import Path
import json,hashlib,re,urllib.request
from collections import Counter
from datetime import datetime,timezone
from PIL import Image,ImageChops

root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
now=datetime.now(timezone.utc).isoformat()
def put(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')
raw_records=[]
for source in sorted((root/'attempts').glob('*/raw.png')):
    job=source.parent
    reply=json.loads((job/'response.txt').read_text(encoding='utf-8'))
    assert sha(source)==sha(Path(reply['raw_source'])),job.name
    assert reply['actual_submitted_prompt'].strip()==(job/'prompt.txt').read_text(encoding='utf-8').strip()
    types=Counter()
    for line in (job/'events.jsonl').read_text(encoding='utf-8').splitlines():
        if line.strip():
            event=json.loads(line);types[event.get('type','')+'/'+event.get('item',{}).get('type','')]+=1
    image=Image.open(source)
    raw_records.append({'attempt':job.name,'sha256':sha(source),'dimensions':list(image.size),'alpha_mode':image.mode,'png_metadata_keys':list(image.info),'actual_prompt_equals_authored':True,'source_hint_copy_hash_matches':True,'tool_identity_basis':'Producer response output_hint mapping plus independently verified exact source/destination bytes. Tool call ID not exposed.','backing_image_model':reply.get('exact_backing_image_model_if_exposed'),'event_type_counts':dict(types)})
assert len(raw_records)==5
replays=[]
for recipe_path in sorted((root/'composites').glob('*/NW-K*.json')):
    recipe=json.loads(recipe_path.read_text(encoding='utf-8'))
    image=Image.new('RGBA',tuple(recipe['canvas']),(0,0,0,0));parts={p['id']:p for p in recipe['layers']}
    for operation in recipe['operations']:
        part=parts[operation['source']];source=root/part['path'];assert sha(source)==part['sha256'];layer=Image.open(source).convert('RGBA')
        if operation['mask']:
            mask=root/operation['mask'];assert sha(mask)==operation['mask_sha256'];layer.putalpha(ImageChops.multiply(layer.getchannel('A'),Image.open(mask).convert('L')))
        image.alpha_composite(layer,tuple(part['translation']))
    output=recipe_path.with_suffix('.png');actual=Image.open(output).convert('RGBA')
    assert image.size==actual.size and image.tobytes()==actual.tobytes(),recipe_path
    assert sha(output)==recipe['output_sha256']
    replays.append({'version':recipe['version'],'frame':recipe['frame'],'recipe_sha256':sha(recipe_path),'output_sha256':sha(output),'decoded_pixel_replay_equal':True})
assert len(replays)==9
old=project/'evidence/experiments/R000'
for line in (old/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
    expected,relative=line.split('  ./',1);assert sha(old/relative)==expected
v4=root/'contracts/source-snapshots/METHOD-v0.4-at-V003.md'
v3_recipe=json.loads((root/'composites/R001-V003/NW-K01.json').read_text(encoding='utf-8'))
assert sha(v4)==v3_recipe['composition_method_sha256']
for path in project.rglob('*.json'):json.loads(path.read_text(encoding='utf-8-sig'))
links=[]
for relative in ['00_START_HERE.md','METHOD.md','GOVERNANCE.md','EXPERIMENT_PLAN.md','evidence/experiments/R001/00_README.md']:
    path=project/relative
    for match in re.finditer(r'\[[^\]]+\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
        href=match.group(1).split('#',1)[0]
        if href and '://' not in href:
            target=(path.parent/href).resolve();assert target.is_relative_to(project.resolve()) and target.exists(),(relative,href);links.append([relative,href])
catalog=json.loads((project/'viewer/catalog.json').read_text(encoding='utf-8'))
paths=set()
for version in catalog['versions']:
    assert len(version['directions']['NW']['frames'])==3
    paths.update([version['record'],version['reference']['image'],version['preview_gif'],version['contact_sheet']])
    for frame in version['directions']['NW']['frames']:
        paths.update([frame['image'],frame['composition_record']])
        paths.update(part['image'] for part in frame['layers'])
        paths.update(item['path'] for item in frame['sources'])
    gif=Image.open(project/'viewer'/version['preview_gif']);assert gif.n_frames==3
for relative in paths:
    actual=(project/'viewer'/relative).resolve();assert actual.is_relative_to(project.resolve()) and actual.is_file(),relative
    url='http://127.0.0.1:8765/'+actual.relative_to(project).as_posix()
    with urllib.request.urlopen(url,timeout=10) as response:assert response.status==200;response.read()
with urllib.request.urlopen('http://127.0.0.1:8765/viewer/',timeout=10) as response:assert response.status==200
put(root/'checks/artifact-integrity-C001.json',{'status':'PASS','timestamp_utc':now,'raw_outputs':raw_records,'composition_replays':replays,'r000_unchanged':True,'historical_method_v004_hash_verified':True,'current_document_links_checked':links,'viewer_asset_urls_checked':len(paths),'scope':'Artifact/file integrity and deterministic replay only; not anatomy, motion quality, owner acceptance or Skill benefit.'})
put(root/'outcome-C001.json',{'round_id':'R001','checkpoint':'C001','status':'AWAITING_OWNER_REVIEW','timestamp_utc':now,'raw_outputs':5,'unique_composition_sources':4,'versions':['R001-V001','R001-V002','R001-V003'],'completed_key_pose_composites':9,'direction':'NW','key_poses_per_version':3,'full_six_or_eight_frame_animation':False,'other_seven_directions':'NOT_GENERATED','source_generation_method_version':'0.3','v3_composition_method_version':'0.4','current_method_version':'0.5','models_record':'MODEL_INFORMATION.json','observed_improvements':['Whole-layer translation connected the previously floating shoulder without warping source anatomy.','Hidden right-hand grip remains verifiable from the preserved arm source.','All sources, masks, transforms and ordered operations reproduce each of nine actual composites pixel-for-pixel.'],'known_flaws':['K01 still exposes a small armor/guard fragment near the collar.','V003 K03 has a horizontal front/rear mask boundary seam around (865-906,725).','K03 blade can obscure the left fingertips at small scale.','Three key poses produce a large K01-to-K02 jump; body and empty left arm are static.','Original exact wrist/tip guide coordinates were not fully matched.','Reference proportions are more slender than the provisional five-head target.'],'machine_results':{'edge_clip':'NO_FLAGS','stray_fragment':'NO_FLAGS','sequence_edge_touch':'NO_FLAGS','matte_residue':'FLAGS_RETAINED_ALL_VERSIONS','edge_fringe':'K03_FLAGS_RETAINED_ALL_VERSIONS'},'manual_flag_review':'Astra inspected all flagged frames on light/dark backgrounds; no visible checkerboard. V003 K03 saturated-blue preview shows no obvious continuous gray fringe. Tool flags are not erased.','metrics':{'required_frame_denominator':3,'first_composite_pass_count':None,'final_composite_pass_count':None,'reason':'Full required pose/seam checks and owner acceptance not completed; no success percentage claimed.'},'human_art_acceptance':'PENDING','skill_benefit':'NOT_ESTABLISHED','skill_edit':'NOT_PERFORMED','future_generation_preference':'Accuracy first; additional candidates allowed when needed, each retained and traceable. No universal cheap-price claim.','next_decision':'Review the three poses and the K03 occlusion alternative before selecting the next frame/pose repair or full animation expansion.'})

evolution=project/'evolution.jsonl'
existing=[json.loads(line) for line in evolution.read_text(encoding='utf-8').splitlines() if line.strip()]
assert not any(row['event_id'] in ['EV-011','EV-012','EV-013'] for row in existing)
new=[
 {'event_id':'EV-011','type':'EXPERIMENT_RESULT','round_id':'R001','trigger_refs':['R001/attempts','R001/reviews/ASTRA_V001_V002.txt'],'change':'Five raw outputs yielded a body and three arm sources. V001 exposed attachment mismatch; V002 used only translation plus a larger shared cell to improve attachment. All raw sources retained.','evidence_ref':'evidence/experiments/R001/outcome-C001.json'},
 {'event_id':'EV-012','type':'METHOD_CLARIFICATION_AND_CONFIG_REVISION','trigger_refs':['evidence/experiments/R000-SUP002/inputs.json#SRC-016','evidence/experiments/R000-SUP002/inputs.json#SRC-017'],'after_method_version':'0.4','change':'A reasonable part image may be translated as a whole before composition. Local part anchors and final global placement are separate. V003 refined only arm translations after actual review; no new image generation.','historical_method_snapshot':'evidence/experiments/R001/contracts/source-snapshots/METHOD-v0.4-at-V003.md','historical_method_sha256':sha(v4),'scope_limit':'The v0.4 local-coordinate generation template has not yet been used in a new generation call.'},
 {'event_id':'EV-013','type':'QUALITY_AND_GENERATION_PREFERENCE','trigger_ref':'evidence/experiments/R000-SUP002/inputs.json#SRC-018','after_method_version':'0.5','method_sha256':sha(project/'METHOD.md'),'change':'Accuracy first; do not minimize generation calls at the expense of plausible parts. Retain additional candidates and adoption/rejection reasons.','scope_limit':'Owner preference, not a measured price or unlimited budget.'}
]
with evolution.open('a',encoding='utf-8',newline='\n') as stream:
    for event in new:event.update({'recorded_at_utc':now,'origin_kind':'PROJECT_SOURCE','origin_basis':'DOCUMENTED'});stream.write(json.dumps(event,ensure_ascii=False)+'\n')
supp=project/'evidence/experiments/R000-SUP002';snap=supp/'snapshots';snap.mkdir(exist_ok=False)
for name in ['METHOD.md','GOVERNANCE.md','EXPERIMENT_PLAN.md','00_START_HERE.md']:(snap/name).write_bytes((project/name).read_bytes())
with (supp/'SHA256SUMS').open('x',encoding='utf-8',newline='\n') as stream:
    for path in sorted(supp.rglob('*')):
        if path.is_file() and path.name!='SHA256SUMS':stream.write(sha(path)+'  ./'+path.relative_to(supp).as_posix()+'\n')

# Additive checkpoint of currently retained bytes; the round can gain new feedback files.
checkpoint=root/'checkpoints/C001';checkpoint.mkdir(parents=True,exist_ok=False)
artifacts=[{'path':p.relative_to(root).as_posix(),'size_bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(root.rglob('*')) if p.is_file() and 'checkpoints' not in p.relative_to(root).parts]
put(checkpoint/'inventory.json',{'record_type':'project_checkpoint_inventory_not_cloudskill_exchange_manifest','checkpoint_id':'R001-C001','status':'LOCAL_FROZEN_CHECKPOINT','round_state':'OPEN_FOR_NEW_FEEDBACK_ADDITIVE_FILES','timestamp_utc':now,'artifacts':artifacts,'membership_rule':'All R001 retained files outside checkpoints/ at this cutoff; later files are additive, existing listed bytes remain protected.','scope':'Project experiment evidence; not a formal Skill handoff or benefit claim.'})
with (checkpoint/'SHA256SUMS').open('x',encoding='utf-8',newline='\n') as stream:
    for row in artifacts:stream.write(row['sha256']+'  ./../../'+row['path']+'\n')
    stream.write(sha(checkpoint/'inventory.json')+'  ./inventory.json\n')
for row in artifacts:assert sha(root/row['path'])==row['sha256']
print(json.dumps({'status':'PASS','raw_outputs':5,'replayed_composites':9,'catalog_versions':len(catalog['versions']),'viewer_asset_urls_checked':len(paths),'checkpoint_files':len(artifacts),'retained_bytes':sum(row['size_bytes'] for row in artifacts),'r000_unchanged':True,'owner_acceptance':'PENDING'}))
