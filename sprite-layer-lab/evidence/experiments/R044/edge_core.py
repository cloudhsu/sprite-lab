"""Explicit native-grid cloth RGB transfer. Alpha and geometry are immutable."""
import numpy as np

def select(source):
    a=np.asarray(source)
    if a.dtype!=np.uint8 or a.shape!=(1254,1254,4):raise ValueError('Expected native1254 uint8 RGBA')
    rgb=a[:,:,:3].astype(np.int16);alpha=a[:,:,3]
    roi=np.zeros(alpha.shape,dtype=bool);roi[594:605,530:558]=True
    target=roi&(alpha>=40)&(rgb[:,:,0]-rgb[:,:,1]>=30)&(rgb[:,:,2]-rgb[:,:,1]>=40)
    donorroi=np.zeros_like(roi);donorroi[590:601,530:558]=True
    donor=donorroi&(alpha>=240)&(rgb[:,:,0]<=rgb[:,:,1]+8)&(rgb[:,:,2]>=rgb[:,:,1]+10)&(rgb[:,:,1]>=35)&(rgb[:,:,1]<=90)&(rgb[:,:,2]<=120)&~target
    ty,tx=np.where(target);dy,dx=np.where(donor)
    if not len(ty) or not len(dy):raise ValueError('No target or same-cloth donor')
    # Row-major donor order is the declared deterministic tie break.
    distance=(ty[:,None]-dy[None,:])**2+(tx[:,None]-dx[None,:])**2
    index=np.argmin(distance,axis=1)
    mapping=np.column_stack((tx,ty,dx[index],dy[index])).astype(np.int32)
    return target,donor,mapping

def transfer(source,mapping):
    a=np.asarray(source)
    if a.dtype!=np.uint8 or a.ndim!=3 or a.shape[2]!=4:raise ValueError('Expected uint8 RGBA')
    pairs=np.asarray(mapping)
    if pairs.ndim!=2 or pairs.shape[1]!=4 or not np.issubdtype(pairs.dtype,np.integer):raise ValueError('Expected integer x,y,donorx,donory')
    if np.any(pairs<0) or np.any(pairs[:,[0,2]]>=a.shape[1]) or np.any(pairs[:,[1,3]]>=a.shape[0]):raise ValueError('Coordinates outside native canvas')
    if len(np.unique(pairs[:,:2],axis=0))!=len(pairs):raise ValueError('Duplicate target')
    if np.any(a[pairs[:,1],pairs[:,0],3]==0) or np.any(a[pairs[:,3],pairs[:,2],3]<240):raise ValueError('Transparent target or weak donor')
    result=a.copy();result[pairs[:,1],pairs[:,0],:3]=a[pairs[:,3],pairs[:,2],:3]
    assert np.array_equal(result[:,:,3],a[:,:,3])
    return result
