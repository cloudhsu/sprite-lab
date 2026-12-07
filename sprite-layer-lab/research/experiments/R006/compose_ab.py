"""Same-canvas A/B assembly; no scaling, rotation, mirroring or joint fitting."""
from pathlib import Path
from datetime import datetime,timezone
import copy,hashlib,json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
url=lambda p:'../'+p.relative_to(project).as_posix()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
revision=int(sys.argv[1]) if len(sys.argv)>1 else 1
selection=json.loads(Path(sys.argv[2]).read_text(encoding='utf-8')) if len(sys.argv)>2 else {}
raw_cases={}
for path in (root/'observations/raw').glob('*.json'):
    data=json.loads(path.read_text(encoding='utf-8'))
    for case in data.get('cases',[data]):
        if case.get('case_id') and case.get('points'):
            if case['case_id'] in raw_cases:assert raw_cases[case['case_id']]['points']==case['points']
            raw_cases[case['case_id']]=case
guides=json.loads((root/'contracts/guide-map.json').read_text(encoding='utf-8'))
cell=1254;catalog=[];checks=[]
contract={'revision':revision,'cell':[cell,cell],
 'root_registration':'Both methods use one whole-character translation: expected minus observed mean of visible L/R sole graphic proxies. It is a graphic baseline, not an inferred weight-bearing point.',
 'A_arm_registration':'One whole-arm translation matching source sleeve attachment graphic proxy to BODY far shoulder attachment proxy, before shared root translation.',
 'source_pose_failures_preserved':True,'no_scale_rotation_mirror_joint_fit':True,
 'alpha_policy':'Set source alpha<8 to0 only; raw images unchanged.',
 'fresh_final_visual_review_required':True}
put(root/f'contracts/composition-v{revision}.json',contract)
for method in ['A','B']:
    version=f'R006-{method}-V{revision:03}'
    out=root/'composites'/version;out.mkdir(parents=True,exist_ok=False)
    preview=root/'previews'/version;preview.mkdir(parents=True,exist_ok=False)
    frames=[];contact=Image.new('RGBA',(1000,540),'#eef2ef')
    for i,frame in enumerate(['F03','F05']):
        default=[f'R006-A-NW-{frame}-BODY-A01',f'R006-A-NW-{frame}-RIGHT-ARM-A01'] if method=='A' else [f'R006-B-NW-{frame}-FULL-A01']
        ids=selection.get(method,{}).get(frame,default)
        cases=[raw_cases[c] for c in ids]
        anchor=cases[0]['points'];expected=guides[frame]['points']
        root_shift=np.rint(np.mean([expected['Lplant'],expected['Rplant']],axis=0)-np.mean([anchor['Lsole_proxy']['xy'],anchor['Rsole_proxy']['xy']],axis=0)).astype(int)
        arm_shift=np.array([0,0])
        if method=='A':arm_shift=np.rint(np.array(anchor['Rshoulder_proxy']['xy'])-np.array(cases[1]['points']['Rshoulder_proxy']['xy'])).astype(int)
        layers_dir=root/'frame-layers'/version/frame;layers_dir.mkdir(parents=True,exist_ok=False)
        placed={};unregistered={};sources=[];clipped=[]
        for n,case in enumerate(cases):
            raw=root/'attempts'/case['case_id']/'raw.png';assert sha(raw)==case['sha256']
            rgba=np.array(Image.open(raw).convert('RGBA'));rgba[:,:,3]=np.where(rgba[:,:,3]>=8,rgba[:,:,3],0);clean=Image.fromarray(rgba)
            clean_path=layers_dir/(case['case_id']+'-alpha-cut.png');clean.save(clean_path)
            shift=root_shift+(arm_shift if method=='A' and n==1 else np.array([0,0]))
            canvas=Image.new('RGBA',(cell,cell),(0,0,0,0));canvas.alpha_composite(clean,tuple(shift));placed[case['case_id']]=canvas
            unregistered[case['case_id']]=clean
            ys,xs=np.nonzero(rgba[:,:,3]>=8)
            crop_loss=int(((xs+shift[0]<0)|(xs+shift[0]>=cell)|(ys+shift[1]<0)|(ys+shift[1]>=cell)).sum())
            clipped.append({'case':case['case_id'],'opaque_pixels_outside_canvas':crop_loss})
            sources.append({'case':case['case_id'],'raw_sha256':sha(raw),'raw':url(raw),'alpha_cut':url(clean_path),
                            'alpha_cut_sha256':sha(clean_path),'translation':shift.tolist()})
        order=list(reversed(ids)) if method=='A' else ids
        final=Image.new('RGBA',(cell,cell),(0,0,0,0));before=final.copy();layers=[]
        for index,case_id in enumerate(order):
            canvas=placed[case_id];final.alpha_composite(canvas);before.alpha_composite(unregistered[case_id])
            p=layers_dir/f'{index+1:02}-{("ARM" if "RIGHT-ARM" in case_id else "BODY" if "BODY" in case_id else "FULL")}.png';canvas.save(p)
            mask=p.with_name(p.stem+'-alpha.png');canvas.getchannel('A').save(mask)
            layers.append({'id':p.stem,'label':p.stem+'／'+case_id,'image':url(p),'alpha':url(mask),'sha256':sha(p)})
        fp=out/f'NW-{frame}.png';final.save(fp);before_path=preview/f'NW-{frame}-before-registration.png';before.save(before_path)
        rebuild=Image.new('RGBA',(cell,cell),(0,0,0,0))
        for layer in layers:rebuild.alpha_composite(Image.open(project/'viewer'/layer['image']).convert('RGBA'))
        assert np.array_equal(np.array(rebuild),np.array(final))
        recipe={'version':version,'method':method,'frame':frame,'sources':sources,'cell':[cell,cell],
                'root_translation':root_shift.tolist(),'A_arm_translation':arm_shift.tolist(),
                'layers':layers,'recomposition_pixels_equal':True,'no_scale_rotation_mirror_joint_fit':True,
                'clipping':clipped,'final_sha256':sha(fp),'quality_status':'NOT_ACCEPTED_REVIEW_REQUIRED'}
        rp=out/f'NW-{frame}.json';put(rp,recipe);checks.append({'version':version,'frame':frame,'recomposition_pixels_equal':True,'clipping':clipped})
        diagnostics=[{'id':'before-registration','label':'原始座標直疊／登錄前','image':url(before_path)}]
        for mode,label in [('color-shading','共同3D色塊陰影'),('lineart','共同3D線稿')]:
            diagnostics.append({'id':'guide-'+mode,'label':label,'image':url(Path(guides[frame]['images'][mode]['path']))})
        if method=='A':
            body=placed[ids[0]].copy();body.putalpha(body.getchannel('A').point(lambda a:round(a*.22)));body.alpha_composite(placed[ids[1]])
            gp=preview/f'NW-{frame}-unoccluded.png';body.save(gp)
            diagnostics.append({'id':'unoccluded','label':'完整手劍／半透明BODY','image':url(gp)})
        links=[]
        for source in sources:
            folder=root/'attempts'/source['case']
            links += [{'label':source['case']+' raw','path':url(folder/'raw.png')},
                      {'label':source['case']+' 實際提示詞','path':url(folder/'prompt.txt')},
                      {'label':source['case']+' 原圖標點推導MD','path':url(root/'checks/pose'/source['case']/'MEASUREMENT.md')}]
        links += [{'label':'匹配A/B契約','path':url(root/'contracts/ab-v1.json')},
                  {'label':'本版平移／疊序規則','path':url(root/f'contracts/composition-v{revision}.json')},
                  {'label':'A/B統計Markdown','path':url(root/'STATISTICS.md')}]
        frames.append({'id':frame,'phase':'過頭預備' if frame=='F03' else '弓步主斬','duration_ms':160,
                       'image':url(fp),'composition_record':url(rp),'layers':layers,'diagnostics':diagnostics,'sources':links,
                       'verdict':'匹配A/B試驗／未驗收','note':'原圖與登錄後分開；手部/武器/姿勢仍需審查。',
                       'scene_mesh':url(root.parent/f'R004/variants/V05/model/{frame}-mesh.json')})
        thumb=final.copy();thumb.thumbnail((500,500));contact.alpha_composite(thumb,(i*500,0))
    cp=preview/'NW-contact.png';contact.convert('RGB').save(cp)
    entry={'id':version,'label':version+(' · A分層合成' if method=='A' else ' · B整張3D底圖直接產圖'),
           'artifact_kind':'MODEL_ART_DIAGNOSTIC','status':'DIAGNOSTIC_REVIEW','method_version':'0.12',
           'record':url(root/'WORKFLOW.md'),'scene_camera':url(root.parent/'R004/variants/V05/projection/camera.json'),
           'note':'匹配NW F03/F05兩格；相同1254畫布、導引與共用參考。非完整8格，無使用者驗收。',
           'models':{'orchestrator':'gpt-6-luna（請求值）','tool':'image_gen__imagegen','image_model':None,'note':'底層影像模型未公開；呼叫與來源逐筆保留。'},
           'directions':{'NW':{'status':'DIAGNOSTIC_REVIEW','frames':frames,'playback_allowed':False,
                    'sequence_label':'2個非相鄰關鍵格／停用循環播放','contact_sheet':url(cp)}},'owner_acceptance':'PENDING'}
    put(out/'index.json',entry);catalog.append(entry)
put(root/f'checks/composition-v{revision}.json',{'frames':checks,'status':'PASS_PIXELS_ONLY'})
path=project/'viewer/catalog.json';old=path.read_bytes();put(root/'history/catalog'/('before-composition-v'+str(revision)+'-'+hashlib.sha256(old).hexdigest()+'.json'),json.loads(old))
value=json.loads(old);existing={v['id'] for v in value['versions']};assert not any(v['id'] in existing for v in catalog)
value['versions'].extend(catalog);path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (root/'workflow-events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'timestamp_utc':datetime.now(timezone.utc).isoformat(),'step':'S04','status':'MATCHED_FINALS_PUBLISHED','versions':[v['id'] for v in catalog],'source_gate':'NOT_ACCEPTED'},ensure_ascii=False)+'\n')
print(json.dumps({'versions':[v['id'] for v in catalog],'frames':len(checks),'cell':cell,'recomposition':'PASS_PIXELS_ONLY'}))
