"""Composite the real local style edit; keep all other pixels and the pose."""
from pathlib import Path
from datetime import datetime,timezone
import copy,hashlib,json,math,shutil
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parent;project=root.parents[2];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();url=lambda p:'../'+p.relative_to(project).as_posix()
def put(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def clean(p):
 a=np.array(Image.open(p).convert('RGBA'));a[:,:,3]=np.where(a[:,:,3]>=8,a[:,:,3],0);return Image.fromarray(a)
style=root/'attempts/R008-NW-F05-LEFT-HAND-STYLE-A02/raw.png';bodyraw=root/'attempts/R008-NW-F05-BODY-A01/raw.png'
response=json.loads((style.parent/'response.txt').read_text(encoding='utf-8'));assert sha(style)==sha(Path(response['raw_source']))
assert Image.open(style).size==(1254,1254)
inputs=json.loads((style.parent/'inputs.json').read_text(encoding='utf-8'));cropbox=inputs['source_crop_xyxy'];roi=inputs['source_replacement_roi_xyxy']
original=clean(bodyraw);local=clean(style).resize((224,224),Image.Resampling.LANCZOS)
sub=(roi[0]-cropbox[0],roi[1]-cropbox[1],roi[2]-cropbox[0],roi[3]-cropbox[1])
repaired=original.copy();repaired.paste(local.crop(sub),(roi[0],roi[1]))
mask=np.zeros((1254,1254),bool);mask[roi[1]:roi[3],roi[0]:roi[2]]=True
assert np.array_equal(np.array(original)[~mask],np.array(repaired)[~mask])
cal=json.loads((root/'contracts/global-framing-calibration-v1.json').read_text(encoding='utf-8'));s=cal['uniform_scale'];tx,ty=cal['translation']
body=repaired.convert('RGBa').transform((1254,1254),Image.Transform.AFFINE,(1/s,0,-tx/s,0,1/s,-ty/s),Image.Resampling.BICUBIC).convert('RGBA')
prior=Image.open(root/'frame-layers/R008-V001/F05/02-BODY.png').convert('RGBA')
diff=np.any(np.array(body)!=np.array(prior),axis=2)
screenroi=(math.floor(roi[0]*s+tx)-3,math.floor(roi[1]*s+ty)-3,math.ceil(roi[2]*s+tx)+3,math.ceil(roi[3]*s+ty)+3)
screenmask=np.zeros((1254,1254),bool);screenmask[screenroi[1]:screenroi[3],screenroi[0]:screenroi[2]]=True
assert not np.any(diff & ~screenmask)
out=root/'composites/R008-V002';out.mkdir(parents=True,exist_ok=False);layers=root/'frame-layers/R008-V002/F05';layers.mkdir(parents=True,exist_ok=False);preview=root/'previews/R008-V002';preview.mkdir(parents=True,exist_ok=False)
repaired.save(preview/'repaired-BODY-source-composite.png');body.save(preview/'registered-BODY.png');local.save(preview/'style-output-in-original-crop-scale.png')
Image.fromarray((mask*255).astype('uint8')).save(layers/'source-hand-replacement-mask.png');Image.fromarray((screenmask*255).astype('uint8')).save(layers/'registered-hand-replacement-mask.png')
base=np.array(prior);base[:,:,3]=np.where(screenmask,0,base[:,:,3]);patch=np.array(body);patch[:,:,3]=np.where(screenmask,patch[:,:,3],0)
arm=Image.open(root/'frame-layers/R008-V001/F05/01-RIGHT-ARM.png').convert('RGBA')
images=[('01-RIGHT-ARM','保留原完整持劍右臂／劍',arm),('02-BODY-OUTSIDE-HAND','保留BODY／挖除手部風格區',Image.fromarray(base)),('03-LEFT-HAND-STYLE','新AI左手皮膚／局部風格修補',Image.fromarray(patch))]
final=Image.new('RGBA',(1254,1254),(0,0,0,0));rows=[]
for name,label,im in images:
 p=layers/(name+'.png');im.save(p);ap=layers/(name+'-alpha.png');im.getchannel('A').save(ap);final.alpha_composite(im)
 rows.append({'id':name,'label':label,'image':url(p),'alpha':url(ap),'sha256':sha(p)})
expected=arm.copy();expected.alpha_composite(body);assert np.array_equal(np.array(final),np.array(expected))
fp=out/'NW-F05.png';final.save(fp)
for label,box in [('left-hand-before',(245,540,435,710)),('left-hand-after',(245,540,435,710)),('left-arm-after',(245,475,585,725))]:
 (original if label=='left-hand-before' else repaired).crop(box).save(preview/(label+'.png'))
recipe={'version':'R008-V002','frame':'F05','status':'STYLE_MODEL_TRIAL_NOT_FINAL_CANDIDATE',
 'BODY_A01_raw':url(bodyraw),'BODY_A01_sha256':sha(bodyraw),'style_A02_raw':url(style),'style_A02_sha256':sha(style),
 'style_input_source_crop_xyxy':cropbox,'style_input_enlargement':1254/224,'adopted_source_roi_xyxy':roi,
 'BODY_source_outside_roi_unchanged':True,'source_then_registered_not_per_bone_fit':True,'BODY_global_calibration':cal,
 'registered_patch_roi_xyxy_with_filter_support':screenroi,'registered_BODY_changed_pixels':int(diff.sum()),
 'RIGHT_layer_unchanged':sha(layers/'01-RIGHT-ARM.png')==sha(root/'frame-layers/R008-V001/F05/01-RIGHT-ARM.png'),
 'layers':rows,'recomposition_pixels_equal':True,'final_sha256':sha(fp),'review_ready':False,
 'unresolved_prior_issue':'RetainedRIGHT source blade/hiltaxis REVIEW; rawBODY layout FAIL unchanged.'}
rp=out/'NW-F05.json';put(rp,recipe)
prior_entry=json.loads((root/'composites/R008-V001/index.json').read_text(encoding='utf-8'));entry=copy.deepcopy(prior_entry)
entry['id']='R008-V002';entry['label']='R008-V002 · 新左手局部畫風修補／實際三層合成';entry['models']['note']='本輪2次真實回圖：BODY＋手部局部風格；底層影像模型未公開。'
direction=entry['directions']['NW'];direction['note']='真實新圖，保留V001與兩次raw。只修空左手皮膚與輪廓，區外及持劍右臂不變；仍為單格試產，非完整8格候選。'
frame=direction['frames'][0];frame.update({'image':url(fp),'composition_record':url(rp),'layers':rows,
 'verdict':'實際新圖／局部畫風修補試產，仍未驗收','note':'新手部raw需完成像素複查；原BODY比例FAIL與保留RIGHT劍軸REVIEW另列。'})
frame['diagnostics']=[{'id':'left-hand','label':'本次空左手／修補後原生局部','image':url(preview/'left-hand-after.png')},
 {'id':'left-before','label':'前次空左手／環狀指節','image':url(preview/'left-hand-before.png')},
 {'id':'style-raw','label':'本次局部風格編輯真實raw','image':url(style)},
 {'id':'before-style','label':'V001合成／未修畫風','image':url(root/'composites/R008-V001/NW-F05.png')}]+[d for d in frame['diagnostics'] if d['id'] not in ['left-hand','left-arm','unoccluded']]
frame['sources'] += [{'label':'本次手部風格實際prompt','path':url(style.parent/'prompt.txt')},{'label':'本次手部原始回應','path':url(style.parent/'response.txt')},
 {'label':'原生手部裁圖與映射','path':url(style.parent/'inputs.json')},{'label':'局部試產審查依據','path':url(root/'reviews/STYLE-trial-approval-message.md')}]
put(out/'index.json',entry)
catpath=project/'viewer/catalog.json';before=catpath.read_bytes();put(root/'history/catalog'/('before-R008-V002-'+hashlib.sha256(before).hexdigest()+'.json'),json.loads(before));cat=json.loads(before)
assert not any(v['id']=='R008-V002' for v in cat['versions']);cat['versions'].append(entry);catpath.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'version':'R008-V002','layers':3,'outside_hand_roi_unchanged':True,'RIGHT_unchanged':recipe['RIGHT_layer_unchanged'],'recomposition':'PASS_PIXELS_ONLY','ready':False}))
