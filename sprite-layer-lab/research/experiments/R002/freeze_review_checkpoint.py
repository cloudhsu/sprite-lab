"""Freeze this review point; never overwrite an existing checkpoint."""
from pathlib import Path
import hashlib,json,shutil
from datetime import datetime,timezone
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,value):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
now=datetime.now(timezone.utc).isoformat()
previous=root.parent/'R001';old=json.loads((previous/'checkpoints/C001/inventory.json').read_text(encoding='utf-8'))
for item in old['artifacts']:assert sha(previous/item['path'])==item['sha256'],item['path']
assert sha(root/'contracts/source-snapshots/METHOD.md')==json.loads((root/'contracts/calibration-v1.json').read_text(encoding='utf-8'))['method_sha256']
assert sha(root/'working-baselines/METHOD.md')==sha(root/'contracts/source-snapshots/METHOD.md')
catalog=json.loads((project/'viewer/catalog.json').read_text(encoding='utf-8'));paths=set()
def visit(value):
    if isinstance(value,dict):
        for x in value.values():visit(x)
    elif isinstance(value,list):
        for x in value:visit(x)
    elif isinstance(value,str) and value.startswith('../'):
        p=(project/'viewer'/value).resolve();p.relative_to(project);assert p.is_file(),str(p);paths.add(p)
visit(catalog)
attempts=[]
for folder in sorted((root/'attempts').iterdir()):
    if not folder.is_dir():continue
    raw=folder/'raw.png';execution=folder/'execution.json'
    status='IMAGE_RETURNED' if raw.exists() else 'NO_IMAGE'
    call_status=folder/'call-status.json'
    if call_status.exists():status=json.loads(call_status.read_text(encoding='utf-8'))['status']
    attempts.append({'id':folder.name,'status':status,'raw_sha256':sha(raw) if raw.exists() else None,'execution':json.loads(execution.read_text(encoding='utf-8')) if execution.exists() else None})
assert len(attempts)==7 and sum(x['raw_sha256'] is not None for x in attempts)==5
qa=json.loads((root/'checks/viewer-browser-A02.json').read_text(encoding='utf-8'));assert qa['status']=='PASS'
interpretation={'recorded_at_utc':now,'tool_verdict_preserved':True,'matte_residue':{'FP01_flagged_frames':8,'FP02_flagged_frames':8,'original_exit_code':1,'root_visual_scope':'FP02 all eight final frames on saved light/dark/blue contact sheets; retained source/hand crops also inspected. FP01 initial light overview/source diagnostics reviewed.','observed':'Warning ranges overlap intended white hair, gray armor and blade. No large baked checkerboard visible at contact-sheet scale. This does not prove all zoomed pixels are clean. Original flags remain.','disposition':'DESIGN_COLOR_OVERLAP_LIKELY; NOT_TOOL_PASS'},'aesthetic_defects':['Elbow seams remain in complete unoccluded sources; do not accept merely because body occludes them.','Fixed body and feet lack natural motion/weight transfer.','Fine colored edge pixels can be seen in enlarged hand diagnostics; not treated as perfect production edges.'],'owner_acceptance':'PENDING'}
put(root/'reviews/QC-interpretation.json',interpretation)
put(root/'checks/project-validation.json',{'timestamp_utc':now,'historical_R001_checkpoint_files_verified':len(old['artifacts']),'historical_R001_bytes_unchanged':True,'frozen_METHOD_v06_matches_generation_contract':True,'catalog_local_file_targets_verified':len(paths),'catalog_path_escape_count':0,'browser_report':'checks/viewer-browser-A02.json','checks_do_not_constitute_art_acceptance':True})
outcome={'round_id':'R002','review_point':'C001','timestamp_utc':now,'production_state':'COMPOSITED_WITH_KNOWN_FLAWS','owner_acceptance':'PENDING','method_status':'0.7 PROPOSED after review; actual generations used frozen0.6, fixed-part variants separately frozen.','scope':'NW8-frame fixed-source feasibility and direction-dependent composition. Not complete eight-direction art delivery.','attempts':attempts,'generation_calls':7,'raw_images_returned':5,'calls_without_image':2,'generated_composite_variants':['R002-FP01','R002-FP02'],'frames_per_variant':8,'final_composite_pngs':16,'placed_RGBA_layers':80,'placed_effective_alpha_masks':80,'native_modules_per_variant':4,'recomposition':'All16 final images equal RGBA recomposition from retained placed layers, as checked in version-specific reports.','hand_source':'K02 selected against A04 right-hand anatomy reference. No per-frame regenerated or mirrored fingers; positive uniform affine resampling uses bicubic interpolation, so transformed pixel values are resampled, not byte-identical to native pixels.','scale_evidence':'186/143/430px are declared2D rig distances. Left arm guide is manual with joint-center uncertainty, not automated image anatomy measurement.','direction_order_authority':'NW RIGHT_ARM_HAND_SWORD then BODY; SE BODY then RIGHT_ARM_HAND_SWORD. Other six UNVERIFIED. Only NW has generated frames.','improvements_supported':['F04 right hand/grip visible source relation independently reviewed.','NW body/near left arm overlay changes prior back-side sword read.','FP02 reduces F01/F06 triangular elbow artifacts relative to FP01.'],'remaining_defects':interpretation['aesthetic_defects'],'mechanical_qc':{'edge_clip':'NO_FLAGS in both variants','stray_fragment':'NO_FLAGS in both variants','edge_fringe':'NO_FLAGS in both variants','sequence_qc':'NO_FLAGS in both variants','matte_residue':'FLAGGED all8 in each variant; original exit1/logs retained, human interpretation separate.'},'browser_qa':{'report':'checks/viewer-browser-A02.json','status':'PASS','actual_diagnostic_images_loaded':40,'placed_layers_per_frame':5,'desktop_and_mobile_layout':True,'reference_card_image_containment':True},'review_records':['reviews/R002-FP01-ASTRA.md','reviews/R002-FP02-ASTRA.md','reviews/QC-interpretation.json'],'visible_generation_cost':None,'cost_evidence':'Tool did not expose billing; no estimated amount invented. Individual visible execution durations retained in attempts.','model_metadata':'Project actors.json: requested agent gpt-6-luna; tool image_gen__imagegen; backing image model not exposed.','next_candidate':'Generate continuous complete-arm sources against fixed pose/scale guides; compare F01/F04/F06 before body occlusion. Not executed yet.','skill_files_modified':False,'skill_adoption':'NOT_PROPOSED','formal_exchange_bundle':'NOT_EXPORTED','local_url':'http://127.0.0.1:8765/viewer/#version=R002-FP02&direction=NW&frame=3'}
put(root/'outcome.json',outcome)
checkpoint=root/'checkpoints/C001';checkpoint.mkdir(parents=True,exist_ok=False)
snap=checkpoint/'project-snapshots'
for name in ['00_START_HERE.md','METHOD.md','EXPERIMENT_PLAN.md','GOVERNANCE.md','ART_BRIEF.md','actors.json','direction-layers.json','evolution.jsonl','templates/layer-prompt.txt','viewer/index.html','viewer/style.css','viewer/app.js','viewer/catalog.json']:
    target=snap/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(project/name,target)
artifacts=[{'path':p.relative_to(root).as_posix(),'size_bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(root.rglob('*')) if p.is_file() and '__pycache__' not in p.parts]
inventory={'record_type':'project_checkpoint_inventory_not_cloudskill_exchange_manifest','checkpoint_id':'R002-C001','status':'LOCAL_FROZEN_REVIEW_POINT','timestamp_utc':now,'round_state':'OPEN_FOR_NEW_FEEDBACK_ADDITIVE_FILES','scope':'All R002 files present at cutoff plus snapshots of governed project docs and viewer; inventory itself and checksum file excluded from artifact rows. Preserve these bytes; later discussion uses new artifacts/events.','artifacts':artifacts,'total_size_bytes':sum(x['size_bytes'] for x in artifacts),'owner_acceptance':'PENDING'}
put(checkpoint/'inventory.json',inventory)
with (checkpoint/'SHA256SUMS').open('x',encoding='utf-8',newline='\n') as f:
    for item in artifacts:f.write(item['sha256']+'  '+item['path']+'\n')
    f.write(sha(checkpoint/'inventory.json')+'  checkpoints/C001/inventory.json\n')
for item in artifacts:assert sha(root/item['path'])==item['sha256']
print(json.dumps({'checkpoint':'R002-C001','artifact_files':len(artifacts),'bytes':inventory['total_size_bytes'],'historical_R001_unchanged':len(old['artifacts']),'catalog_paths_verified':len(paths),'owner_acceptance':'PENDING'}))
