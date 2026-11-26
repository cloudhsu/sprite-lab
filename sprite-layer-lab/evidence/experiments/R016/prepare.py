"""Owner correction: independent pauldron above proximal sleeve, retained sources."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys,copy,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from scipy.ndimage import label,binary_dilation
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path[:0]=[str(p/'tools'),str(r.parent/'R004')]
from export_locked_frame import compose_locked
from pose3d_renderer import render_triangles,camera_project
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rel=lambda f:f.relative_to(p).as_posix()
def put(f,v):
 if f.exists() and len(sys.argv)>1:return
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:out.write(v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,indent=2)+'\n')
directions=sys.argv[1:] or ['S','SE','N','NE','E','NW'];cam=read(r.parent/'R015/model/camera.json');identity=(r.parent/'R015/contracts/identity.txt').read_text(encoding='utf-8').strip();font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',17)
put(r/'feedback.json',{'user_original':['手臂跟肩膀接不起來,然後除了W/SW兩個方向,揮劍手臂被遮住,其他應該額外多產生一個肩甲的貼圖在貼上去,看起來會比較貼合','而不是讓手臂蓋掉肩甲'],'before_version':'R015-V001','scope':'S/SE/N/NE/E/NW all8;W/SWretainedbyteidentical','owner_finding':'shoulderjoinfailureandwrongproximalpaintorder','agent_prior_review_insufficient':True,'owner_acceptance_of_new':'NOT_REVIEWED','recorded_at_utc':datetime.now(timezone.utc).isoformat()})
put(r/'contracts/production-v1.json',{'status':'FROZEN_TRIAL','action':'atk01','directions':directions,'frame_ids':[f'F{i:02}' for i in range(1,9)],'new_unique_source_phases':[f'F{i:02}' for i in range(1,8)],'unchanged_directions':['W','SW'],'baseline':'R015-V001','canvas':[1254,1254],'pivot':[627.,959.7679596858778],'duration_ms':[90,90,140,65,65,95,110,90],'method_used':'0.16','recipe':'R016-independent-metal-cap-and-socket-v1','initial_image_calls':6,'maximum_image_calls':12,'max_failed_repairs_same_defect':2,'model_orchestrator':'gpt-6-luna','backing_image_model':None,'layer_order':'RIGHTback / BODY-with-old-cap-cleanup / SOCKET / RIGHTfront / NEW_PAULDRON (respect actual hair/face/distal-arm occlusion)','old_cap_policy':'newmetaloverlapcovered;insidebodyshoulderclothreplacedbysocket;outsideactualhumanoutlineclear;no blanketnavyrect','work_grid':[4,2],'work_cell':[384,512],'native_work_crop_size':[96,128],'crop_origin':'predeclaredperphasefrom3Dshoulder,notalphaBBox;allscale4x;finalcanvas/pivotfixed','F08':'copyF01','W_SW':'copyR015exactpixels','owner_acceptance':'NOT_REVIEWED'})
put(r/'00_README.md','# R016 獨立肩甲接合修正\n\n文件ID：DOC-R016-ENTRY｜版本1｜日期2026-11-20｜維護root｜審查同一Astra｜狀態IN_PROGRESS｜使用者接受NOT_REVIEWED。\n\n依使用者回饋改用肩甲獨立前景層，處理舊甲與袖根。W/SW保留，R015-C001不改。\n\n[流程](WORKFLOW.md) · [契約](contracts/production-v1.json) · [原始回饋](feedback.json)\n')
put(r/'WORKFLOW.md','''# R016 逐步流程

文件ID：DOC-R016-WORKFLOW｜版本1｜日期2026-11-20｜維護root｜狀態IN_PROGRESS｜美術接受使用者。

```mermaid
flowchart LR
 a["1｜綁使用者漏檢與舊版hash"]
 b["2｜分出實際BODY/完整RIGHT與舊甲"]
 c["3｜同格裁窗+3D新甲導引"]
 d["4｜S/SE先試獨立甲與袖座"]
 e["5｜清舊甲、BODY/袖座/右臂/新甲"]
 f["6｜看單肩峰、接合、放大與連播"]
 g["7｜其餘4向與W/SW保留"]
 h["8｜同一網頁、統計、封存"]
 a --> b
 b --> c
 c --> d
 d --> e
 e --> f
 f --> g
 g --> h
```

本輪更正R015把灰甲留BODY並以袖根mask補接的不足；使用者明確要求額外肩甲貼圖蓋在近端袖根上。新來源先保留完整組件，再拆出navy袖座與gray甲面：袖座在近端手臂下，肩甲在袖根上；髮/臉與真正穿過前景的遠端肢體另保護。原身體、手臂、劍和腳不逐骨縮放。裁窗由3D肩點預先定義96×128native，各格4倍到384×512，回到固定1254畫布不依圖bbox重置角色。

舊甲逐區分類：被新甲覆蓋、應回衣料、應透明，不能把舊肩峰全塗navy。正式RGB只用AI來源，3D只作導引/座標；前後原圖、來源、mask、位移與失敗都保留。機器檢查與AI評估不代替使用者接受。先看S/SE高舉與下揮，再展其餘4向。\n''')
receipt=[]
for file in [p/'METHOD.md',p/'ART_BRIEF.md',p/'GOVERNANCE.md',p/'actors.json',p/'tools/invoke_luna.py',p/'tools/export_locked_frame.py',Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\SKILL.md'),Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-art-pipeline\SKILL.md')]:receipt.append({'path':str(file),'sha256':sha(file)})
put(r/'contracts/source-receipt.json',receipt)
yy,xx=np.mgrid[:512,:512]
for d in directions:
 target=Image.new('RGBA',(1536,1024));context=Image.new('RGBA',(1536,1024));plateview=Image.new('RGBA',(1536,1024));rows=[]
 for i in range(7):
  key=f'F{i+1:02}';base=r.parent/f'R015/composites/R015-V001/{d}-{key}.png';recipe=read(base.with_suffix('.json'));parts=read(r.parent/f'R015/model/shared/{key}-mesh.json')['parts'];ids={m['name']:m['id'] for m in parts};meta=(read(r.parent/f'R015/guides/{d}/{key}/landmarks.json') if d!='NW' else None)
  if meta:shoulder=np.array(meta['projected_joints']['Rshoulder']);head=np.array(meta['projected_joints']['head'])
  else:
   j=read(r.parent/f'R014/model/{key}-landmarks.json')['joints']
   if key=='F06':j=read(r.parent/'R014/model/F05-landmarks.json')['joints']
   shoulder=camera_project([j['Rshoulder']],135,30)[0,:2]*cam['scale_px_per_unit']+cam['origin'];head=camera_project([j['head']],135,30)[0,:2]*cam['scale_px_per_unit']+cam['origin']
  x0=int(round(shoulder[0]-48));y0=int(round(shoulder[1]-50));crop=[x0,y0,x0+96,y0+128];folder=r/f'inputs/{d}/{key}';folder.mkdir(parents=True,exist_ok=True)
  armids={'RIGHT-back','RIGHT-front','RIGHT-ARM'};bodyrecipe=copy.deepcopy(recipe);bodyrecipe['layers']=[v for v in recipe['layers'] if v['id'] not in armids];body,_=compose_locked(bodyrecipe,p);body=body.resize((512,512),Image.Resampling.LANCZOS);body.save(folder/'BODY-original512.png')
  armrecipe=copy.deepcopy(recipe);armrecipe['layers']=[v for v in recipe['layers'] if v['id'] in armids];arm,_=compose_locked(armrecipe,p);arm=arm.resize((512,512),Image.Resampling.LANCZOS);arm.save(folder/'RIGHT-visible512.png')
  # Complete source is retained separately from the visible back/front render.
  complete=recipe.get('source_cells',{}).get('RIGHT',{}).get('path')
  if complete:complete=p/complete
  else:
   selected=read(r.parent/'R015/contracts/selected-directions-v1.json')['directions'][d]['version'];complete=r.parent/f'R014/formal-layers/{selected}/{key}/RIGHT-complete-registered.png'
  if complete and complete.exists():shutil.copyfile(complete,folder/'RIGHT-complete-source.png')
  a=np.array(body);rgb=a[:,:,:3].astype('int16');region=(abs(xx-shoulder[0])<35)&(abs(yy-shoulder[1])<35);steel=region&(a[:,:,3]>80)&(rgb.mean(2)>92)&(rgb.mean(2)<198)&(np.ptp(rgb,axis=2)<55)&(rgb[:,:,2]-rgb[:,:,0]>=4);labels,n=label(steel,np.ones((3,3)));candidates=[]
  for num in range(1,n+1):
   y,x=np.where(labels==num)
   if len(x)<12:continue
   center=np.array([x.mean(),y.mean()]);score=float(np.linalg.norm(center-shoulder)-min(len(x),180)/18);candidates.append((score,num,center.tolist(),len(x)))
  chosen=min(candidates) if candidates else (0,None,shoulder.tolist(),0);oldcore=labels==chosen[1] if candidates else np.zeros((512,512),bool);oldmask=np.array(Image.fromarray((oldcore*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))>0;oldmask&=a[:,:,3]>0
  # Preserve real head pixels; this protects face/hair from both cleanup and cap.
  hroi=(abs(xx-head[0])<32)&(abs(yy-head[1])<28);hair=hroi&(a[:,:,3]>40)&(rgb.min(2)>150)&(np.ptp(rgb,axis=2)<90);hl,hn=label(hair,np.ones((3,3)));hc=[]
  for num in range(1,hn+1):
   y,x=np.where(hl==num)
   if len(x)>=10:hc.append((np.linalg.norm(np.array([x.mean(),y.mean()])-head)-min(len(x),400)/25,num))
  hair=hl==min(hc)[1] if hc else np.zeros((512,512),bool);skin=hroi&(a[:,:,3]>40)&(rgb[:,:,0]>100)&(rgb[:,:,0]-rgb[:,:,1]>8)&(rgb[:,:,0]-rgb[:,:,2]>20);protected=np.array(Image.fromarray(((hair|skin)*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)))>0;oldmask&=~protected
  project=lambda v:camera_project(v,cam['views'][d],30);plateparts=[m for m in parts if m['name']=='R_SHOULDER_ARMOR'];cap,cz,ci=render_triangles(plateparts,project,512,cam['scale_px_per_unit'],np.array(cam['origin']));geometry,bz,bi=render_triangles(parts,project,512,cam['scale_px_per_unit'],np.array(cam['origin']),'BODY')
  cm=ci>0;capedge=cm&~np.array(Image.fromarray((cm*255).astype('uint8')).filter(ImageFilter.MinFilter(3))).astype(bool);cap[capedge]=[31,36,48,255]
  coreids=[m['id'] for m in parts if m['name'] in ['TORSO','NECK','R_UPPER_ARM']];support=np.isin(bi,coreids)|(np.array(arm)[:,:,3]>40);support=binary_dilation(support,iterations=3);scope=(abs(xx-shoulder[0])<34)&(abs(yy-shoulder[1])<34);cloth=((oldmask&support)|((a[:,:,3]>40)&scope&(np.array(Image.fromarray((cm*255).astype('uint8')).filter(ImageFilter.MaxFilter(15)))>0)))&~cm&~protected
  assembly=np.zeros_like(a);assembly[cloth]=[40,48,69,255];assembly[cm]=cap[cm];assembly[protected]=0;proposed=(assembly[:,:,3]>0)|oldmask
  full=Image.open(base).convert('RGBA').resize((512,512),Image.Resampling.LANCZOS);fa=np.array(full);pink=np.zeros_like(fa);pink[fa[:,:,3]>20]=[255,0,255,255];work=Image.fromarray(pink);work.alpha_composite(Image.fromarray(assembly));work=work.crop(crop).resize((384,512),Image.Resampling.NEAREST);actual=full.crop(crop).resize((384,512),Image.Resampling.LANCZOS);capcrop=Image.fromarray(cap).crop(crop).resize((384,512),Image.Resampling.NEAREST)
  for board,tile in [(target,work),(context,actual),(plateview,capcrop)]:board.alpha_composite(tile,((i%4)*384,(i//4)*512))
  for name,mask in [('old-plate-core',oldcore),('old-plate-cleanup',oldmask),('protected-head',protected),('guide-cap',cm),('socket-guide',cloth),('proposed-scope',proposed),('support-body',support)]:Image.fromarray((mask*255).astype('uint8')).save(folder/(name+'-mask512.png'))
  np.savez_compressed(folder/'cap-depth.npz',cap_depth=cz.astype('float32'),cap_ids=ci,body_depth=bz.astype('float32'),body_ids=bi)
  rows.append({'frame':key,'baseline_image':rel(base),'baseline_sha256':sha(base),'crop_native512':crop,'native_crop_size':[96,128],'uniform_work_scale':4,'shoulder_expected_native512':shoulder.tolist(),'head_expected_native512':head.tolist(),'old_plate_graphic_center':chosen[2],'old_plate_seed_pixels':chosen[3],'old_plate_cleanup_pixels':int(oldmask.sum()),'guidance_only_no_final_RGB':True,'source_recipe':rel(base.with_suffix('.json'))})
 targetfile=r/f'guides/{d}/CAP-and-socket-seven-context.png';targetfile.parent.mkdir(parents=True,exist_ok=True);target.save(targetfile);context.save(targetfile.parent/'actual-same-crops.png');plateview.save(targetfile.parent/'CAP-geometry-only.png');put(r/f'contracts/layout-{d}.json',{'direction':d,'grid':[4,2],'cell':[384,512],'raw_expected_canvas':[1536,1024],'frames':rows,'last_cell':'transparentunused','F08':'F01reuse','local_not_final_bbox_recenter':True})
 refs=[('EDIT_TARGET_MAGENTA_CONTEXT_AND_CAP_SOCKET',targetfile),('ACTUAL_SAME_POSE_SAME_CROP_STYLE_AND_JOINTS_OLD_PAINTORDER_WRONG',targetfile.parent/'actual-same-crops.png'),('3D_FULL_CAP_GEOMETRY_ANGLE_ONLY',targetfile.parent/'CAP-geometry-only.png')]
 prompt=identity+'\n\nPrecise local layered sprite edit. ONE1536x1024 transparent RGBA work image,4columns x2rows,384x512 rectangular cells. CellorderF01,F02,F03,F04/F05,F06,F07,EMPTY. Eachcellisafixed96x128nativecrop enlarged4x,shoulder near(192,200)workpx. Keep exact local shape,size,position,no recenter/zoom.\n\nPaint ONLY an INDEPENDENT anatomicalRIGHT shoulder-pauldron assembly: curved graysteel armor cap with darkink rim,two-step cel shading,and a SMALL navy padded shoulder strap/sleeve SOCKET supporting its inner/lower edge. The steel cap MUST lie ON TOP OF proximal upper-sleeve root. Upper arm emerges UNDER lower/lateral armor edge;never paint navy sleeve across the silver face. Inner cap/strap connects to upper chest,one continuous shoulder peak,no floating silver piece. Match Image1 pose/camera and Image2 same cropped real character finish;Image3 only gives cap3Dangle,not final facetedrender.\n\nImage1 pureMAGENTA partial character silhouette is removable context. Preserve it flat#FF00FF with no ink/shading/clothes/face;outside trulytransparent. Paint only the graycap and smallnavysocket already marked,above magenta. Image2 shows actual collar/oldplate/sleeve-root positions but its OLD arm-over-plate order is WRONG;do not copy that defect. Where old plate will stick out below new cap,provide matching fitted navy shoulder cloth ONLY on real upperchest/shoulder strap. Do not invent a second pauldron or a thick blue shoulder tumor. Keep natural hair/face/forearm crossings represented by target;do not draw any head,face,hand,fingers,forearm,bracer,sword,legs or background in this component. No labels,glow,mist,floor,trails,borders or separators.\n\nAll7are same physical armor at phase-specific camera projection: F01lowgrip,F02raising,F03overhead,F04forwardcut,F05maincut,F06followthrough,F07loweredrecovery. Cap covers sleeve root in EVERY phase. F05/F06 separate cap orientation despite sameBODYhold. Preserve complete source assembly within cell,including portions later hidden by hair/body;do not enlarge cap to fill workcell. Exactly one raw call,not a second cleaned variant.\n\nINPUTS:\n'+'\n'.join(f'Image{i} [{role}]: {file}' for i,(role,file) in enumerate(refs,1))+'\n'
 job=r/f'attempts/R016-{d}-PAULDRON-A01';put(job/'prompt.txt',prompt);put(job/'inputs.json',{'round':'R016','action':'atk01','direction':d,'role':'PAULDRON_AND_SOCKET','frames':[v['frame'] for v in rows],'expected_canvas':[1536,1024],'declared_grid':[4,2],'transparent_background':True,'references':[{'order':i,'role':role,'path':str(file),'sha256':sha(file)} for i,(role,file) in enumerate(refs,1)],'backing_image_model':None,'layout_sha256':sha(r/f'contracts/layout-{d}.json'),'contract_sha256':sha(r/'contracts/production-v1.json')})
 put(r/f'contracts/queue-{d}.json',{'jobs':[job.name]});print('PREPARED '+d,flush=True)
put(r/'contracts/queue-initial.json',{'jobs':['R016-S-PAULDRON-A01','R016-SE-PAULDRON-A01']});put(r/'contracts/queue-remaining.json',{'jobs':[f'R016-{d}-PAULDRON-A01' for d in ['N','NE','E','NW']]});print('6prepared,0imagecalls;S/SEactualguidepreflightrequired.')
