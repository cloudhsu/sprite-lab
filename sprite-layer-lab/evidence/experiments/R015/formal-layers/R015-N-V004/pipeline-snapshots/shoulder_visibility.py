"""Actual plate material mask inside retained review ROIs; never changes RGB."""
from pathlib import Path
import json,numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import label
r=Path(__file__).resolve().parent
def apply(key,classes,body,direction='SE',policy='v1'):
 rule=json.loads((r/f'contracts/visibility-{direction}-shoulder-{policy}.json').read_text())['frames'].get(key)
 if not rule:return classes,{'applied':False},np.zeros(classes.shape,bool)
 x0,y0,x1,y1=rule['roi'];rgb=body[y0:y1,x0:x1,:3].astype('int16');a=body[y0:y1,x0:x1,3]
 seed=(a>32)&(rgb.mean(2)>75)&(np.ptp(rgb,axis=2)<45);labels,count=label(seed,np.ones((3,3)));sizes=np.bincount(labels.ravel());sizes[0]=0
 if count and rule.get('seed_xy'):
  sx,sy=rule['seed_xy'];candidates=[]
  for number in range(1,count+1):
   yy0,xx0=np.where(labels==number)
   if len(xx0)>=3:candidates.append((float(np.min((xx0+x0-sx)**2+(yy0+y0-sy)**2)),number))
  chosen=labels==min(candidates)[1] if candidates else seed
 else:chosen=labels==int(sizes.argmax()) if count else seed
 grown=np.array(Image.fromarray((chosen*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)))>0;grown&=a>16;yy,xx=np.mgrid[y0:y1,x0:x1];ys,xs=np.where(chosen);cx=float(xs.mean()+x0) if len(xs) else (x0+x1)/2;cy=float(ys.mean()+y0) if len(ys) else (y0+y1)/2
 mode=rule['mode'];local=classes[y0:y1,x0:x1].copy();mask=grown.copy()
 if mode=='upper_left_arc':mask&=(yy<cy-2)|(xx<cx-5)
 if mode=='lower_left_arc':mask&=(yy>cy+2)|(xx<cx-6)
 if mode=='prior_binary_on_actual_plate':
  prior=np.array(Image.open(r/f'formal-layers/R015-SE-V004/{key}/RIGHT-front-mask512.png'))>0;local[mask]=prior[y0:y1,x0:x1][mask]
 else:local[mask]=False
 out=classes.copy();out[y0:y1,x0:x1]=local;changed=classes!=out
 return out,{'applied':True,'rule':rule,'actual_plate_seed_pixels':int(chosen.sum()),'actual_plate_mean_RGB':rgb[chosen].mean(0).tolist() if chosen.any() else None,'seed_component_touches_search_edge':bool(chosen[0].any() or chosen[-1].any() or chosen[:,0].any() or chosen[:,-1].any()),'actual_plate_grown_pixels':int(grown.sum()),'changed_visibility_pixels':int(changed.sum()),'RGB_changes':0,'body_alpha_contour_changes':0},changed
