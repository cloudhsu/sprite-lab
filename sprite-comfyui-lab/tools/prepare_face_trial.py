"""Prepare R004 source crops, a fixed face mask and literal edit packets. No calls."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,uuid
import numpy as np
from PIL import Image,ImageDraw

LAB=Path(__file__).resolve().parents[1];ROOT=LAB.parent;BASE=LAB/'research/experiments/R004'
SOURCE=LAB/'research/experiments/R003/jobs/A01/raw.png'
SOURCE_SHA='5e1122b27d09d3bc0a70262c753eaa9b983c85c495d8f511b289a36cf898e1ce'
CROP=(184,8,312,136)
POLYGON=[(241,52),(255,51),(269,58),(276,73),(276,92),(269,108),(256,116),(242,112),(232,99),(228,81),(231,64)]
COLOR=(31,223,87)
JOBS=['COMFY-R004-FACE-A01','COMFY-R004-FACE-B01']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,ensure_ascii=False,indent=2);stream.write('\n')

def workflow(source_name,mask_name,x,y,prefix):
    api={'1':{'class_type':'LoadImage','inputs':{'image':'R004-original.png'}},
         '2':{'class_type':'LoadImage','inputs':{'image':source_name}},
         '3':{'class_type':'LoadImage','inputs':{'image':mask_name}},
         '4':{'class_type':'ImageToMask','inputs':{'image':['3',0],'channel':'red'}},
         '5':{'class_type':'ImageCompositeMasked','inputs':{'destination':['1',0],'source':['2',0],'mask':['4',0],'x':x,'y':y,'resize_source':False}},
         '6':{'class_type':'SaveImage','inputs':{'images':['5',0],'filename_prefix':prefix}}}
    types={'1':['IMAGE','MASK'],'2':['IMAGE','MASK'],'3':['IMAGE','MASK'],'4':['MASK'],'5':['IMAGE'],'6':['IMAGE']}
    pos={'1':[0,0],'2':[0,250],'3':[0,500],'4':[340,500],'5':[680,200],'6':[1040,200]}
    widgets={'1':['R004-original.png','image'],'2':[source_name,'image'],'3':[mask_name,'image'],'4':['red'],'5':[x,y,False],'6':[prefix]}
    nodes=[];links=[]
    for key,node in api.items():
        inputs=[]
        for name,value in node['inputs'].items():
            if not isinstance(value,list):continue
            source,slot=value;link=len(links)+1;kind=types[source][slot]
            links.append([link,int(source),slot,int(key),len(inputs),kind]);inputs.append({'name':name,'type':kind,'link':link})
        nodes.append({'id':int(key),'type':node['class_type'],'pos':pos[key],'size':[300,210],'flags':{},'order':len(nodes),'mode':0,
                      'inputs':inputs,'outputs':[],'properties':{'Node name for S&R':node['class_type']},'widgets_values':widgets[key]})
    for node in nodes:
        node['outputs']=[{'name':kind,'type':kind,'slot_index':slot,'links':[v[0] for v in links if v[1]==node['id'] and v[2]==slot]}
                         for slot,kind in enumerate(types[str(node['id'])])]
    return api,{'last_node_id':6,'last_link_id':len(links),'nodes':nodes,'links':links,'groups':[],'config':{},'extra':{},'version':0.4}

def main():
    if BASE.exists():raise ValueError('Fresh round required')
    if sha(SOURCE)!=SOURCE_SHA:raise ValueError('Source changed')
    inputs=BASE/'inputs';inputs.mkdir(parents=True)
    shutil.copyfile(SOURCE,inputs/'full.png')
    image=Image.open(SOURCE).convert('RGB');image.crop(CROP).save(inputs/'head.png')
    mask=Image.new('L',(512,512),0);ImageDraw.Draw(mask).polygon(POLYGON,fill=255)
    mask.save(inputs/'mask-full.png');mask.crop(CROP).save(inputs/'mask-head.png')
    Image.new('RGB',(512,512),COLOR).save(inputs/'color-full.png');Image.new('RGB',(128,128),COLOR).save(inputs/'color-head.png')
    expected=np.array(image).copy();expected[np.asarray(mask)>0]=COLOR;Image.fromarray(expected).save(inputs/'expected-color.png')
    diag=BASE/'diagnostics';diag.mkdir()
    image.crop(CROP).resize((512,512),Image.Resampling.NEAREST).save(diag/'original-head-4x.png')
    overlay=image.convert('RGBA');red=Image.new('RGBA',(512,512),(223,40,65,0));red.putalpha(mask.point(lambda v:80 if v else 0));overlay=Image.alpha_composite(overlay,red)
    overlay.save(diag/'editable-mask-overlay.png');overlay.crop(CROP).resize((512,512),Image.Resampling.NEAREST).save(diag/'editable-head-overlay-4x.png')
    put(inputs/'geometry.json',{'source':{'path':str(SOURCE),'sha256':SOURCE_SHA},'canvas':[512,512],'head_crop_half_open':list(CROP),
        'face_polygon_global':POLYGON,'mask':'Binary L8, white255 selects source; black0 preserves destination. No feathering in this round.',
        'mask_pixels':int((np.asarray(mask)>0).sum()),'head_mask_exact_crop':True,'diagnostic_color':COLOR,
        'resolution_mapping':'Preserve native output. If square and >=128px, uniformly map its whole canvas once with LANCZOS to A512 or B128. No content-dependent alignment/crop/warp/recenter. Record derivative, never native-size success.',
        'comparison_domain':'Both final face windows use this same original128² crop and identical global face mask. A raw full-body drift has no B counterpart outside crop.'})
    prompt=('Use case: precise-object-edit\nInput image 1: EDIT TARGET, not a style-only reference.\n'
        'Primary request: repair only the distorted facial features of the existing white-haired adult male character. '
        'Make the eyes, nose, mouth and chin read coherently within the same head orientation; preserve his approximate age, skin tone, head tilt and expression. '
        'Use natural facial perspective rather than forcing perfect left-right symmetry.\n'
        'Keep the current painted rendering, lighting and facial scale. Keep the hairstyle and hair outline, ears, neck, collar, clothing, pose, limbs, hands, existing props and background unchanged wherever visible. '
        'Do not add makeup, a beard, accessories, text or extra objects. Do not improve other body parts or convert the image to pixel art.\n'
        'Preserve the exact framing of the provided square canvas. Do not zoom, shift the head, add padding, crop, turn it into a new portrait, or extend a head crop into a full body. '
        'Return one edited image with the same square aspect and spatial layout; retain the existing opaque background.')
    for job_id,filename in zip(JOBS,('full.png','head.png')):
        job=BASE/'attempts'/job_id;reference=inputs/filename
        packet={'prompt':prompt,'referenced_image_paths':[str(reference)],'transparent_background':False}
        put(job/'tool-packet.json',packet);(job/'prompt.txt').write_text(prompt+'\n',encoding='utf-8',newline='\n')
        put(job/'inputs.json',{'references':[{'path':str(reference),'sha256':sha(reference),'role':'edit target; full canvas' if filename=='full.png' else 'edit target; native128 head/neck crop'}],
                              'output_path':str(job/'raw.png')})
        script=('// @exec: {"yield_time_ms": 120000, "max_output_tokens": 700}\nconst packet = '+json.dumps(packet,ensure_ascii=False)+';\n'
                'const startedAt = new Date().toISOString(), startedMs = Date.now();\nconst result = await tools.image_gen__imagegen(packet);\n'
                'text({job_id: '+json.dumps(job_id)+', image_calls: 1, started_at_utc: startedAt, ended_at_utc: new Date().toISOString(), '
                'image_tool_elapsed_ms: Date.now()-startedMs, output_hint: result.output_hint, route: "original Luna / imagegen skill / built-in edit", backing_image_model: "UNKNOWN"});\n')
        (job/'direct-call.js').write_text(script,encoding='utf-8',newline='\n')
    graph_specs={
       'CAL-IDENTITY-A':('R004-original.png','R004-mask-full.png',0,0),
       'CAL-IDENTITY-B':('R004-head.png','R004-mask-head.png',CROP[0],CROP[1]),
       'CAL-COLOR-A':('R004-color-full.png','R004-mask-full.png',0,0),
       'CAL-COLOR-B':('R004-color-head.png','R004-mask-head.png',CROP[0],CROP[1]),
       'COMPOSITE-A':('R004-candidate-A.png','R004-mask-full.png',0,0),
       'COMPOSITE-B':('R004-candidate-B.png','R004-mask-head.png',CROP[0],CROP[1])}
    for name,args in graph_specs.items():
        api,ui=workflow(*args,'COMFY-R004-'+name);put(BASE/'comfy'/name/'api.json',api);put(BASE/'comfy'/name/'ui.json',ui)
    put(BASE/'comfy/planned-ids.json',{name:str(uuid.uuid4()) for name in graph_specs})
    hold=ROOT/'sprite-layer-lab/runtime/generation-hold.json';(inputs/'generation-hold-original.json.snapshot').write_bytes(hold.read_bytes())
    put(BASE/'contract.json',{'id':'COMFY-R004-LOCAL-FACE-EDIT','date':'2026-12-17','source_sha256':SOURCE_SHA,
        'source_owner_status':'REJECTED for facial distortion; first source fixed before new calls. Accepted Pixel B not edited or supplied.',
        'hypothesis':'Full-frame editing and head-crop editing may yield different facial repair quality/cost when composited into the same original support.',
        'changed_workflow_factor':'Input window full512 vs native128 head crop, with coupled context and face sampling-density differences; not a pure context causal claim.',
        'fixed':['same literal prompt','same source pixels','same original Luna session / builtin edit route','opaque background requested','same global binary face mask','fixed whole-canvas mapping and composition origins'],
        'budget':{'Luna_image_calls':2,'per_group':1,'automatic_retry':0,'Comfy_model_calls':0,'calibration_graphs':4,'final_composition_graphs':2,'per_Comfy_graph_wall_seconds':30},
        'jobs':JOBS,'order':JOBS,'local_graph_allowlist':['LoadImage','ImageToMask','ImageCompositeMasked','SaveImage'],
        'calibration_gate':'IdentityA/B exact original; diagnostic-color A/B exact independently prepared expected color and each other, nonzero intended face support. All four pass before Luna lease.',
        'opaque_gate':'Candidate mapped alpha must be255 on every editable mask pixel; otherwise preserve native raw, record failure and do not compose that group.',
        'stops':['Hash/hold/role/packet/destination/provenance mismatch or tool/moderation/no-image failure stops remaining Luna jobs; no retries.',
                 'Native non-square/<128 outputs retained as quality outcomes, no content-dependent rescue. No further call for that group.',
                 'No new SDXS calls, API keys, direction expansion, or original/raw replacement.'],
        'checks':['Model native return, mapped derivative and final composition separate.','Compare faces in same original128 window and same display scale.',
                  'Evaluate eyes/nose/mouth/jaw coherently for the existing head angle; hairline/ear/jaw/neck seams; no forced symmetry.',
                  'Final outside-mask0 is compositor protection, not evidence of model precision. Raw A/B outside-mask change denominators differ; B outside original crop UNKNOWN.',
                  'Hands/props/body defects from rejected original remain outside scope. Facial improvement is not overall pixel-art acceptance.'],
        'routing':{'image_generation':'original Luna built-in imagegen edit','role_session':'01a1ec7e-b958-7c41-a61c-63f19eba1669','Comfy':'local CPU core composition only',
                   'API_or_key_access':False,'backing_image_model':'UNKNOWN','seed':'UNKNOWN'},
        'limits':['n1 per group, fixed A-then-B order, no randomized/blind causal inference.','Context and effective face-pixel density are coupled.','Binary-mask seam failure retained; no unreviewed feather repair.'],
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    mapping={'full.png':'R004-original.png','head.png':'R004-head.png','mask-full.png':'R004-mask-full.png','mask-head.png':'R004-mask-head.png',
             'color-full.png':'R004-color-full.png','color-head.png':'R004-color-head.png'}
    for source,name in mapping.items():
        dest=LAB/'runtime/ComfyUI/input'/name
        if dest.exists():raise ValueError('Runtime input already exists')
        with dest.open('xb') as stream:stream.write((inputs/source).read_bytes())
    put(BASE/'runtime-inputs.json',{name:{'source':str(inputs/source),'sha256':sha(inputs/source)} for source,name in mapping.items()})
    (BASE/'WORKFLOW.md').write_text('''# R004｜局部修臉對照

1. 固定被退回的R003 A01；原圖和接受B不改。保存原圖、原生頭頸crop、同一全域二值臉mask及座標。
2. 以原圖自合成和已知診斷色走A/B相同路徑；先驗往返、mask方向、位置與B原點，未通過不產圖。
3. 原Astra審核具名封包；通過後由原Luna各一次，只有edit target的輸入窗口不同，prompt逐字相同，不用API。
4. 原圖回傳原樣留存，依預定整張畫布解析度映射產生衍生圖；不以移動／扭拉五官補算合格。合成後另查遮罩外0差與臉部／交界品質。
5. 保存原生、映射、composite、局部等倍率比較、用時／失敗／AI與作者判斷。有實測新發現才續U002，不回寫U001或舊case。

目前僅輸入準備，尚未執行校準、合成或Luna呼叫。
''',encoding='utf-8',newline='\n')
    print(json.dumps({'round':'R004','head_crop':CROP,'mask_pixels':int((np.asarray(mask)>0).sum()),'Luna_jobs':2,'model_calls':0,'Comfy_submissions':0}))

if __name__=='__main__':main()
