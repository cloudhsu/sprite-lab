"""Round-owned NW8 guides; reuse retained rigs, hand meshes and renderer.

This is a new art-production experiment, not a replacement shared crop/QC tool.
"""
from pathlib import Path
from datetime import datetime, timezone
import copy, hashlib, importlib.util, json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

r=Path(__file__).resolve().parent;p=r.parents[2]
sys.path.insert(0,str(r.parent/'R004'))
from pose3d_renderer import camera_project,render_triangles
spec=importlib.util.spec_from_file_location('retained_left_hand',r.parent/'R008/build_left_hand_guide.py')
hand=importlib.util.module_from_spec(spec);spec.loader.exec_module(hand)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
read=lambda f:json.loads(f.read_text(encoding='utf-8'))
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:
  if isinstance(v,str):out.write(v)
  else:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
def rotation(axis,degrees):
 axis=hand.unit(axis);x,y,z=axis;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);a=math.radians(degrees)
 return np.eye(3)*math.cos(a)+(1-math.cos(a))*np.outer(axis,axis)+math.sin(a)*K
def render(parts,size,path):
 rgba,z,ids=render_triangles(parts,lambda v:camera_project(v,135,30),size,scale*size/512,origin*size/512)
 edge=np.zeros(ids.shape,bool)
 for ax in [0,1]:edge|=(ids>0)&((ids!=np.roll(ids,1,ax))|(ids!=np.roll(ids,-1,ax)))
 rgba[edge]=[30,39,48,255];image=Image.fromarray(rgba);path.parent.mkdir(parents=True,exist_ok=True);image.save(path)
 return image,z,ids

base=r.parent/'R004/variants/V05'
camera=read(base/'projection/camera.json');scale=camera['scale_px_per_unit'];origin=np.array(camera['origin'])
timeline=read(p/'action-timeline.json');rig=read(base/'model/rig-v5.json')
oldhand=read(r.parent/'R008/guide-variants/V02/model/F05-left-hand-rig.json')
oldparts=read(r.parent/'R013/model/F05-asymmetric-boots.json')['parts']
oldS=np.array(oldhand['S']);oldE=np.array(oldhand['E'])
oldB=np.column_stack((oldhand['radial_thumb_axis'],oldhand['forearm_distal_axis'],oldhand['palm_normal']))
oldshoulder=rotation([0,0,1],-25)@rotation([0,1,0],20)@rotation([1,0,0],-20)
armids={21,22,23,24,101}|{m['id'] for m in oldparts if m['id']>=200}
sourcearm=[m for m in oldparts if m['id'] in armids]
boots={s:[m for m in oldparts if m['id'] in [id,id+100]] for s,id in [('L',43),('R',33)]}
oldj={k:np.array(v) for k,v in rig['frames'][4]['joints'].items()}
keys=['F01','F02','F03','F04','F06','F07'];elbow_angles=[70,90,105,110,110,112,85,70]
atlas={role:Image.new('RGBA',(1536,1024)) for role in ['BODY','RIGHT']};contact=Image.new('RGBA',(2048,1104),'#eef2ef')
font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',18);metrics=[];handdetails=Image.new('RGBA',(1440,960),'#eef2ef')
models=[]
for index,frame in enumerate(rig['frames']):
 key=frame['frame'];j={k:np.array(v) for k,v in frame['joints'].items()};parts=copy.deepcopy(read(base/f'model/{key}-mesh.json')['parts'])
 parts=[m for m in parts if m['id'] not in [21,22,23,33,43]]
 Rs=rotation([0,0,1],frame['design']['twist'])@rotation([0,1,0],20)@rotation([1,0,0],-20)
 u=Rs@np.array([0.,0.,-1.]);hinge=Rs@np.array([0.,-1.,0.]);d=rotation(hinge,elbow_angles[index])@u
 S=j['Lshoulder'];E=S+.31*u;C=E+.27*d;W=C-.035*d
 a,palm,radial=hand.left_frame(u,d);B=np.column_stack((radial,d,palm));Q=B@oldB.T
 for source in sourcearm:
  m=copy.deepcopy(source);v=np.array(m['vertices'])
  m['vertices']=((v-oldS)@(Rs@oldshoulder.T).T+S).tolist() if m['id']==21 else ((v-oldE)@Q.T+E).tolist()
  parts.append(m)
 for side in ['L','R']:
  oldaxis=hand.unit(oldj[side+'knee']-oldj[side+'ankle']);newaxis=hand.unit(j[side+'knee']-j[side+'ankle'])
  cross=np.cross(oldaxis,newaxis);angle=math.degrees(math.acos(np.clip(np.dot(oldaxis,newaxis),-1,1)))
  M=rotation(cross,angle) if np.linalg.norm(cross)>1e-8 else np.eye(3)
  for source in boots[side]:
   m=copy.deepcopy(source);v=np.array(m['vertices'])-oldj[side+'ankle']
   if source['id']>=100:
    along=(v@oldaxis)[:,None]*oldaxis;v=along+(v-along)*1.28;v=v@M.T
   elif side=='L':
    # Swing/return foot dorsiflexion, not merely translation of a flat sole.
    v=v@rotation([0,1,0],-[0,0,0,14,0,0,6,0][index]).T
   m['vertices']=(v+j[side+'ankle']).tolist();parts.append(m)
 j['Lelbow']=E;j['Lwrist']=C;j['Lcarpal']=W
 models.append({'frame':key,'parts':parts})
 put(r/f'model/{key}-mesh.json',models[-1]);put(r/f'model/{key}-landmarks.json',{'frame':key,'joints':{k:v.tolist() for k,v in j.items()},
  'left_FK':{'shoulder_extension':20,'shoulder_abduction':20,'elbow_flex':elbow_angles[index],'extra_forearm_roll':0,'wrist_flex_deviation':0},
  'left_palm_normal':palm.tolist(),'left_radial_thumb_axis':radial.tolist(),'camera':camera,'anatomy_is_guide_not_observation':True})
 folder=r/f'guides/{key}'
 full,z,ids=render(parts,1254,folder/'color-shading.png')
 body,bz,bi=render([m for m in parts if m['group']=='BODY'],1254,folder/'BODY.png')
 right,az,ai=render([m for m in parts if m['group']=='RIGHT_ARM_SWORD'],1254,folder/'RIGHT.png')
 front=(ai>0)&(bi>0)&(az>bz+1e-8)
 Image.fromarray((front*255).astype('uint8')).save(folder/'RIGHT-front-mask.png')
 np.savez_compressed(folder/'depth-ids.npz',body_depth=bz.astype('float32'),right_depth=az.astype('float32'),body_ids=bi,right_ids=ai)
 line=np.zeros((1254,1254,4),np.uint8);line[ids>0]=[255,255,255,255];line[np.all(np.array(full)[:,:,:3]==[30,39,48],axis=2)&(ids>0)]=[30,39,48,255]
 Image.fromarray(line).save(folder/'lineart.png')
 small=full.resize((512,512),Image.Resampling.LANCZOS);contact.alpha_composite(small,((index%4)*512,(index//4)*552));ImageDraw.Draw(contact).text(((index%4)*512+10,(index//4)*552+516),key+' '+timeline['frames'][index]['phase'],font=font,fill='#21443d')
 if key in keys:
  cell=keys.index(key)
  for role,image in [('BODY',body),('RIGHT',right)]:atlas[role].alpha_composite(image.resize((512,512),Image.Resampling.LANCZOS),((cell%3)*512,(cell//3)*512))
  handmesh=[m for m in parts if m['id'] in armids and m['id']!=21]
  vv=np.concatenate([m['vertices'] for m in handmesh]);proj=camera_project(vv,135,30);lo=proj[:,:2].min(0);hi=proj[:,:2].max(0);s=min(360/(hi-lo+.04));o=np.array([240,240])-(lo+hi)/2*s
  pixels,_,_=render_triangles(handmesh,lambda x:camera_project(x,135,30),480,s,o)
  handdetails.alpha_composite(Image.fromarray(pixels),((cell%3)*480,(cell//3)*480));ImageDraw.Draw(handdetails).text(((cell%3)*480+10,(cell//3)*480+10),key+' LEFT / same camera',fill='#21443d')
 points=camera_project(np.concatenate([m['vertices'] for m in parts]),135,30)[:,:2]*scale*1254/512+origin*1254/512
 metrics.append({'frame':key,'right_pixels_in_front_of_body':int(front.sum()),'all_vertices_inside_24px_margin':bool(np.all(points>=24)&np.all(points<1230)),'geometry_extent':points.min(0).tolist()+points.max(0).tolist()})

for role,image in atlas.items():image.save(r/f'guides/{role}-six-phase-atlas.png')
contact.save(r/'guides/NW-eight-phase-contact.png');handdetails.save(r/'guides/LEFT-six-phase-detail.png')
put(r/'checks/guide-build.json',{'status':'NEEDS_ASTRA_REVIEW','frames':metrics,'left_hand_source':str(r.parent/'R008/build_left_hand_guide.py'),'left_hand_source_sha256':sha(r.parent/'R008/build_left_hand_guide.py'),
 'last_source_sha256':sha(r.parent/'R013/model/F05-asymmetric-boots.json'),'atlas_frame_order':keys,'atlas_grid':[3,2],'cell':[512,512],
 'full_cell':[1254,1254],'source_camera':camera,'F05_art_retained':True,'F08_reuses_F01':True,'image_calls':0})
put(r/'contracts/production-v1.json',{'id':'R014-NW-ATK01-v1','created_at_utc':datetime.now(timezone.utc).isoformat(),'status':'FROZEN_TRIAL','action':'atk01','direction':'NW',
 'frame_ids':[f'F{i:02}' for i in range(1,9)],'method_version_used':'0.16','timeline_sha256':sha(p/'action-timeline.json'),'canvas':[1254,1254],'pivot':(origin*1254/512).tolist(),
 'world_displacement_owner':'RUNTIME;no root-travel baked;internal lunge preserved','new_unique_phases':keys,'reuse':{'F05':'R013-V003 exact retained art','F08':'F01 byte-identical final and explicit source reuse'},
 'initial_calls':2,'max_total_calls':8,'max_failed_repair_calls_per_defect':2,'occlusion':'Actual guide Z evidence per phase;standard NW RIGHT behind BODY, justified front crossing split only.',
 'atlas_grid':[3,2],'authored_atlas_size':[1536,1024],'cell_policy':'Require divisible width/3=height/2;fixed declared cells. No alpha bbox crop or per-frame recenter/scale.',
 'criteria':['RIGHT weapon ownership and complete source arm/blade','LEFT free hand reachable and thumb-root topology','paired left/right lasts and ankle/calf continuity','shared canvas/pivot/camera and measured actual registration',
 'all frames contrasting light/dark scenes: visible background/baked matte/separator/halo/seam','no edge clipping;all raw/final QC flags reviewed','actual phase order and745ms playback;F08toF01 exact','source replay and0guide raster export'],
 'known_inherited_F05':['RIGHT blade-handle axis REVIEW','BODY original raw-layout FAIL/posthoc uniform fit','tiny calf texture join and projection sampling residual','edge-fringe heuristic flag'],
 'owner_acceptance':'NOT_REVIEWED','backing_image_model':None})
put(r/'00_README.md','# R014：NW atk01完整八格製作\n\n文件ID：DOC-R014-ENTRY｜版本：1｜日期：2026-11-20｜維護：root｜審查：同一Astra｜狀態：導引與契約已建立，尚未產圖\n\n使用者要求「把整個NW做完吧」。範圍為目前atk01的八格，不擴到其他動作或方向。F05保留R013-V003；F08明確重用F01。其他六相位先固定3×2 BODY／完整RIGHT臂劍圖集，固定格裁圖後依本格遮擋合成；所有原始／失敗與圖層均保留。\n\n[凍結契約](contracts/production-v1.json) · [八格色塊](guides/NW-eight-phase-contact.png) · [流程](WORKFLOW.md)\n')
put(r/'WORKFLOW.md','# R014逐步工作流程\n\n文件ID：DOC-R014-WORKFLOW｜版本：1｜狀態：IN_PROGRESS｜日期：2026-11-20｜維護：root｜美術接受：使用者\n\n```mermaid\nflowchart LR\n  a["1｜凍結NW八相位與來源"]\n  b["2｜沿用掌指與鞋楦建guide"]\n  c["3｜Astra查相位遮擋"]\n  d["4｜Luna產BODY與完整右臂劍"]\n  e["5｜固定格切層與座標登錄"]\n  f["6｜逐格純2D合成與查缺陷"]\n  g["7｜有界局部修正"]\n  h["8｜連播定位地面首尾檢查"]\n  i["9｜同網頁與凍結紀錄"]\n  a --> b\n  b --> c\n  c --> d\n  d --> e\n  e --> f\n  f --> g\n  g --> h\n  h --> i\n```\n\nS01：回讀目前方法0.16、timeline745ms、R013修鞋／R008左掌框架與產圖來源。\n\nS02：右臂／劍與身體腿姿沿R004-V05；空左臂由中立FK平順取70/90/105/110/110/112/85/70度肘屈、肩extension20/abduction20、腕與額外roll0。R013鞋楦按踝位移植、shaft沿新脛軸且加寬接腿；僅導引不是美術或人體真值。F05正式圖保持原樣。\n\n待實際執行逐步追加，未生成不得寫成功。原圖尺寸不預先假設；圖集若無法按3×2等分正方格即停止切圖診斷。\n')
print(json.dumps({'round':'R014','guide_phases':8,'new_phase_order':keys,'metrics':metrics},ensure_ascii=False))
