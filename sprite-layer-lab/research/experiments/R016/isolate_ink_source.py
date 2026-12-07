"""Recover the isolated AI component bounded by its own ink, not white shadow."""
import numpy as np
from scipy.ndimage import label,binary_closing,binary_fill_holes,binary_dilation
from PIL import Image
def isolate(a,expected):
 rgb=a[:,:,:3].astype('int16');yy,xx=np.mgrid[:512,:512];near=(abs(xx-expected[0])<48)&(abs(yy-expected[1])<48)
 ink=near&(a[:,:,3]>=80)&(rgb.max(2)<100);labs,n=label(ink,np.ones((3,3)))
 sizes=[(int((labs==i).sum()),i) for i in range(1,n+1)]
 if not sizes:raise ValueError('Missing complete source ink contour')
 rim=labs==max(sizes)[1];closed=binary_closing(rim,np.ones((3,3)));inside=binary_fill_holes(closed)|rim;keep=binary_dilation(inside,np.ones((3,3)))&(a[:,:,3]>32)
 out=a.copy();out[~keep]=0;metal=keep&(a[:,:,3]>=100)&(rgb.mean(2)>95)&(rgb.mean(2)<215)&(np.ptp(rgb,axis=2)<65)
 if metal.sum()<15:raise ValueError('Ink isolation lost the actual metal')
 return out,keep,metal
def place(a,metal,target,scale):
 y,x=np.where(metal);ty,tx=np.where(target);sourcecenter=np.array([x.mean(),y.mean()]);center=np.array([tx.mean(),ty.mean()]);size=round(512*scale)
 scaled=Image.fromarray(a).resize((size,size),Image.Resampling.LANCZOS);offset=np.rint(center-sourcecenter*scale).astype(int);out=Image.new('RGBA',(512,512));out.alpha_composite(scaled,tuple(offset))
 return np.array(out),{'source_actual_metal_centroid_native512':sourcecenter.tolist(),'target_guide_metal_centroid_native512':center.tolist(),'uniform_complete_component_scale':scale,'scale_applied_to_all7phases':True,'paste_scaled_canvas_xy_native512':offset.tolist(),'reflection':False,'rotation_deg':0,'bone_fit':False,'limits':'Source scale and location corrected;viewpoint still requires actual visual review.'}
