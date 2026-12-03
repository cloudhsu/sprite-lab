"""Bounded zero-generation fixed full-height strip recovery. Native R029 stays FAIL."""
from pathlib import Path
import json, hashlib, importlib.util
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
 c=json.loads((BASE/'contract.json').read_text(encoding='utf-8'))
 raw=Path(c['source_raw']);target=Path(c['fit_reference'])
 if sha(raw)!=c['source_sha256'] or sha(target)!=c['fit_reference_sha256']:raise ValueError('Changed source')
 helper=APP/'evidence/experiments/R019/calibrate_clip.py'
 spec=importlib.util.spec_from_file_location('reviewed_proxy',helper);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 src_rois={'head':(80,300,150,350),'belt':(110,390,165,414),'Lsole':(55,455,110,500),'Rsole':(178,475,238,515)}
 ref_rois={'head':(130,125,205,185),'belt':(160,235,230,270),'Lsole':(105,325,175,370),'Rsole':(260,350,320,400)}
 source=m.proxies(BASE/'source-columns/COLUMN01.png',src_rois);dest=m.proxies(target,ref_rois)
 matrix=[];values=[]
 for (x,y),(u,v)in zip(source,dest):matrix.extend([[x,1,0],[y,0,1]]);values.extend([u,v])
 s,tx,ty=np.linalg.lstsq(np.array(matrix),np.array(values),rcond=None)[0]
 if not .7<s<1.8:raise ValueError('Unexpected shared scale')
 out=BASE/'derived/NW';out.mkdir(parents=True,exist_ok=False)
 frames=[];rows=[]
 for i in range(7):
  src=BASE/f'source-columns/COLUMN{i+1:02}.png';im=Image.open(src);pad=Image.new('RGBA',(272,724));pad.paste(im,(0,0))
  a=np.array(pad)[:,:,3];y,x=np.nonzero(a);u=s*x+tx;v=s*y+ty;outside=(u<0)|(u>=418)|(v<0)|(v>=418);lost=a[y[outside],x[outside]]
  image=pad.transform((418,418),Image.Transform.AFFINE,(1/s,0,-tx/s,0,1/s,-ty/s),Image.Resampling.BICUBIC);p=out/f'F{i+1:02}.png';image.save(p);frames.append(image)
  rows.append({'source':src.relative_to(APP).as_posix(),'source_sha256':sha(src),'derived_sha256':sha(p),'right_padding_px':272-im.width,'outside_pixels':int(outside.sum()),'outside_max_alpha':int(lost.max())if len(lost)else 0,'outside_solid_alpha_ge128':int((lost>=128).sum())})
 times=[90,130,130,65,90,110,140];frames[0].save(out/'animation.png',save_all=True,append_images=frames[1:],duration=times,loop=1,disposal=0,blend=0)
 with Image.open(out/'animation.png')as anim:
  if anim.n_frames!=7:raise ValueError('Decoded count')
  for i,f in enumerate(frames):
   anim.seek(i)
   if anim.convert('RGBA').tobytes()!=f.tobytes()or anim.info['duration']!=times[i]:raise ValueError('Decoded exposure mismatch')
 residual=source*s+[tx,ty]-dest;maxerr=float(np.linalg.norm(residual,axis=1).max())
 receipt={**c,'status':'DERIVED_EXPORTED_DIAGNOSTIC_REVIEW_PENDING','s':float(s),'translation':[float(tx),float(ty)],'source_rois':src_rois,'target_rois':ref_rois,'source_points':source.tolist(),'target_points':dest.tolist(),'residual_xy':residual.tolist(),'max_proxy_residual_px':maxerr,'proxy_kind':'Visible rendered hair/belt color centers and sole bottoms, NOT bones','proxy_uncertainty_px':5,'same_matrix_all7':True,'native_R029_still_layout_FAIL':True,'frames':rows,'duration_ms':sum(times),'loop':False,'helper_sha256':sha(helper),'model_calls':0,'solid_crop_count':sum(r['outside_solid_alpha_ge128']for r in rows),'not_adopted_yet':True}
 with (out/'recipe.json').open('x',encoding='utf-8')as f:json.dump(receipt,f,ensure_ascii=False,indent=2);f.write('\n')
 for label,color in [('light','#f5f1e7'),('dark','#24343e'),('teal','#007e82')]:
  board=Image.new('RGBA',(1254,1254),color)
  for i,im in enumerate(frames):board.alpha_composite(im,(i%3*418,i//3*418))
  board.convert('RGB').save(out/f'{label}-seven-phases.png')
 print(json.dumps({'shared_s':float(s),'translate':[float(tx),float(ty)],'max_proxy_residual_px':maxerr,'solid_crop_count':receipt['solid_crop_count'],'calls':0}))
if __name__=='__main__':main()
