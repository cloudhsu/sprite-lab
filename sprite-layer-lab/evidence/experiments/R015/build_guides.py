"""Seven true cameras over the same retained action; no new procedural final art."""
from pathlib import Path
from datetime import datetime,timezone
import copy,hashlib,json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(r.parent/'R004'))
from pose3d_renderer import render_triangles,camera_project
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:
  if isinstance(v,str):out.write(v)
  else:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
views={'SE':-45,'N':90,'NE':45,'E':0,'S':-90,'SW':-135,'W':180}
bodykeys=['F01','F02','F03','F04','F05','F07'];rightkeys=[f'F{i:02}' for i in range(1,8)];timeline=read(p/'action-timeline.json')
camera=read(r.parent/'R004/variants/V05/projection/camera.json');pivot=[627.,959.7679596858778];origin=np.array(pivot)*512/1254;scale=camera['scale_px_per_unit']
camera['origin']=origin.tolist();camera['views'].update(views);camera['canonical_export_canvas']=[1254,1254];camera['canonical_export_pivot']=pivot
put(r/'model/camera.json',camera)
meshes={};joints={};sources=[]
for index in range(1,9):
 key=f'F{index:02}';source=r.parent/f'R014/model/{key}-mesh.json'
 if key=='F06':source=r.parent/'R014/model/variants/F06-body-hold.json'
 mesh=read(source);meshes[key]=mesh['parts'];put(r/f'model/shared/{key}-mesh.json',mesh)
 j=read(r.parent/f'R014/model/{key}-landmarks.json')['joints']
 if key=='F06':
  j=copy.deepcopy(read(r.parent/'R014/model/F05-landmarks.json')['joints']);old=read(r.parent/'R014/model/F06-landmarks.json')['joints'];offset=np.array(mesh['whole_right_translation_world'])
  for name in ['Rshoulder','Relbow','Rwrist','guard','tip','pommel']:j[name]=(np.array(old[name])+offset).tolist()
 joints[key]=j;sources.append({'frame':key,'source':source.relative_to(p).as_posix(),'sha256':sha(source)})
assert meshes['F01']==meshes['F08']
put(r/'model/shared-pose-source.json',{'source_meshes':sources,'same_mesh_at_same_phase_in_all_views':True,'F06_body_hold':'exactR014variant;F05BODY/LEFT/bootsplusF06RIGHTwhole3Dshouldertranslation','no2Dmirroring':True,'right_hand_proxy_anatomy':'NOT_CERTIFIED'})
font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',18);metrics={};overview=Image.new('RGBA',(2048,1104),'#eef2ef')
for vi,(direction,yaw) in enumerate(views.items()):
 folder=r/'guides'/direction;folder.mkdir(parents=True,exist_ok=True);project=lambda v:camera_project(v,yaw,30)
 union=np.concatenate([project(np.concatenate([np.array(m['vertices']) for m in meshes[key]]))[:,:2]*scale+origin for key in rightkeys]);lo=union.min(0);hi=union.max(0)
 x0=int(np.clip(np.rint((lo[0]+hi[0]-384)/2),0,128));margin=[float(lo[0]-x0),float(384-(hi[0]-x0)),float(lo[1]),float(512-hi[1])]
 assert min(margin)>=12,(direction,'384x512contextviewportdoesnotfit',margin)
 bodyatlas=Image.new('RGBA',(1536,1024));rightatlas=Image.new('RGBA',(1536,1024));leftatlas=Image.new('RGBA',(1536,1024));contact=Image.new('RGBA',(2048,1104),'#eef2ef');rows=[]
 for index in range(1,9):
  key=f'F{index:02}';parts=meshes[key];framefolder=folder/key;framefolder.mkdir(exist_ok=True)
  full,z,ids=render_triangles(parts,project,512,scale,origin)
  body,bz,bi=render_triangles(parts,project,512,scale,origin,'BODY');arm,az,ai=render_triangles(parts,project,512,scale,origin,'RIGHT_ARM_SWORD')
  occupied=ids>0;edge=np.zeros(ids.shape,bool)
  for ax in [0,1]:edge|=occupied&((ids!=np.roll(ids,1,ax))|(ids!=np.roll(ids,-1,ax)))
  color=full.copy();color[edge]=[30,39,48,255];Image.fromarray(color).save(framefolder/'color-shading.png')
  lines=np.zeros_like(full);lines[occupied]=[255,255,255,255];lines[edge]=[30,39,48,255];Image.fromarray(lines).save(framefolder/'lineart.png')
  Image.fromarray(body).save(framefolder/'BODY.png');Image.fromarray(arm).save(framefolder/'RIGHT-complete.png')
  front=(ai>0)&(bi>0)&(az>bz+1e-8);back_overlap=(ai>0)&(bi>0)&~front
  np.savez_compressed(framefolder/'depth-ids.npz',body_depth=bz.astype('float32'),right_depth=az.astype('float32'),body_ids=bi,right_ids=ai,front=front)
  Image.fromarray((front*255).astype('uint8')).save(framefolder/'RIGHT-front-mask.png')
  put(framefolder/'landmarks.json',{'frame':key,'direction':direction,'yaw':yaw,'pitch':30,'native_canvas':[512,512],'export_canvas':[1254,1254],'pivot':pivot,
   'projected_joints':{name:(project([point])[0,:2]*scale+origin).tolist() for name,point in joints[key].items()},'coordinates_are_guide_not_image_observations':True})
  if key in bodykeys:
   slot=bodykeys.index(key);bodyatlas.alpha_composite(Image.fromarray(body),((slot%3)*512,(slot//3)*512))
   handparts=[m for m in parts if m['group']=='BODY' and (m['id'] in [22,23,24,101] or m['id']>=200)];v=np.concatenate([m['vertices'] for m in handparts]);pr=project(v);l=pr[:,:2].min(0);h=pr[:,:2].max(0);s=float(min(420/(h-l+.035)));o=np.array([256.,256.])-(l+h)/2*s
   detail,_,_=render_triangles(handparts,project,512,s,o);leftatlas.alpha_composite(Image.fromarray(detail),((slot%3)*512,(slot//3)*512))
  if key in rightkeys:
   slot=rightkeys.index(key);pink=np.zeros_like(body);pink[bi>0]=[255,0,255,255];context=Image.fromarray(pink);context.alpha_composite(Image.fromarray(arm));rightatlas.alpha_composite(context.crop((x0,0,x0+384,512)),((slot%4)*384,(slot//4)*512))
  bg=Image.new('RGBA',(512,512),'#eef2ef');bg.alpha_composite(Image.fromarray(color));contact.alpha_composite(bg,(((index-1)%4)*512,((index-1)//4)*552));ImageDraw.Draw(contact).text((((index-1)%4)*512+10,((index-1)//4)*552+516),key+' '+timeline['frames'][index-1]['phase'],font=font,fill='#21443d')
  vertices=project(np.concatenate([m['vertices'] for m in parts]))[:,:2]*scale+origin
  rows.append({'frame':key,'extent_native':vertices.min(0).tolist()+vertices.max(0).tolist(),'no_edge_clipping':bool(np.all(vertices>=12)&np.all(vertices<500)),
   'right_front_overlap_pixels':int(front.sum()),'right_back_overlap_pixels':int(back_overlap.sum()),'order':'DEPTH_SPLIT' if front.any() and back_overlap.any() else 'BODY_THEN_RIGHT' if front.any() else 'RIGHT_THEN_BODY'})
 bodyatlas.save(folder/'BODY-six-phase-atlas.png');rightatlas.save(folder/'RIGHT-seven-phase-context.png');leftatlas.save(folder/'LEFT-six-phase-detail.png');contact.save(folder/'eight-phase-contact.png')
 work={'direction':direction,'yaw':yaw,'body_frame_order':bodykeys,'right_frame_order':rightkeys,'BODY_grid':[3,2],'BODY_cell':[512,512],'RIGHT_grid':[4,2],'RIGHT_cell':[384,512],
  'RIGHT_crop_x0_in_full512':x0,'same_crop_all_seven_phases':True,'RIGHT_inverse':'native_fullx=workx+x0,fully=worky;oneuniformscale1254/512;noanisotropy','union_margin_native_px':dict(zip(['left','right','top','bottom'],margin)),
  'union_extent_native':lo.tolist()+hi.tolist(),'frames':rows,'guide_ONLY':True}
 put(r/f'contracts/layout-{direction}.json',work);metrics[direction]=work
 image=Image.open(folder/'F05/color-shading.png');overview.alpha_composite(image,((vi%4)*512,(vi//4)*552));ImageDraw.Draw(overview).text(((vi%4)*512+10,(vi//4)*552+516),direction+' / F05',font=font,fill='#21443d')
 print('GUIDES '+direction+' x0='+str(x0)+' margin='+str([round(x,1) for x in margin]),flush=True)
overview.save(r/'guides/seven-view-F05-contact.png');put(r/'checks/guide-build.json',{'status':'BUILT_REQUIRES_ASTRA_REVIEW','directions':metrics,'image_calls':0,'shared_source':sources,'renderer_sha256':sha(r.parent/'R004/pose3d_renderer.py')})
# Crop only the existing face; its old coat and hands are not BODY anatomy refs.
(r/'inputs').mkdir(exist_ok=True);im=Image.open(r.parent/'R002/attempts/R002-RIGHT-CONTEXT-CALIB-A04/raw.png').convert('RGBA');im.crop((520,40,740,280)).save(r/'inputs/front-face-identity-only.png')
put(r/'contracts/production-v1.json',{'id':'R015-ATK01-SEVEN-DIRECTIONS-v1','created_at_utc':datetime.now(timezone.utc).isoformat(),'status':'FROZEN_TRIAL','action':'atk01',
 'directions':list(views),'frame_ids':[f'F{i:02}' for i in range(1,9)],'method_version_used':'0.16','recipe':'R015-body6-keyedright7-v1','initial_calls_per_direction':2,'initial_total_calls':14,'maximum_total_calls':28,
 'maximum_failed_repair_calls_same_defect':2,'trial_order':['SE','N','NE','E','S','SW','W'],'same_Luna_session':True,'same_Astra_reviewer':True,
 'export_canvas':[1254,1254],'pivot':pivot,'durations_ms':[v['duration_ms'] for v in timeline['frames']],'duration_sum_ms':745,
 'BODY_frames':bodykeys,'RIGHT_frames':rightkeys,'F06':'same-directionF05BODYandnewF06RIGHT','F08':'same-directionF01PNGbyteidentical','NW':'retainedR014-V007,notregenerated',
 'RIGHT_work_cell_is_nonsquare_not_anisotropic_art':True,'world_displacement_owner':'RUNTIME;internalactionposeskept,noenginevectorprovided',
 'required_checks':['actualdirection/facingandno2Dmirror','anatomicalRIGHTownershipandLEFTpalmwrist','fullunoccludedarmbladeandrigidhiltaxis','pairedshoelastsandfootphase','wholelayeronlyregistrationwithbeforeafterevidence',
 'perphasebody/rightZocclusion','fixedcanvas/pivotandabsolute/temporalgraphicproxies','allframesdark/light/saturatedbackground','allflagsreviewed/crop/regionfill/sequence','actual745msplaybackandF08reuse','0guideRGBanddeterministiclayerreplay'],
 'limits':'Realimagegenisnotpose-locked;sourceproxiesarenottruejoints;hiddenanatomyUNKNOWN;owneracceptanceseparate;notcontrolledA/Boruniversalaccuracyclaim','backing_image_model':None})
put(r/'00_README.md','# R015：atk01其餘七方向\n\n文件ID：DOC-R015-ENTRY｜版本：1｜日期：2026-11-20｜維護：root｜審查：同一Astra｜狀態：導引已建／尚未產圖｜美術接受：使用者\n\n使用者要求「那剩下方向也做一做」。本輪製作N/NE/E/SE/S/SW/W各八格，NW保留R014-V007，不冒充新產。共用同一3D相位，換相機、逐格裁切與Z疊序。\n\n[流程](WORKFLOW.md) · [契約](contracts/production-v1.json) · [七向F05導引](guides/seven-view-F05-contact.png) · [程式包絡](checks/guide-build.json)\n')
put(r/'WORKFLOW.md','# R015七方向逐步流程\n\n文件ID：DOC-R015-WORKFLOW｜版本：1｜日期：2026-11-20｜維護：root｜狀態：IN_PROGRESS／逐步追加｜美術接受：使用者\n\n```mermaid\nflowchart LR\n a["1｜凍結共用八相位"]\n b["2｜七相機與裁切包絡"]\n c["3｜SE先試BODY及完整RIGHT"]\n d["4｜逐向來源審查與登錄"]\n e["5｜深度分片純2D合成"]\n f["6｜有界局部修正"]\n g["7｜八格播放與定位QC"]\n h["8｜統一網頁及封存"]\n a --> b\n b --> c\n c --> d\n d --> e\n e --> f\n f --> g\n g --> h\n```\n\nS01：回讀R014實際投入／FAIL／UNKNOWN，沿用同一Luna/Astra及共享方法0.16；NW保持凍結。\n\nS02：載入同一組R014網格，F06用已存在BODYhold variant；N/NE/E/SE/S/SW/W只換yaw，pitch30/尺度/pivot相同。完整RIGHT和BODY逐像素Z保存。BODY六格(F01/02/03/04/05/07)；RIGHT七格(F01..07)。RIGHT四乘二、每格384×512工作窗，同一方向全部用相同x0，先量全身＋完整臂劍聯集及12px餘裕；不是按各格bbox裁圖。逆映射只作等比＋固定crop原點。\n\n後續每個call的原稿／有序參考／UTC／結果都留在attempt，完成或失敗即記錄，再追加每格來源與合成步驟。手別、幾何、機器旗標與使用者接受分項；未執行不填成功。\n')
print(json.dumps({'directions':list(views),'guide_sets':56,'initial_image_calls_planned':14,'actual_image_calls':0}))
