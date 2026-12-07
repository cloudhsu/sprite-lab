"""Measure a complete AI cap and translate it rigidly; no reflection or bone fit."""
import numpy as np
from scipy.ndimage import label
from PIL import Image,ImageFilter
def register(a,target):
 rgb=a[:,:,:3].astype('int16');seed=(a[:,:,3]>=100)&(rgb.mean(2)>95)&(np.ptp(rgb,axis=2)<60)
 labels,n=label(seed,np.ones((3,3)));sizes=[(int((labels==v).sum()),v) for v in range(1,n+1)]
 if not sizes:raise ValueError('No actual cap to register')
 core=labels==max(sizes)[1];y,x=np.where(core);ty,tx=np.where(target)
 observed=np.array([x.mean(),y.mean()]);expected=np.array([tx.mean(),ty.mean()]);dx,dy=np.rint(expected-observed).astype(int)
 excess=np.minimum(rgb[:,:,0],rgb[:,:,2])-rgb[:,:,1]
 near=np.array(Image.fromarray((core*255).astype('uint8')).filter(ImageFilter.MaxFilter(33)))>0
 valid=(a[:,:,3]>0)&(excess<=25)&near;parts,_=label(valid,np.ones((3,3)))
 touching=[int(v) for v in np.unique(parts[core]) if v];keep=np.isin(parts,touching)
 isolated=a.copy();isolated[~keep]=0;out=np.zeros_like(a)
 sy0=max(0,-dy);sy1=min(512,512-dy);sx0=max(0,-dx);sx1=min(512,512-dx)
 out[sy0+dy:sy1+dy,sx0+dx:sx1+dx]=isolated[sy0:sy1,sx0:sx1]
 proof={'observed_actual_metal_centroid':observed.tolist(),'expected_guide_metal_centroid':expected.tolist(),'translation_xy_native512':[int(dx),int(dy)],'scale':1,'reflection':False,'rotation_deg':0,'actual_gray_core_pixels':int(core.sum()),'isolated_complete_component_pixels':int(keep.sum()),'discarded_context_alpha_pixels':int(((a[:,:,3]>0)&~keep).sum()),'orientation_verdict':'REQUIRES_ACTUAL_VISUAL_REVIEW','purpose':'whole component registration only;centroid fit is not viewpoint validation'}
 return out,keep,proof
