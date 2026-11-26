"""Exact R015 bounded RGB rejoin rule; standalone pure helper, no old-round writes."""
import numpy as np
def rejoin(a):
 out=a.copy();rgb=a[:,:,:3].astype('int16');excess=np.minimum(rgb[:,:,0],rgb[:,:,2])-rgb[:,:,1]
 bad=(a[:,:,3]>0)&(excess>25)&(rgb[:,:,0]>60)&(rgb[:,:,2]>60);good=(a[:,:,3]>=160)&(excess<=15);mappings=[];unresolved=[]
 for y,x in np.argwhere(bad):
  candidates=[]
  for dy in range(-4,5):
   for dx in range(-4,5):
    qy,qx=int(y+dy),int(x+dx)
    if not(0<=qy<a.shape[0] and 0<=qx<a.shape[1]) or not good[qy,qx]:continue
    delta=abs(int(rgb[qy,qx,1])-int(rgb[y,x,1]));candidates.append((dx*dx+dy*dy+min(delta,48)*.015,qy,qx))
  if not candidates:unresolved.append([int(x),int(y)]);continue
  _,qy,qx=min(candidates);out[y,x,:3]=a[qy,qx,:3];mappings.append({'destination_xy':[int(x),int(y)],'source_xy':[qx,qy],'source_RGB':a[qy,qx,:3].tolist(),'alpha_kept':int(a[y,x,3])})
 changed=np.any(a!=out,axis=2);assert not (changed&~bad).any();assert np.array_equal(a[:,:,3],out[:,:,3])
 return out,changed,{'rule':'R015 bounded same-component RGB copy, magenta excess>25, nearest clean pixel within4px;alpha unchanged','modified_pixels':int(changed.sum()),'flagged_pixels':int(bad.sum()),'mappings':mappings,'unresolved_xy':unresolved}
