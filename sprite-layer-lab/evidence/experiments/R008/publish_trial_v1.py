"""Publish the actual new image as a diagnostic, retaining raw layout failure.

One post-hoc uniform scale+translation calibrates BODY framing; no reflection,
rotation, per-joint changes or concealed source pass is claimed.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();url=lambda p:'../'+p.relative_to(project).as_posix()
def put(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def clean(p):
 a=np.array(Image.open(p).convert('RGBA'));a[:,:,3]=np.where(a[:,:,3]>=8,a[:,:,3],0);return Image.fromarray(a)
raw=root/'attempts/R008-NW-F05-BODY-A01/raw.png';response=json.loads((raw.parent/'response.txt').read_text(encoding='utf-8'))
assert sha(raw)==sha(Path(response['raw_source'])) and Image.open(raw).size==(1254,1254)
# Root actual-image graphic estimates, not expected coordinates disguised as observations.
observed={'head_center':[532,327],'Lsole_proxy':[345,1029],'Rsole_proxy':[791,1112],'Rshoulder_cap_attachment_proxy':[642,442]}
put(root/'observations/root-framing-A01.json',{'observer':'root','source_image_sha256':sha(raw),'points':observed,
 'approx_error_px':15,'expected_pose_seen':True,'scope':'Manual graphic framing/armor attachment estimates only;not anatomical joints or independent blind observation.'})
gm=json.loads((root.parent/'R006/contracts/guide-map.json').read_text(encoding='utf-8'))['F05']['points']
names=['head_center','Lsole_proxy','Rsole_proxy'];X=np.array([observed[n] for n in names],float);Y=np.array([gm['head'],gm['Lplant'],gm['Rplant']],float)
cx=X.mean(0);cy=Y.mean(0);scale=float(np.sum((X-cx)*(Y-cy))/np.sum((X-cx)**2));translation=cy-scale*cx
assert 0<scale<1
source=clean(raw);body=source.convert('RGBa').transform((1254,1254),Image.Transform.AFFINE,(1/scale,0,-translation[0]/scale,0,1/scale,-translation[1]/scale),Image.Resampling.BICUBIC).convert('RGBA')
out=root/'composites/R008-V001';out.mkdir(parents=True,exist_ok=False);layers=root/'frame-layers/R008-V001/F05';layers.mkdir(parents=True,exist_ok=False);preview=root/'previews/R008-V001';preview.mkdir(parents=True,exist_ok=False)
body.save(layers/'02-BODY.png');body.getchannel('A').save(layers/'02-BODY-alpha.png');body.save(preview/'registered-BODY.png')
armraw=root.parent/'R006/attempts/R006-A-NW-F05-RIGHT-ARM-A01/raw.png';raw_cases={}
for p in (root.parent/'R006/observations/raw').glob('*.json'):
 d=json.loads(p.read_text(encoding='utf-8'))
 for c in d.get('cases',[d]):
  if c.get('case_id'):raw_cases[c['case_id']]=c
armcase=raw_cases['R006-A-NW-F05-RIGHT-ARM-A01'];armS=np.array(armcase['points']['Rshoulder_proxy']['xy'])
shift=np.rint(scale*np.array(observed['Rshoulder_cap_attachment_proxy'])+translation-armS).astype(int)
arm=Image.new('RGBA',(1254,1254),(0,0,0,0));arm.alpha_composite(clean(armraw),tuple(shift));arm.save(layers/'01-RIGHT-ARM.png');arm.getchannel('A').save(layers/'01-RIGHT-ARM-alpha.png')
final=arm.copy();final.alpha_composite(body);fp=out/'NW-F05.png';final.save(fp)
order=[{'id':'01-RIGHT-ARM','label':'保留的完整持劍右臂／劍（先）','image':url(layers/'01-RIGHT-ARM.png'),'alpha':url(layers/'01-RIGHT-ARM-alpha.png'),'sha256':sha(layers/'01-RIGHT-ARM.png')},
       {'id':'02-BODY','label':'本次新BODY／新空左臂（後）','image':url(layers/'02-BODY.png'),'alpha':url(layers/'02-BODY-alpha.png'),'sha256':sha(layers/'02-BODY.png')}]
rebuilt=Image.new('RGBA',(1254,1254),(0,0,0,0))
for layer in order:rebuilt.alpha_composite(Image.open(project/'viewer'/layer['image']).convert('RGBA'))
assert np.array_equal(np.array(rebuilt),np.array(final))
ghost=body.copy();ghost.putalpha(ghost.getchannel('A').point(lambda a:round(a*.22)));ghost.alpha_composite(arm);ghost.save(preview/'unoccluded.png')
for label,box in [('left-hand-raw',(245,540,435,710)),('left-arm-raw',(245,475,585,725))]:source.crop(box).resize((box[2]-box[0],box[3]-box[1])).save(preview/(label+'.png'))
calibration={'status':'POST_HOC_GLOBAL_FRAMING_CALIBRATION','raw_layout_status':'FAIL_MODEL_RESCALED_BODY',
 'source_image_sha256':sha(raw),'fit_names':names,'source_graphic_points':X.tolist(),'expected_graphic_points':Y.tolist(),
 'uniform_scale':scale,'translation':translation.tolist(),'fitted_residuals_px':np.linalg.norm(scale*X+translation-Y,axis=1).tolist(),
 'fit_scope':'Singleuniformscale+translation ofwholeBODY only. No rotation,reflection,per-bone resizing. Bodyarm/palm directions unchanged.',
 'source_observation':'observations/root-framing-A01.json','post_hoc_not_preregistered_prompt_success':True,
 'normalization_does_not_clear_hand_style_or_anatomy_gate':True}
put(root/'contracts/global-framing-calibration-v1.json',calibration)
recipe={'version':'R008-V001','frame':'F05','status':'MODEL_TRIAL_NOT_REVIEW_CANDIDATE','layers':order,'cell':[1254,1254],
 'BODY_raw':url(raw),'BODY_raw_sha256':sha(raw),'BODY_global_calibration':calibration,
 'RIGHT_raw':url(armraw),'RIGHT_raw_sha256':sha(armraw),'RIGHT_translation':shift.tolist(),
 'RIGHT_source_weapon_axis_status':'REVIEW_RETAINED','alpha_policy':'alpha<8 removed only in derivatives;raw unchanged',
 'recomposition_pixels_equal':True,'final_sha256':sha(fp)}
rp=out/'NW-F05.json';put(rp,recipe)
guide=root/'guide-variants/V02/guides'
frame={'id':'F05','phase':'弓步主斬／新空左臂單格試產','duration_ms':160,'image':url(fp),'composition_record':url(rp),'layers':order,
 'verdict':'試產圖／手形有LEFT支持，畫風與原圖比例未通過',
 'note':'Astra支持LEFT、未見腕翻面；手仍有矩形掌與環狀指節。原圖放大違反布局，整個BODY後見等比校準。保留RIGHT劍軸REVIEW。',
 'scene_mesh':url(root/'guide-variants/V02/model/F05-mesh.json'),
 'diagnostics':[{'id':'raw-body','label':'真實AI BODY原圖／未校準','image':url(raw)},
   {'id':'left-hand','label':'原生空左手局部／未改手形','image':url(preview/'left-hand-raw.png')},
   {'id':'left-arm','label':'原生完整左臂局部','image':url(preview/'left-arm-raw.png')},
   {'id':'guide','label':'新掌指3D色塊導引','image':url(guide/'F05-BODY-target.png')},
   {'id':'hand-views','label':'同一左手掌背與指序多視角','image':url(guide/'LEFT-hand-multiview.png')},
   {'id':'arm-views','label':'同一左臂整鏈多視角','image':url(guide/'LEFT-arm-multiview.png')},
   {'id':'unoccluded','label':'完整持劍右臂／半透明BODY','image':url(preview/'unoccluded.png')}],
 'sources':[{'label':'本次實際提示詞','path':url(raw.parent/'prompt.txt')},{'label':'本次實際呼叫回應','path':url(raw.parent/'response.txt')},
  {'label':'新左臂導引審查','path':url(root/'reviews/ASTRA-guide-V02.md')},{'label':'原圖手別與畫風審查','path':url(root/'observations/raw/R008-NW-F05-BODY-A01-ASTRA.md')},
  {'label':'全BODY校準規則／原圖FAIL保留','path':url(root/'contracts/global-framing-calibration-v1.json')},{'label':'逐步流程MD','path':url(root/'WORKFLOW.md')} ]}
entry={'id':'R008-V001','label':'R008-V001 · 真實新圖／左臂掌指導引試產','artifact_kind':'MODEL_ART_DIAGNOSTIC','status':'MODEL_TRIAL',
 'review_ready':False,'publication_purpose':'MODEL_TRIAL_DIAGNOSTIC_ARCHIVE','method_version':'0.13 + articulated-hand trial',
 'record':url(root/'WORKFLOW.md'),'scene_camera':url(root.parent/'R004/variants/V05/projection/camera.json'),
 'models':{'orchestrator':'gpt-6-luna（請求值）','tool':'image_gen__imagegen','image_model':None,'note':'本輪1次真實BODY回圖；底層影像模型未公開。'},
 'owner_acceptance':'NOT_REQUESTED_NOT_CANDIDATE','directions':{'NW':{'status':'MODEL_TRIAL','frames':[frame],'playback_allowed':False,
 'sequence_label':'單格F05試產／停用播放','note':'這次有真實回圖。LEFT有像素支持，腕口未見翻轉；畫風機械感及原圖布局FAIL仍保留，非可驗收候選。'}}}
put(out/'index.json',entry)
catalog_path=project/'viewer/catalog.json';old=catalog_path.read_bytes();put(root/'history/catalog'/('before-R008-'+hashlib.sha256(old).hexdigest()+'.json'),json.loads(old));cat=json.loads(old)
assert not any(v['id']=='R008-V001' for v in cat['versions']);cat['versions'].append(entry);catalog_path.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (root/'workflow-events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'timestamp_utc':datetime.now(timezone.utc).isoformat(),'step':'S07','status':'ACTUAL_MODEL_TRIAL_PUBLISHED','version':'R008-V001','review_ready':False,'raw_layout_status':'FAIL'},ensure_ascii=False)+'\n')
print(json.dumps({'version':'R008-V001','BODY_uniform_scale':scale,'BODY_translation':translation.tolist(),'RIGHT_translation':shift.tolist(),'final_image':str(fp),'ready':False}))
