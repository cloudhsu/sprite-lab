"""Retain actual local patch as third layer; publish V004 in the same viewer."""
from pathlib import Path
from datetime import datetime,timezone
import copy,hashlib,json
import numpy as np
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
url=lambda p:'../'+p.relative_to(project).as_posix()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:
        if isinstance(v,str):f.write(v)
        else:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
raw=root/'attempts/R005-NW-F05-BODY-A02/raw.png'
original=root/'attempts/R005-NW-F05-BODY-A01/raw.png'
assert Image.open(raw).size==(1254,1254)
response=json.loads((raw.parent/'response.txt').read_text(encoding='utf-8'))
assert sha(raw)==sha(Path(response['raw_source']))
out=root/'composites/R005-V004';out.mkdir(parents=True,exist_ok=False)
layers=root/'frame-layers/R005-V004/F05';layers.mkdir(parents=True,exist_ok=False)
preview=root/'previews/R005-V004';preview.mkdir(parents=True,exist_ok=False)
cell=1536;offset=(141,251);roi=(510,798,620,907)
def clean(p):
    a=np.array(Image.open(p).convert('RGBA'));a[:,:,3]=np.where(a[:,:,3]>=8,a[:,:,3],0)
    return Image.fromarray(a)
before=clean(original);after=clean(raw)
mask=Image.new('L',(1254,1254),0);ImageDraw.Draw(mask).rectangle((roi[0],roi[1],roi[2]-1,roi[3]-1),fill=255)
mp=layers/'source-left-repair-mask.png';mask.save(mp)
base=before.copy();base.putalpha(Image.fromarray(np.where(np.array(mask)>0,0,np.array(before.getchannel('A'))).astype('uint8')))
patch=after.copy();patch.putalpha(Image.fromarray(np.where(np.array(mask)>0,np.array(after.getchannel('A')),0).astype('uint8')))
rebuilt_body=base.copy();rebuilt_body.alpha_composite(patch)
same=np.array(mask)==0
assert np.array_equal(np.array(rebuilt_body)[same],np.array(before)[same])
arm_path=root/'frame-layers/R005-V003/F05/01-ARM.png'
final=Image.open(arm_path).convert('RGBA');layer_rows=[]
for name,label,source,position in [('01-ARM','保留原完整持劍右臂／劍',Image.open(arm_path).convert('RGBA'),None),
    ('02-BODY-OUTSIDE-REPAIR','原BODY／只挖除左手修補區',base,offset),
    ('03-LEFT-REPAIR','重畫左腕與半開左手／局部',patch,offset)]:
    canvas=source if position is None else Image.new('RGBA',(cell,cell),(0,0,0,0))
    if position is not None:canvas.alpha_composite(source,position)
    p=layers/(name+'.png');canvas.save(p);ap=layers/(name+'-alpha.png');canvas.getchannel('A').save(ap)
    layer_rows.append({'id':name,'label':label,'image':url(p),'alpha':url(ap),'sha256':sha(p)})
    if name!='01-ARM':final.alpha_composite(canvas)
fp=out/'NW-F05.png';final.save(fp)
rebuild=Image.new('RGBA',(cell,cell),(0,0,0,0))
for layer in layer_rows:rebuild.alpha_composite(Image.open(project/'viewer'/layer['image']).convert('RGBA'))
assert np.array_equal(np.array(final),np.array(rebuild))
old_final=Image.open(root/'composites/R005-V003/NW-F05.png').convert('RGBA')
diff=np.any(np.array(final)!=np.array(old_final),axis=2)
permitted=np.zeros((cell,cell),dtype=bool);permitted[roi[1]+offset[1]:roi[3]+offset[1],roi[0]+offset[0]:roi[2]+offset[0]]=True
assert not np.any(diff & ~permitted)
for name,image in [('left-before',before),('left-after',rebuilt_body)]:
    image.crop((445,710,635,925)).resize((570,645),Image.Resampling.NEAREST).save(preview/(name+'.png'))
body_path=layers/'repaired-complete-BODY.png';rebuilt_body.save(body_path)
review='''# F05空左手與腕姿局部修正審查

審查者：沿用Astra｜2026-11-18｜使用者接受：PENDING

## Astra原文

R005 F05 BODY A02 修正原圖可獨立支持 LEFT，中等信心。畫面左側的短拇指從手背側輪廓分出，與右側較長食指間露出明顯的深色虎口空隙；其餘指末端往內微勾。腕口→掌背延續護臂右下斜向，彎曲主要在指關節，A01 拳端原有的緊折讀感改善。手指有重疊，無法逐一驗每根指節。原圖約肘 [483,749] ±12、護臂腕口中心 [549,823] ±5、手掌主體 [569,850] ±7。這是局部候選，使用者尚未驗收。

## 根代理組合限制

只採新raw的ROI [510,798,620,907)，原BODY其餘像素與完整持劍右臂不變。保留二張raw、ROI遮罩、三個實際輸出圖層、配方與前後局部。程式驗證ROI之外最終RGBA逐像素相等。來源整體姿勢/尺度舊FAIL仍有效，F03原有左護臂/劍軸問題未解；本版不是完整8格成果。
'''
review_path=root/'reviews/ASTRA-owner-repair-A02.md';put(review_path,review)
recipe={'version':'R005-V004','frame':'F05','status':'LOCAL_REPAIR_CANDIDATE_NOT_OWNER_ACCEPTED',
        'source_original_body':{'path':url(original),'sha256':sha(original)},
        'source_edit_raw':{'path':url(raw),'sha256':sha(raw)},
        'source_roi_xyxy_exclusive':list(roi),'source_roi_mask':url(mp),'source_mask_sha256':sha(mp),
        'alpha_policy':'Only alpha<8 removed in derived source; all raw pixels retained.',
        'layers':layer_rows,'world_to_cell':list(offset),'cell':[cell,cell],
        'original_right_arm_unchanged':True,'outside_roi_final_RGBA_unchanged':True,
        'recomposition_pixels_equal':True,'changed_pixels':int(diff.sum()),'final_sha256':sha(fp),
        'review':url(review_path),'owner_feedback':url(root/'reviews/OWNER-F05-FREE-HAND-001.md')}
rp=out/'NW-F05.json';put(rp,recipe)
catalog_path=project/'viewer/catalog.json';prior=catalog_path.read_bytes()
put(root/'history/catalog'/('before-V004-'+hashlib.sha256(prior).hexdigest()+'.json'),json.loads(prior))
catalog=json.loads(prior);version=copy.deepcopy(next(v for v in catalog['versions'] if v['id']=='R005-V003'))
version.update({'id':'R005-V004','label':'R005-V004 · F05空左手／自然腕姿局部修正',
                'note':'F05只修空左腕手；新手有LEFT支持，使用者未驗收。保留全圖層與前後比較；整體姿勢/尺度與F03問題仍在。',
                'record':url(root/'OWNER_REPAIR_WORKFLOW.md'),'owner_acceptance':'PENDING'})
direction=version['directions']['NW'];direction['note']=version['note']
f=direction['frames'][1];assert f['id']=='F05'
f.update({'image':url(fp),'composition_record':url(rp),'layers':layer_rows,
          'verdict':'空左手／腕姿修正候選，待使用者複核',
          'note':'Astra LEFT_SUPPORTED，中信心；腕掌轉折改善。其餘像素保留，舊姿勢/尺度FAIL仍有效。'})
f.pop('owner_review',None)
f['sources'] += [{'label':'本次BODY編輯raw','path':url(raw)},{'label':'本次實際提示詞','path':url(raw.parent/'prompt.txt')},
                 {'label':'本次修正流程與評估MD','path':url(root/'OWNER_REPAIR_WORKFLOW.md')},
                 {'label':'左手複核原文','path':url(review_path)}]
f['diagnostics']=[{'id':'left-before','label':'空左手修正前／腕臂放大','image':url(preview/'left-before.png')},
                  {'id':'left-after','label':'空左手修正後／腕臂放大','image':url(preview/'left-after.png')},
                  {'id':'before-repair','label':'原F05合成／使用者否決','image':url(root/'composites/R005-V003/NW-F05.png')},
                  {'id':'repaired-body','label':'完整BODY／左手局部已修','image':url(body_path)}]+f['diagnostics']
# Old unoccluded image remains explicitly historical to avoid implying repaired BODY.
for d in f['diagnostics']:
    if d['id']=='unoccluded':d['label']='修正前完整手劍／半透明身體（歷史）'
contact=Image.new('RGBA',(1000,540),'#eef2ef')
for i,frame in enumerate(direction['frames']):
    im=Image.open(project/'viewer'/frame['image']).convert('RGBA');im.thumbnail((500,500));contact.alpha_composite(im,(i*500,0))
contact_path=preview/'NW-contact.png';contact.convert('RGB').save(contact_path);direction['contact_sheet']=url(contact_path)
put(out/'index.json',version)
catalog['versions'].append(version);catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
workflow=f'''# R005 F05：使用者發現後的左手與腕姿修正

文件ID：DOC-R005-OWNER-REPAIR｜版本：1｜日期：2026-11-18｜狀態：局部修正候選／未接受

| 步驟 | 輸入與操作 | 實際結果與不足 |
| --- | --- | --- |
| 1 問題綁定 | 精確URL→V003/NW/F05→BODY-A01 | 使用者審1張，補出錯空手/腕臂自然性2項；舊檢查漏掉 |
| 2 參考選擇 | 獨立複查A04左手，裁切LEFT-only參考 | 左手有支持，中信心；放鬆手參考不能直接證明其他腕姿 |
| 3 局部編輯 | 原BODY為target，改半開左手／腕中立，額外1call | raw返回1254RGBA；呼叫成功不等於品質接受 |
| 4 保存與組合 | 新raw只採ROI {roi}；原BODY區外+原右臂+局部修補層 | 最終共3層；區外RGBA逐像素不變；可重組 |
| 5 獨立複核 | 看拇指根、虎口、掌背、肘腕掌連續 | Astra LEFT_SUPPORTED、中信心，腕姿改善；重疊指節仍有未驗部分 |
| 6 檢視與限制 | 統一網頁V004前後放大與原圖 | 不是完整8格，舊F05尺度/姿勢及F03護臂/劍軸問題仍在；待使用者複核 |

[原始人工回饋](reviews/OWNER-F05-FREE-HAND-001.md) · [事前修正契約](contracts/owner-left-hand-repair-v1.json) · [實際提示詞](attempts/R005-NW-F05-BODY-A02/prompt.txt) · [原始回圖](attempts/R005-NW-F05-BODY-A02/raw.png) · [審查原文](reviews/ASTRA-owner-repair-A02.md) · [三層配方](composites/R005-V004/NW-F05.json)

改善歸因僅能說明本次「LEFT-only參考＋半開手／腕中立提示＋局部編輯」組合後的觀察，不能分別證明某一句提示詞的效果。簡化3D沒有手指與腕掌關節，仍無人體工學保證。此額外呼叫由新人工回饋觸發，不混入R006匹配A/B投入。
'''
put(root/'OWNER_REPAIR_WORKFLOW.md',workflow)
with (root/'workflow-events.jsonl').open('a',encoding='utf-8') as f:
    f.write(json.dumps({'timestamp_utc':datetime.now(timezone.utc).isoformat(),'step':'S07',
      'status':'OWNER_LOCAL_REPAIR_CANDIDATE_PUBLISHED','version':'R005-V004','frame':'F05',
      'human_acceptance':'PENDING','left_hand':'LEFT_SUPPORTED_MEDIUM','outside_roi_unchanged':True},ensure_ascii=False)+'\n')
print(json.dumps({'version':'R005-V004','layers':3,'outside_roi_unchanged':True,'recomposition':'PASS_PIXELS','owner_acceptance':'PENDING'}))
