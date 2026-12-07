"""Measure graphical masks, not fitted anatomical joints; one body scale/view."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
r=Path(__file__).resolve().parent;p=r.parents[2]
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def bbox(mask):
 y,x=np.where(mask);assert len(x)>10;return np.array([x.min(),y.min(),x.max()+1,y.max()+1],float)
def main(d,sourceversion):
 layout=read(r/f'contracts/layout-{d}.json');rows=[];board=Image.new('RGBA',(1536,1024),'#eef2ef')
 for i,key in enumerate(layout['body_frame_order']):
  src=r/f'formal-layers/{sourceversion}/{key}/BODY-restored512.png';a=np.array(Image.open(src).convert('RGBA'));g=np.array(Image.open(r/f'guides/{d}/{key}/BODY.png').convert('RGBA'));ab=bbox(a[:,:,3]>=180);gb=bbox(g[:,:,3]>=128)
  # Full-height ratio is a pose+clothing proxy; no claim of limb reconstruction.
  rows.append({'frame':key,'source':src.relative_to(p).as_posix(),'sha256':sha(src),'source_bbox_alpha180':ab.tolist(),'guide_bbox_alpha128':gb.tolist(),'suggested_height_scale':float((gb[3]-gb[1])/(ab[3]-ab[1]))})
 scale=float(np.median([v['suggested_height_scale'] for v in rows]))
 for i,row in enumerate(rows):
  key=row['frame'];a=np.array(Image.open(p/row['source']).convert('RGBA'));land=read(r/f'guides/{d}/{key}/landmarks.json')['projected_joints'];g=np.array(Image.open(r/f'guides/{d}/{key}/BODY.png').convert('RGBA'));ab=np.array(row['source_bbox_alpha180']);gb=np.array(row['guide_bbox_alpha128'])
  # Use rear (RIGHT) boot proxy for ground registration, not per-frame bbox recenter.
  expected=np.array(land['Rankle']);unit=(expected-np.array([(gb[0]+gb[2])/2,gb[1]]))/(gb[3]-gb[1]);guess=np.array([(ab[0]+ab[2])/2,ab[1]])+unit*(ab[3]-ab[1]);yy,xx=np.mgrid[:512,:512]
  def sole(mask,point,wide):
   roi=mask&(np.abs(xx-point[0])<wide)&(yy>point[1]-12)&(yy<point[1]+45);counts=roi.sum(1);candidates=np.where(counts>=3)[0]
   if not len(candidates):raise ValueError('No rear sole proxy '+d+' '+key)
   bottom=int(candidates.max());band=roi&(yy>=bottom-4)&(yy<=bottom);y,x=np.where(band);return np.array([float(np.median(x)),float(bottom+1)])
  actual=sole(a[:,:,3]>=180,guess,40);target=sole(g[:,:,3]>=128,expected,23);T=target-actual*scale;row.update({'actual_rear_sole_graphic_proxy':actual.tolist(),'guide_rear_sole_graphic_proxy':target.tolist(),'whole_BODY_translation_native512':T.tolist(),'not_anatomical_joint_or_independent_contact_validation':True})
  im=Image.open(p/row['source']).convert('RGBA').transform((512,512),Image.Transform.AFFINE,(1/scale,0,-T[0]/scale,0,1/scale,-T[1]/scale),resample=Image.Resampling.BICUBIC);tile=Image.new('RGBA',(512,512),'#eef2ef');guide=Image.open(r/f'guides/{d}/{key}/BODY.png').convert('RGBA');ga=np.array(guide);ga[:,:,3]=(ga[:,:,3].astype(float)*.35).astype('uint8');tile.alpha_composite(Image.fromarray(ga));tile.alpha_composite(im);ImageDraw.Draw(tile).text((10,10),key+' BODY: shared scale + rear sole proxy',fill='#21443d');board.alpha_composite(tile,((i%3)*512,(i//3)*512))
 out=r/f'contracts/registration-{d}.json';assert not out.exists();out.write_text(json.dumps({'status':'TRIAL_GRAPHIC_REGISTRATION','direction':d,'BODY_shared_uniform_scale':scale,'BODY_translation_native512':{v['frame']:v['whole_BODY_translation_native512'] for v in rows},'RIGHT_transform':'fixed viewport only unless separately reviewed','rows':rows,'limits':'Height includes clothing/hair and foreshortening;sole mask proxy may confuse front/rear in overlap. Must visually verify unfitted head/left hand/lead foot and actual shoulder seam. Never fit individual bones or change sword length.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');folder=r/f'previews/registration-{d}';folder.mkdir(parents=True,exist_ok=True);board.save(folder/'BODY-guide-overlay.png');print(json.dumps({'direction':d,'sharedscale':scale,'translations':{v['frame']:v['whole_BODY_translation_native512'] for v in rows}}))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('direction');a.add_argument('--source-version',required=True);args=a.parse_args();main(args.direction,args.source_version)
