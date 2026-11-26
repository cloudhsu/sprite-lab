"""R001 composition experiment: preserve V001, add a rigidly registered V002.

No source anatomy is painted or warped. Existing shared extent planning is used.
"""
from pathlib import Path
import json,hashlib,importlib.util,subprocess,sys
from datetime import datetime,timezone
from PIL import Image,ImageDraw,ImageChops

root=Path(__file__).resolve().parent
project=root.parents[2]
skill_root=Path(r'D:\Cloud\cloudbox-skills\.agents\skills')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def put(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')
def viewpath(path):return '../'+path.relative_to(project).as_posix()
contract_path=root/'contracts/pose-contract-v1.json'
contract=json.loads(contract_path.read_text(encoding='utf-8'))
poses=contract['frames']
jobs=['R001-BODY-A01']+[f"R001-NW-{p['id']}-ARM-A01" for p in poses]
sources={}
for job in jobs:
    directory=root/'attempts'/job
    report=json.loads((directory/'response.txt').read_text(encoding='utf-8'))
    source=directory/'raw.png'
    exact_source=Path(report['raw_source'])
    assert sha(source)==sha(exact_source),job
    assert report['actual_submitted_prompt'].strip()==(directory/'prompt.txt').read_text(encoding='utf-8').strip(),job
    image=Image.open(source).convert('RGBA')
    assert image.size==(1254,1254), (job,image.size)
    dest=root/'layers'/f'{job}.png'
    with dest.open('xb') as stream:stream.write(source.read_bytes())
    sources[job]={'path':dest,'image':image,'sha256':sha(dest),'attempt':directory}

# These are manual observations of the actual isolated attachment ends, not rig predictions.
observed={'K01':[735,570],'K02':[670,390],'K03':[650,360]}
target=[650,340]
shifts={key:[target[0]-point[0],target[1]-point[1]] for key,point in observed.items()}
body=sources['R001-BODY-A01']['image']
measurements=[]
pivot=contract['pivot']
for pose in poses:
    arm=sources[f"R001-NW-{pose['id']}-ARM-A01"]['image']
    boxes=[]
    for image,shift in [(body,[0,0]),(arm,shifts[pose['id']])]:
        box=image.getchannel('A').point(lambda x:255 if x>=128 else 0).getbbox()
        boxes.append([box[0]+shift[0],box[1]+shift[1],box[2]+shift[0],box[3]+shift[1]])
    box=[min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes)]
    measurements.append({'left':max(0,pivot[0]-box[0]),'right':max(0,box[2]-pivot[0]),'up':max(0,pivot[1]-box[1]),'down':max(0,box[3]-pivot[1])})
planner_path=skill_root/'game-2d-art-pipeline/scripts/sprite2d/sprite2d_cell_from_extent.py'
spec=importlib.util.spec_from_file_location('shared_extent_planner',planner_path)
planner=importlib.util.module_from_spec(spec);spec.loader.exec_module(planner)
plan=planner.plan(measurements,safety_factor=1.1,quantum=64,minimum_down=80,current_cell=1254)
put(root/'checks/cell-plan-v2.json',{'tool_path':str(planner_path),'tool_sha256':sha(planner_path),'observation_alpha_threshold':128,'measured_extents':measurements,'result':plan,'limits':'Pixel extents use actual layers plus manual rigid registration; the manually selected shoulder endpoints are not automatic anatomical detection.'})
put(root/'reviews/root-source-observations-v1.json',{'reviewer_role':'root agent, not user acceptance','observed_source_attachment_points':observed,'body_attachment_target':target,'point_basis':'Manual visual estimate on independently inspected source images; approximate, not measured 3D joints.','registration_transform_type':'translation_only_no_rotation_no_scaling_no_warp','translations':shifts,'findings':[{'id':'DEFECT-001','scope':'K01','finding':'The isolated arm source did not follow the guide attachment; without registration its shoulder end floats away from the body.','original_contract_status':'FAIL_GUIDE_ADHERENCE'},{'id':'DEFECT-002','scope':'K01 K02 K03','finding':'Projected wrist and blade-tip locations do not exactly match the original guide. Registered V002 is a new composition hypothesis, not evidence those original pose targets passed.'},{'id':'LIMIT-001','scope':'all','finding':'Static body and empty left arm isolate arm/occlusion; three key poses are not a complete natural six/eight-frame swing.'}],'image_acceptance':'PENDING_OWNER_REVIEW'})
put(root/'contracts/composition-revision-v2.json',{'id':'R001-COMP-v2','created_at_utc':datetime.now(timezone.utc).isoformat(),'supersedes_composition':'R001-V001','does_not_rewrite_pose_contract':sha(contract_path),'reason':'Actual image-generated shoulder endpoints did not consistently follow the supplied guide. Test whether pure translation and one larger shared cell improve attachment without redrawing any source.','manual_attachment_points':observed,'target_attachment':target,'translations':shifts,'cell_plan_path':'../checks/cell-plan-v2.json','cell_plan_sha256':sha(root/'checks/cell-plan-v2.json'),'source_anatomy_unchanged':True,'hypothesis_status':'EXPERIMENTAL_NOT_VALIDATED','human_acceptance':'PENDING'})

versions=[]
for revision in [1,2]:
    name=f'R001-V{revision:03d}'
    dest=root/'composites'/name;dest.mkdir(exist_ok=False)
    masks_dir=root/'masks'/name;masks_dir.mkdir(exist_ok=False)
    preview_dir=root/'previews'/name;preview_dir.mkdir(exist_ok=False)
    cell=1254 if revision==1 else plan['cell']
    offset=[0,0] if revision==1 else [round(plan['pivot'][0]-pivot[0]),round(plan['pivot'][1]-pivot[1])]
    frame_records=[];gif_frames=[];contact=Image.new('RGB',(512*3,560),'#eef2ec')
    for index,pose in enumerate(poses):
        arm_id=f"R001-NW-{pose['id']}-ARM-A01"
        arm=sources[arm_id]['image']
        shift=[0,0] if revision==1 else shifts[pose['id']]
        front=Image.new('L',arm.size,0)
        if pose['front_split_y'] is not None:
            ImageDraw.Draw(front).rectangle((0,pose['front_split_y'],1254,1254),fill=255)
        rear=ImageChops.invert(front)
        front_path=masks_dir/f"{pose['id']}-front.png";rear_path=masks_dir/f"{pose['id']}-rear.png"
        front.save(front_path);rear.save(rear_path)
        assert ImageChops.add(front,rear).getextrema()==(255,255)
        image=Image.new('RGBA',(cell,cell),(0,0,0,0))
        behind=arm.copy();behind.putalpha(ImageChops.multiply(arm.getchannel('A'),rear))
        ahead=arm.copy();ahead.putalpha(ImageChops.multiply(arm.getchannel('A'),front))
        arm_at=(offset[0]+shift[0],offset[1]+shift[1])
        image.alpha_composite(behind,arm_at)
        image.alpha_composite(body,tuple(offset))
        image.alpha_composite(ahead,arm_at)
        output=dest/f"NW-{pose['id']}.png";image.save(output)
        recipe_path=dest/f"NW-{pose['id']}.json"
        recipe={'version':name,'frame':pose['id'],'canvas':[cell,cell],'pivot':[pivot[0]+offset[0],pivot[1]+offset[1]],'source_contract_sha256':sha(contract_path),'revision_contract_sha256':sha(root/'contracts/composition-revision-v2.json') if revision==2 else None,'layers':[{'id':'ARM_R_WEAPON','path':sources[arm_id]['path'].relative_to(root).as_posix(),'sha256':sources[arm_id]['sha256'],'translation':list(arm_at),'scale':1.0},{'id':'BODY_WITH_EMPTY_LEFT_ARM','path':sources['R001-BODY-A01']['path'].relative_to(root).as_posix(),'sha256':sources['R001-BODY-A01']['sha256'],'translation':offset,'scale':1.0}],'operations':[{'source':'ARM_R_WEAPON','mask':rear_path.relative_to(root).as_posix(),'mask_sha256':sha(rear_path)},{'source':'BODY_WITH_EMPTY_LEFT_ARM','mask':None},{'source':'ARM_R_WEAPON','mask':front_path.relative_to(root).as_posix(),'mask_sha256':sha(front_path)}],'mask_policy':'Complementary binary source-pixel partitions, alpha multiplication, source-over composition; no new hand or blade generated for front/rear.','output_sha256':sha(output),'technical_acceptance':'PENDING_REVIEW','owner_acceptance':'PENDING','origin_kind':'MODEL_EXPERIMENT','origin_basis':'DOCUMENTED'}
        put(recipe_path,recipe)
        frame_records.append({'id':pose['id'],'phase':pose['phase'],'duration_ms':pose['duration_ms'],'image':viewpath(output),'composition_record':viewpath(recipe_path),'verdict':'待審閱' if revision==2 else '接點未校正／保留對照','note':'三個關鍵姿勢之一，非完整動畫','layers':[{'id':'BODY_WITH_EMPTY_LEFT_ARM','label':'身體與空左手','image':viewpath(sources['R001-BODY-A01']['path']),'sha256':sources['R001-BODY-A01']['sha256']},{'id':'ARM_R_WEAPON','label':'本格右臂、右手與劍','image':viewpath(sources[arm_id]['path']),'sha256':sources[arm_id]['sha256']}],'sources':[{'label':'本格實際提示詞','path':viewpath(sources[arm_id]['attempt']/'prompt.txt')},{'label':'產圖回傳／模型資訊','path':viewpath(sources[arm_id]['attempt']/'response.txt')},{'label':'姿勢契約','path':viewpath(contract_path)},{'label':'前景遮罩','path':viewpath(front_path)},{'label':'後景遮罩','path':viewpath(rear_path)}]})
        for background,label in [('#edf1e8','light'),('#202d35','dark')]:
            canvas=Image.new('RGBA',image.size,background);canvas.alpha_composite(image);canvas.convert('RGB').save(preview_dir/f"NW-{pose['id']}-{label}.png")
        thumb=Image.new('RGBA',image.size,'#eef2ec');thumb.alpha_composite(image);thumb=thumb.convert('RGB').resize((512,512),Image.Resampling.LANCZOS)
        contact.paste(thumb,(index*512,0));ImageDraw.Draw(contact).text((index*512+16,526),pose['id']+' / '+name,fill='#274b43')
        gif_frames.append(thumb.resize((420,420),Image.Resampling.LANCZOS))
    contact.save(preview_dir/'NW-contact.png')
    gif_frames[0].save(preview_dir/'NW-keyposes.gif',save_all=True,append_images=gif_frames[1:],duration=[p['duration_ms'] for p in poses],loop=0,disposal=2)
    put(dest/'index.json',{'version':name,'frames':frame_records,'canvas':[cell,cell],'source_count':4,'scope':'three NW key poses, not complete six/eight-frame animation','first_composite_pass_count':None,'final_pass_count':None,'required_denominator':3,'owner_acceptance':'PENDING'})
    versions.append({'id':name,'label':name+' · '+('首次合成對照' if revision==1 else '接點對位試驗'),'method_version':'0.3','status':'REVIEW_REQUIRED','record':'../evidence/experiments/R001/00_README.md','note':'三個 NW 關鍵姿勢，圖層與合成均保留；尚待美術審閱。','models':{'orchestrator':'gpt-6-luna（請求值）','tool':'image_gen__imagegen','image_model':None,'note':'內建工具未公開底層模型；Python CLI 預設另記為 gpt-image-2。'},'reference':{'image':'../evidence/experiments/R001/attempts/R001-REF-NW-A01/raw.png','note':'共用參考，非完成動畫格；實驗仍保留比例較修長的已知差異。'},'directions':{'NW':{'status':'REVIEW_REQUIRED','note':'首次原位合成，有明顯接點偏差。' if revision==1 else '同一批原始圖層，以平移對位及共用較大畫布合成；原始姿勢目標未宣稱通過。','sequence_label':'3 張關鍵姿勢循環，非完整 6／8 格','frames':frame_records}},'preview_gif':viewpath(preview_dir/'NW-keyposes.gif'),'contact_sheet':viewpath(preview_dir/'NW-contact.png')})

# Catalog is a derived current view; preserve each actual composition index above.
catalog_path=project/'viewer/catalog.json'
catalog=json.loads(catalog_path.read_text(encoding='utf-8'))
catalog['versions']=versions
catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

# Run the existing read-only crop checker against every actual exported frame.
checker=skill_root/'game-art-pipeline/scripts/check_sprite_crop_integrity.py'
qc=[]
for version in versions:
    files=[str(root/'composites'/version['id']/f"NW-{pose['id']}.png") for pose in poses]
    for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe','sequence-qc']:
        argv=[sys.executable,str(checker),mode,*files]
        if mode=='sequence-qc':argv.append('--reject-edge-touch')
        result=subprocess.run(argv,capture_output=True)
        log=root/'checks'/f"{version['id']}-{mode}.txt"
        log.write_bytes(result.stdout+b'\nSTDERR:\n'+result.stderr)
        qc.append({'version':version['id'],'mode':mode,'argv':argv,'checker_sha256':sha(checker),'exit_code':result.returncode,'log':log.relative_to(root).as_posix(),'interpretation':'Contract-limited mechanical result; not pose, grip or owner acceptance.'})
put(root/'checks/mechanical-qc-v1.json',{'runs':qc,'limits':['No semantic anatomy inference.', 'Sequence proxies do not establish absolute pelvis/foot location.', 'All flagged artifacts require review; no source pixels auto-corrected.']})
print(json.dumps({'versions':[v['id'] for v in versions],'frames_each':3,'source_artifacts':4,'v2_cell':plan['cell'],'v2_source_scale':1.0,'qc_exit_codes':[x['exit_code'] for x in qc]},ensure_ascii=False))
