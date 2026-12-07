"""Asymmetric paired shoe-last guides at the unchanged F05 ankles/camera.

Reference geometry only. All sprite art remains a real image-model output.
Reuse the retained triangle renderer, fixed crop transforms and original rig.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys,math,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
r=Path(__file__).resolve().parent;p=r.parents[2]
sys.path.insert(0,str(r.parent/'R004'))
from pose3d_renderer import render_triangles,camera_project
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def put(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w' if '--revise-unsubmitted-draft' in sys.argv else 'x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
def unit(v):v=np.asarray(v,float);return v/np.linalg.norm(v)
def main():
 if (r/'checks/guide-build.json').exists():
  assert '--revise-unsubmitted-draft' in sys.argv and not list((r/'attempts').glob('*/request.json')),'No overwriting submitted guides'
  for name in ['guides','model','checks','inputs','contracts']:
   for source in (r/name).rglob('*'):
    if not source.is_file():continue
    target=r/'history/guide-draft-v1'/source.relative_to(r);target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():shutil.copyfile(source,target)
 for name in ['guides','model','checks','inputs','contracts','previews']: (r/name).mkdir(parents=True,exist_ok=True)
 source=r.parent/'R008/guide-variants/V02/model/F05-mesh.json';mesh=json.loads(source.read_text(encoding='utf-8'))
 rig=json.loads((r.parent/'R004/variants/V05/model/rig-v5.json').read_text(encoding='utf-8'));frame=next(f for f in rig['frames'] if f['frame']=='F05');j={k:np.asarray(v,float) for k,v in frame['joints'].items()}
 camera=json.loads((r.parent/'R004/variants/V05/projection/camera.json').read_text(encoding='utf-8'));scale=camera['scale_px_per_unit']*1254/512;origin=np.asarray(camera['origin'])*1254/512
 # Clockwise perimeter in (forward, medial). Medial waist concave; big-toe end
 # longer than lateral fifth-toe end. Closed boot last, no exposed toe digits.
 outline=np.array([[-.105,0],[-.098,.032],[-.065,.043],[-.02,.034],[.024,.025],[.065,.048],[.120,.058],[.151,.038],[.160,.010],[.148,-.026],[.116,-.049],[.070,-.061],[.012,-.054],[-.050,-.043],[-.092,-.032]])
 controls=outline.copy();smooth=[]
 for k in range(len(controls)):
  a,b,c,d=[controls[i%len(controls)] for i in [k-1,k,k+1,k+2]]
  for t in np.linspace(0,1,5,endpoint=False):smooth.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 outline=np.array(smooth)
 parts=[m for m in mesh['parts'] if m['id'] not in [33,43]];boots={};frames={};landmarks={}
 for side,sign,id in [('L',1,43),('R',-1,33)]:
  ankle=j[side+'ankle'];axis=unit(j[side+'knee']-ankle);medial=np.array([0.,sign,0.]);fore=np.array([1.,0.,0.]);up=np.array([0.,0.,1.]);local_to_world=np.column_stack((fore,medial,up));heel_origin=np.array([ankle[0],ankle[1],0.])
  vertices=[];tri=[];n=len(outline)
  for ring in range(3):
   for f,m in outline:
    arch=.012*max(0,1-abs(f-.015)/.065)*max(0,m)/.058
    height=arch if ring==0 else .014+arch if ring==1 else .050+.045*math.exp(-((f+.025)/.075)**2)
    vertices.append((heel_origin+local_to_world@np.array([f,m,height])).tolist())
  vertices.append((heel_origin+np.array([-.015,0,.115])).tolist());top=3*n
  vertices.append((heel_origin+np.array([0,0,.006])).tolist());bottom=3*n+1
  for k in range(n):
   nxt=(k+1)%n
   for ring in range(2):a=ring*n+k;b=ring*n+nxt;tri.extend([[a,b,a+n],[b,b+n,a+n]])
   tri.extend([[2*n+k,2*n+nxt,top],[bottom,nxt,k]])
  verts=np.asarray(vertices);signed_volume=sum(np.dot(verts[f[0]],np.cross(verts[f[1]],verts[f[2]])) for f in tri)/6
  if signed_volume<0:tri=[[a,c,b] for a,b,c in tri]
  assert abs(signed_volume)>1e-6
  foot={'id':id,'name':side+'_ASYMMETRIC_BOOT_LAST','group':'BODY','vertices':vertices,'faces':tri,'color':[95,104,122]}
  # Two elliptical rings follow exactly the existing shin direction.
  a=unit(np.cross(axis,[0,0,1] if abs(axis[2])<.9 else [0,1,0]));b=np.cross(axis,a);sv=[];st=[];count=20
  for distance,rad in [(-.005,.043),(.135,.048)]:
   center=ankle+distance*axis
   for k in range(count):sv.append((center+rad*(math.cos(2*math.pi*k/count)*a+math.sin(2*math.pi*k/count)*b)).tolist())
  for k in range(count):q=(k+1)%count;st.extend([[k,q,k+count],[q,q+count,k+count]])
  shaft={'id':id+100,'name':side+'_BOOT_SHAFT','group':'BODY','vertices':sv,'faces':st,'color':[90,101,121]}
  boots[side]=[foot,shaft];parts.extend([foot,shaft]);frames[side]={'ankle':ankle.tolist(),'shin_axis':axis.tolist(),'local_axes_columns_f_medial_up':local_to_world.tolist(),'medial_world_axis':medial.tolist(),'foot_length':float(np.ptp(outline[:,0])),'outward_signed_volume':abs(float(signed_volume)),'same_old_ankle':True,'shoe_geometry_is_not_medical_proof':True}
  local={'BIG_TOE_SIDE':[.145,.040,.025],'FIFTH_TOE_SIDE':[.116,-.049,.025],'MEDIAL_ARCH':[.024,.025,.025],'LATERAL_WAIST':[.012,-.054,.015],'HEEL':[-.083,0,.015],'ANKLE':[0,0,.11]}
  landmarks[side]={name:(heel_origin+local_to_world@np.array(value)).tolist() for name,value in local.items()}
 nw=lambda pts:camera_project(pts,135,30)
 def render(items,projector,size,s,o,path):
  rgba,depth,ids=render_triangles(items,projector,size,s,o);occupied=ids>0;edge=np.zeros(ids.shape,bool)
  for axis in [0,1]:edge|=occupied&(ids!=np.roll(ids,1,axis))|occupied&(ids!=np.roll(ids,-1,axis))
  im=Image.fromarray(rgba);line=Image.new('RGBA',(size,size),(26,35,46,0));line.putalpha(Image.fromarray((edge*255).astype('uint8')));im.alpha_composite(line);im.save(path);return im,depth,ids
 full,_,_=render(parts,nw,1254,scale,origin,r/'guides/F05-full-guide.png')
 footall=[m for pair in boots.values() for m in pair]
 pair,_,_=render(footall,nw,1254,scale,origin,r/'guides/F05-boots-only-guide.png')
 # Exact R009 native crop-to-two-tile layout, not a model-created placement.
 layout=json.loads((r.parent/'R009/contracts/boot-tile-layout-v1.json').read_text(encoding='utf-8'))
 target=Image.new('RGBA',(1254,1254));tile_info={}
 old=Image.open(r.parent/'R008/composites/R008-V002/NW-F05.png').convert('RGBA')
 for side in ['L','R']:
  box=layout['source_tile_boxes'][side];factor=627/180
  tile,_,_=render(boots[side],nw,627,scale*factor,(origin-np.asarray(box[:2]))*factor,r/f'guides/{side}-NW-native-tile.png');ox,oy=layout['generated_tile_origins'][side];target.alpha_composite(tile,(ox,oy))
  tile_info[side]={'source_frame_box':box,'tile_origin':[ox,oy],'tile_size':627,'native_size':180,'landmarks_in_sheet':{k:(np.asarray(nw([v])[0,:2])*scale+origin-np.asarray(box[:2])) .tolist() for k,v in landmarks[side].items()}}
  tile_info[side]['landmarks_in_sheet']={k:(np.asarray(v)*627/180+[ox,oy]).tolist() for k,v in tile_info[side]['landmarks_in_sheet'].items()}
 target.save(r/'guides/boot-pair-edit-target.png')
 # Matched multiviews: no 2D mirroring. Side labels are explanatory only.
 font=ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf',19);sheet=Image.new('RGBA',(1440,1440),'#eef2ef')
 for row,(label,yaw,pitch) in enumerate([('TOP: toe-up / medial sides face each other',90,90),('NW TARGET / same oblique view',135,30),('REVERSE VIEW / paired chirality check',-45,30)]):
  for col,side in enumerate(['L','R']):
   projector=lambda points,y=yaw,pi=pitch:camera_project(points,y,pi)
   items=boots[side][:1];v=np.concatenate([m['vertices'] for m in items]);pr=projector(v);lo=pr[:,:2].min(0);hi=pr[:,:2].max(0);s=min(np.array([600,380])/(hi-lo+.025));o=np.array([360,250])-(lo+hi)/2*s
   im,_,_=render(items,projector,720,s,o,r/f'guides/{side}-view-{row+1}.png');im=im.crop((0,0,720,480))
   d=ImageDraw.Draw(im)
   for name,color in [('BIG_TOE_SIDE','#da813a'),('MEDIAL_ARCH','#298566'),('FIFTH_TOE_SIDE','#3d74ab')]:
    point=projector([landmarks[side][name]])[0,:2]*s+o;x,y=point;d.ellipse((x-6,y-6,x+6,y+6),fill=color)
   sheet.alpha_composite(im,(col*720,row*480));ImageDraw.Draw(sheet).text((col*720+16,row*480+12),side+' / '+label,font=font,fill='#234a45')
 ImageDraw.Draw(sheet).text((18,1412),'ORANGE=big-toe/medial front; GREEN=medial arch; BLUE=fifth-toe/lateral. MARKS NOT FINAL ART.',font=font,fill='#234a45')
 sheet.save(r/'guides/paired-lasts-multiview.png')
 old.crop((350,420,765,780)).save(r/'inputs/torso-style-no-shoes.png')
 # Invariant checks: same feet anchors and proper opposite medial directions.
 assert np.dot(np.array(frames['L']['medial_world_axis']),np.array(frames['R']['medial_world_axis']))==-1
 for side in ['L','R']:assert np.allclose(frames[side]['ankle'],j[side+'ankle'])
 mesh_path=r/'model/F05-asymmetric-boots.json';put(mesh_path,{'frame':'F05','parts':parts})
 put(r/'model/foot-frames-and-landmarks.json',{'coordinate_system':['forward','anatomical_right','up'],'frames':frames,'landmarks':landmarks,'outline_local_f_medial':outline.tolist(),'construction':'mirror local MEDIAL axis in3D, then independent true camera projections; no2D flip','limits':'Approximate shoe lasts, not medical anatomy or image-model compliance proof.'})
 put(r/'contracts/tile-layout.json',{**layout,'new_tile_info':tile_info,'source_mesh_sha256':sha(source),'camera':camera,'new_guide_mesh_sha256':sha(mesh_path),'original_limb_pose_unchanged':True})
 put(r/'checks/guide-build.json',{'status':'BUILT_NEEDS_VISUAL_REVIEW','anatomical_medial_axes_opposite':True,'ankle_anchors_unchanged':True,'shin_axes_unchanged':True,'pitch':30,'yaw':135,'scale':scale,'origin':origin.tolist(),'renderer_sha256':sha(r.parent/'R004/pose3d_renderer.py'),'builder_sha256':sha(Path(__file__)),'guides':{f.name:sha(f) for f in (r/'guides').glob('*.png')}})
 print(json.dumps({'guide_built':True,'new_last_vertices_per_foot':len(boots['L'][0]['vertices']),'image_calls':0,'review':'PENDING'}))
if __name__=='__main__':main()
