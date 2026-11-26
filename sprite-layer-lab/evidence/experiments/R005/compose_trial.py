"""Diagnostic only: retain originals, alpha masks, whole-layer registration and results."""
from pathlib import Path
import json,hashlib,importlib.util
from datetime import datetime,timezone
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
url=lambda p:'../'+p.relative_to(project).as_posix()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
raw_cases={}
for p in (root/'observations/raw').glob('*.json'):
    v=json.loads(p.read_text(encoding='utf-8'))
    for c in v.get('cases',[v]):
        if c.get('case_id') and c.get('points'):raw_cases[c['case_id']]=c
cases=['R005-NW-F03-BODY-A01','R005-NW-F03-RIGHT-ARM-A01','R005-NW-F05-BODY-A01','R005-NW-F05-RIGHT-ARM-A01','R005-NW-F03-BODY-A02','R005-NW-F03-RIGHT-ARM-A02']
for c in cases:assert c in raw_cases,c
derived=root/'layers/alpha-cut-v1';derived.mkdir(parents=True,exist_ok=False);sources={}
for c in cases:
    raw=root/'attempts'/c/'raw.png';assert sha(raw)==raw_cases[c]['sha256'];im=Image.open(raw).convert('RGBA');arr=np.asarray(im);alpha=arr[:,:,3];mask=np.where(alpha>=8,255,0).astype('uint8');clean=arr.copy();clean[:,:,3]=np.where(alpha>=8,alpha,0)
    path=derived/(c+'.png');Image.fromarray(clean,'RGBA').save(path);mp=derived/(c+'-mask.png');Image.fromarray(mask,'L').save(mp)
    sources[c]={'path':path,'image':Image.open(path).convert('RGBA'),'raw':raw,'raw_sha256':sha(raw),'sha256':sha(path),'mask':mp,'mask_sha256':sha(mp),'low_alpha_nonzero_pixels_removed':int(((alpha>0)&(alpha<8)).sum())}
put(root/'contracts/alpha-mask-v1.json',{'threshold':8,'operation':'Only set alpha<8 to0;RGB and all alpha>=8 unchanged. No semantic shape/pose/length edit.','basis':'Astra inspected raw alpha bounds and found saturated fringe pixels only below8/255 inA02ARM. Raw files retained and all pose comparisons use unchanged raw.','source_hashes':{c:s['raw_sha256'] for c,s in sources.items()},'removed_low_alpha_pixel_counts':{c:s['low_alpha_nonzero_pixels_removed'] for c,s in sources.items()}})
# These are visible shoulder-plate graphic centers for overlap, not true bone joints.
body_caps={'R005-NW-F03-BODY-A01':[712,577],'R005-NW-F05-BODY-A01':[608,585],'R005-NW-F03-BODY-A02':[704,556]}
put(root/'contracts/registration-v1.json',{'body_cap_graphic_centers':body_caps,'basis':'Root manual visible far-shoulder armor center estimates on actual raw images,about+/-15px. Not anatomical shoulder observation;strictRshoulder remainsunknown.','arm_attachment_basis':'Astra raw Rshoulder visible_proxy sleeve-end center.','policy':'WholeARM translation only;BODY stays at raw coordinates. No scale/rotation/mirror. Raw source poseFAIL/REVIEW is preserved.','scope':'Diagnostic assembly of unaccepted sources,not production acceptance.'})
variants=[('R005-V001','原始來源直疊／未登錄',False,False),('R005-V002','首輪來源／整層肩甲對位',True,False),('R005-V003','F03底圖編輯修正版／F05首輪對照',True,True)]
definitions=[];extent_rows=[];pivot=np.array([627.,960.])
for version,label,register,revised in variants:
    for frame in ['F03','F05']:
        suffix='A02' if revised and frame=='F03' else 'A01';body=f'R005-NW-{frame}-BODY-{suffix}';arm=f'R005-NW-{frame}-RIGHT-ARM-{suffix}'
        shift=np.round(np.array(body_caps[body])-np.array(raw_cases[arm]['points']['Rshoulder']['xy'])).astype(int) if register else np.array([0,0])
        definitions.append({'version':version,'label':label,'frame':frame,'body':body,'arm':arm,'arm_shift':shift})
        lo=np.minimum([0,0],shift);hi=np.maximum([1254,1254],shift+[1254,1254])
        extent_rows.append({'left':max(0,float(pivot[0]-lo[0])),'right':max(0,float(hi[0]-pivot[0])),'up':max(0,float(pivot[1]-lo[1])),'down':max(0,float(hi[1]-pivot[1]))})
planner_path=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\scripts\sprite2d\sprite2d_cell_from_extent.py');spec=importlib.util.spec_from_file_location('common_extent_planner',planner_path);planner=importlib.util.module_from_spec(spec);spec.loader.exec_module(planner);plan=planner.plan(extent_rows,1.02,64,80,current_cell=1254);cell=plan['cell'];offset=np.round(np.array(plan['pivot'])-pivot).astype(int)
put(root/'contracts/composition-v1.json',{'cell':cell,'world_to_cell_translation':offset.tolist(),'canvas_plan':plan,'planner_sha256':sha(planner_path),'basis':'Fit all full source image planes including transparent margins acrossallthree variants;no cropping/squeezing sword to pass. Same cell/pivot for comparison.','source_mask_contract':'alpha-mask-v1.json','alignment_contract':'registration-v1.json','source_quality':'InitialstrictposecomparisonsFAIL;A02BODYREVIEW,ARMFAIL;clothing/weaponaxisvisualdefectsremain. AlloutputsDIAGNOSTIC_ONLY_NOT_ACCEPTED.'})
font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',24);small=ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf',16)
catalog=[];recomp=[]
for version,label,register,revised in variants:
    out=root/'composites'/version;out.mkdir(parents=True,exist_ok=False);preview=root/'previews'/version;preview.mkdir(parents=True,exist_ok=False);layers_root=root/'frame-layers'/version;layers_root.mkdir(parents=True,exist_ok=False);frames=[];contact=Image.new('RGB',(600*2,650),'#eef2ef')
    for index,d in enumerate(x for x in definitions if x['version']==version):
        frame=d['frame'];folder=layers_root/frame;folder.mkdir();body=sources[d['body']];arm=sources[d['arm']]
        arm_canvas=Image.new('RGBA',(cell,cell),(0,0,0,0));arm_canvas.alpha_composite(arm['image'],tuple(offset+d['arm_shift']))
        body_canvas=Image.new('RGBA',(cell,cell),(0,0,0,0));body_canvas.alpha_composite(body['image'],tuple(offset))
        final=arm_canvas.copy();final.alpha_composite(body_canvas);fp=out/f'NW-{frame}.png';final.save(fp)
        layers=[]
        for name,im,source,translation in [('01-ARM',arm_canvas,arm,offset+d['arm_shift']),('02-BODY',body_canvas,body,offset)]:
            p=folder/(name+'.png');im.save(p);ap=folder/(name+'-alpha.png');im.getchannel('A').save(ap)
            layers.append({'id':name,'label':'完整持劍右臂／劍（先）' if name=='01-ARM' else '身體／空左臂／雙腿（後）','image':url(p),'sha256':sha(p),'alpha':url(ap),'source_raw_sha256':source['raw_sha256'],'translation':translation.tolist()})
        rebuilt=Image.new('RGBA',(cell,cell),(0,0,0,0))
        for layer in layers:rebuilt.alpha_composite(Image.open(project/'viewer'/layer['image']).convert('RGBA'))
        assert np.array_equal(np.asarray(rebuilt),np.asarray(final))
        ghost=body_canvas.copy();ghost.putalpha(ghost.getchannel('A').point(lambda a:round(a*.22)));ghost.alpha_composite(arm_canvas);ghost.save(preview/f'NW-{frame}-unoccluded.png')
        arm_canvas.save(preview/f'NW-{frame}-complete-arm.png')
        guide_modes=[]
        for name in ['color-shading','lineart']:
            canvas=Image.new('RGBA',(cell,cell),(0,0,0,0));canvas.alpha_composite(Image.open(root/f'guides/{frame}/{name}.png').convert('RGBA'),tuple(offset));p=preview/f'NW-{frame}-guide-{name}.png';canvas.save(p);guide_modes.append({'id':'guide-'+name,'label':'3D色塊基準' if name=='color-shading' else '3D線稿基準','image':url(p)})
        overlay=Image.new('RGBA',(cell,cell),'#f1f4ef');overlay.alpha_composite(final);draw=ImageDraw.Draw(overlay)
        draw.text((25,22),'青色=3D預期；洋紅=實圖觀測/代理估點（不等於真骨關節）',font=font,fill='#314b45')
        gm=json.loads((root/'contracts/guide-map.json').read_text(encoding='utf-8'))[frame]['points']
        all_marks=[]
        for case_id,shift in [(d['body'],np.array([0,0])),(d['arm'],d['arm_shift'])]:
            for name,point in raw_cases[case_id]['points'].items():
                if point.get('xy') is None:continue
                observed=np.array(point['xy'])+shift+offset;expected=np.array(gm[{'Lhand':'Lwrist','Rhand':'Rwrist'}.get(name,name)])+offset
                x,y=observed;ex,ey=expected;draw.ellipse((ex-5,ey-5,ex+5,ey+5),outline='#19a7ad',width=2);draw.ellipse((x-5,y-5,x+5,y+5),outline='#c94b88',width=2);draw.line([(ex,ey),(x,y)],fill='#ba8b9d',width=1);draw.text((x+8,y),name+(' P' if 'proxy' in point['status'] else ''),font=small,fill='#883d65');all_marks.append({'case':case_id,'name':name,'status':point['status'],'observed_cell_xy':observed.tolist(),'expected_cell_xy':expected.tolist()})
        overlay_path=preview/f'NW-{frame}-registered-points.png';overlay.convert('RGB').save(overlay_path)
        hand=np.array(raw_cases[d['arm']]['points']['Rhand']['xy']);crop=(max(0,int(hand[0]-70)),max(0,int(hand[1]-80)),min(1254,int(hand[0]+70)),min(1254,int(hand[1]+80)));hp=preview/f'NW-{frame}-hand.png';arm['image'].crop(crop).resize((420,480),Image.Resampling.NEAREST).save(hp)
        recipe={'version':version,'frame':frame,'artifact_status':'DIAGNOSTIC_ONLY_NOT_ACCEPTED','sources':[{'case':d['arm'],'raw_sha256':arm['raw_sha256'],'alpha_cut_sha256':arm['sha256']},{'case':d['body'],'raw_sha256':body['raw_sha256'],'alpha_cut_sha256':body['sha256']}],'layers':layers,'cell':[cell,cell],'world_to_cell':offset.tolist(),'arm_registration':d['arm_shift'].tolist(),'no_scale_rotation_or_reflection':True,'recomposition_pixels_equal':True,'final_sha256':sha(fp),'registered_proxy_points':all_marks,'pose_comparison_is_raw':'checks/pose case reports are on unchanged1254raw,not this registered derivative','hand_crop_xyxy':list(crop)}
        rp=out/f'NW-{frame}.json';put(rp,recipe);recomp.append({'version':version,'frame':frame,'pixels_equal':True})
        diagnostics=guide_modes+[{'id':'unoccluded','label':'完整手劍／半透明身體','image':url(preview/f'NW-{frame}-unoccluded.png')},{'id':'complete','label':'完整持劍臂／無身體','image':url(preview/f'NW-{frame}-complete-arm.png')},{'id':'registered-pose','label':'登錄後預期/觀測代理點','image':url(overlay_path)},{'id':'hand','label':'實際持劍手放大','image':url(hp)},{'id':'body-pose','label':'BODY原圖骨架比較','image':url(root/f'checks/pose/{d["body"]}/overlay.png')},{'id':'arm-pose','label':'ARM原圖骨架比較','image':url(root/f'checks/pose/{d["arm"]}/overlay.png')}]
        note='F03手形右手支持；左護臂缺失、刃柄折角仍待修' if revised and frame=='F03' else '首輪來源姿勢/尺度未通過；F03手別未定，其他視覺項另見記錄'
        frames.append({'id':frame,'phase':'舉劍過頭' if frame=='F03' else '弓步主斬','duration_ms':160,'image':url(fp),'composition_record':url(rp),'verdict':'診斷草案／未驗收','note':note,'diagnostics':diagnostics,'layers':layers,'scene_mesh':url(root.parent/f'R004/variants/V05/model/{frame}-mesh.json'),'sources':[{'label':'BODY原始PNG','path':url(body['raw'])},{'label':'ARM原始PNG','path':url(arm['raw'])},{'label':'BODY實際提示詞','path':url(body['raw'].parent/'prompt.txt')},{'label':'ARM實際提示詞','path':url(arm['raw'].parent/'prompt.txt')},{'label':'完整逐步流程Markdown','path':url(root/'WORKFLOW.md')},{'label':'登錄與遮擋規則','path':url(root/'contracts/registration-v1.json')},{'label':'背景alpha遮罩規則','path':url(root/'contracts/alpha-mask-v1.json')},{'label':'BODY量測MD','path':url(root/f'checks/pose/{d["body"]}/MEASUREMENT.md')},{'label':'ARM量測MD','path':url(root/f'checks/pose/{d["arm"]}/MEASUREMENT.md')}]})
        bg=Image.new('RGBA',(cell,cell),'#eef2ef');bg.alpha_composite(final);contact.paste(bg.convert('RGB').resize((600,600),Image.Resampling.LANCZOS),(index*600,0));ImageDraw.Draw(contact).text((index*600+15,615),frame+' '+version,font=font,fill='#26463e')
    cp=preview/'NW-contact.png';contact.save(cp);put(out/'index.json',{'version':version,'frames':frames,'source_gate':'NOT_ACCEPTED_DIAGNOSTIC_ONLY'})
    catalog.append({'id':version,'label':version+' · '+label,'artifact_kind':'MODEL_ART_DIAGNOSTIC','status':'DIAGNOSTIC_REVIEW','method_version':'0.11','record':url(root/'WORKFLOW.md'),'scene_camera':url(root.parent/'R004/variants/V05/projection/camera.json'),'note':'正式人物試產兩個非相鄰關鍵格；來源/投影/服裝或武器線形仍有問題。保留全圖層、原圖與骨架對照，尚非完整8格或正式交付。','models':{'orchestrator':'gpt-6-luna（請求值）','tool':'image_gen__imagegen','image_model':None,'note':'底層影像模型未公開；6人物raw+1流程說明圖，本版僅採指定來源。'},'directions':{'NW':{'status':'DIAGNOSTIC_REVIEW','frames':frames,'sequence_label':'2個非相鄰關鍵格／停用循環播放','playback_allowed':False,'contact_sheet':url(cp),'note':'以逐格比較用途呈現，不把F03/F05連播當完整揮砍。'}},'owner_acceptance':'PENDING'})
put(root/'catalog-entries.json',catalog);put(root/'checks/recomposition.json',{'scope':'Actualretainedalpha-cuttransformedlayersrebuildall6diagnosticcomposites','status':'PASS_PIXELS','frames':recomp})
with (root/'workflow-events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'timestamp_utc':datetime.now(timezone.utc).isoformat(),'step':'S06','status':'DIAGNOSTIC_COMPOSITES_CREATED','variants':3,'frames':6,'cell':cell,'source_quality':'NOT_ACCEPTED','source_pose_errors_not_repaired_by_registration':True},ensure_ascii=False)+'\n')
print(json.dumps({'variants':3,'diagnostic_composites':6,'cell':cell,'offset':offset.tolist(),'recomposition':'PASS_PIXELS','source_quality':'NOT_ACCEPTED'}))
