"""Read-only current-art proxies, separate from anatomical landmarks."""
from pathlib import Path
import json,hashlib,sys,importlib.util
import numpy as np
from PIL import Image,ImageDraw
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(r.parent/'R004'))
from pose3d_renderer import camera_project
qcpath=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-art-pipeline\scripts\check_sprite_crop_integrity.py')
spec=importlib.util.spec_from_file_location('shared_crop_components',qcpath);qc=importlib.util.module_from_spec(spec);spec.loader.exec_module(qc)
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
contract=read(r/'contracts/production-v1.json');rows=[]
for key in [f'F{i:02}' for i in range(1,9)]:
 path=r/f'composites/R014-V002/NW-{key}.png'
 if '--body' in sys.argv and key!='F05':path=r/f'formal-layers/R014-V001/{"F01" if key=="F08" else key}/BODY-complete.png'
 a=np.array(Image.open(path).convert('RGBA'));meta=read(r/f'model/{key}-landmarks.json');cam=meta['camera'];s=cam['scale_px_per_unit']*1254/512;o=np.array(cam['origin'])*1254/512
 project=lambda v:camera_project([v],135,30)[0,:2]*s+o
 h=project(meta['joints']['head']);foot=project(meta['joints']['Rankle']);yy,xx=np.mgrid[:1254,:1254]
 hairroi=(abs(xx-h[0])<110)&(abs(yy-h[1])<100)
 rgb=a[:,:,:3].astype('int16');mask=hairroi&(a[:,:,3]>=160)&(rgb.min(2)>145)&(rgb.max(2)-rgb.min(2)<70)
 if '--v2' in sys.argv or '--body' in sys.argv:
  components,labels=qc._connected_components(mask,return_labels=True)
  candidates=[(i+1,v) for i,v in enumerate(components) if v['size']>=100]
  def score(item):
   _,v=item;box=v['bbox'];center=np.array([(box[0]+box[2])/2,(box[1]+box[3])/2]);return v['size']/(1+np.linalg.norm(center-h)/30)
  selected=max(candidates,key=score)[0];mask=labels==selected
 ys,xs=np.where(mask);assert len(xs)>100
 hair={'pixels':len(xs),'bbox':[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)],'bright_centroid':[float(xs.mean()),float(ys.mean())]}
 # Rear sole/heel proxy: a bounded local boot region, not an inferred bone.
 footroi=(abs(xx-foot[0])<150)&(yy>foot[1]-22)&(yy<foot[1]+150)&(a[:,:,3]>=160)
 if '--v2' in sys.argv or '--body' in sys.argv:footroi&=xx>foot[0]-65
 counts=footroi.sum(1);bottom=int(np.where(counts>=5)[0].max());sole=footroi&(yy>=bottom-10)&(yy<=bottom)
 fy,fx=np.where(sole);heel={'rightmost_x':int(fx.max()),'bottom_y_exclusive':bottom+1,'sole_band_rows':11,'count':int(sole.sum()),'not_anatomical_ankle':True}
 rows.append({'frame':key,'image':path.relative_to(p).as_posix(),'sha256':sha(path),'hair_proxy':hair,'rear_heel_sole_proxy':heel,'guide_head_pixel':h.tolist(),'guide_rear_ankle_pixel':foot.tolist()})
source=next(v for v in rows if v['frame']=='F05');new=[v for v in rows if v['frame'] in contract['new_unique_phases']]
constant_scale=float(np.sqrt(source['hair_proxy']['pixels']/np.median([v['hair_proxy']['pixels'] for v in new])))
for row in new:
 ref=np.array([source['rear_heel_sole_proxy']['rightmost_x'],source['rear_heel_sole_proxy']['bottom_y_exclusive']],float)
 current=np.array([row['rear_heel_sole_proxy']['rightmost_x'],row['rear_heel_sole_proxy']['bottom_y_exclusive']],float)
 T=ref-current*constant_scale;row['proposed_whole_figure_registration']={'shared_scale':constant_scale,'translation_xy':T.tolist(),'fitted_proxy':'rearheel/sole','planned_not_applied':True,
  'head_proxy_after_prediction':(np.array(row['hair_proxy']['bright_centroid'])*constant_scale+T).tolist(),'guide_head_not_fitted':True}
report={'id':'R014-STYLE-REGISTRATION-PROBE-v1','scope':'Measured originalV002;proposedaftervaluesarenotactualcorrectedoutputs','constant_scale_from_F05_hair_pixel_area_over_sixphase_median':constant_scale,
 'hair_is_style_proxy_not_bone_scale_truth':True,'rearheel_is_image_proxy_not_joint_or_load_contact':True,'rows':rows}
suffix='BODY-v2' if '--body' in sys.argv else 'v2' if '--v2' in sys.argv else 'v1'
report['id']='R014-STYLE-REGISTRATION-PROBE-'+suffix;report['component_tool_sha256']=sha(qcpath);report['first_v1_probe_not_applied']='InitialROIwronglyincludedfrontshoe/grayarmor;retainedbutnotusedforalignment.'
dest=r/f'checks/style-registration-before-{suffix}.json';assert not dest.exists();dest.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'constant_scale':constant_scale,'rows':[{'frame':v['frame'],'hair':v['hair_proxy'],'heel':v['rear_heel_sole_proxy'],'proposal':v.get('proposed_whole_figure_registration')} for v in rows]},ensure_ascii=False))
