import numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import label
def aperture(actual,rule):
 rgb=actual[:,:,:3].astype('int16');x0,y0,x1,y1=rule['roi'];region=np.zeros((512,512),bool);region[y0:y1,x0:x1]=True
 gray=region&(actual[:,:,3]>=100)&(rgb.mean(2)>70)&(rgb.mean(2)<215)&(np.ptp(rgb,axis=2)<65)
 labs,n=label(gray,np.ones((3,3)));sx,sy=rule['seed'];chosen=int(labs[sy,sx])
 if not chosen:raise ValueError('Actual far-cap seed does not touch observed gray metal')
 core=labs==chosen;visible=np.array(Image.fromarray((core*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))>0
 visible&=actual[:,:,3]>0
 return core,visible
