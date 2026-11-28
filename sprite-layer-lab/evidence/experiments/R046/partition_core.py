"""Binary original-RGBA ownership partition; never repaint or multiply alpha."""
import numpy as np

def partition(source,mask):
    a=np.asarray(source);m=np.asarray(mask)
    if a.dtype!=np.uint8 or a.ndim!=3 or a.shape[2]!=4:raise ValueError('Expected uint8 RGBA')
    if m.dtype!=np.uint8 or m.shape!=a.shape[:2] or not set(np.unique(m))<={0,255}:raise ValueError('Expected same-size binary0/255 uint8 mask')
    take=m==255;remaining=a.copy();part=np.zeros_like(a);part[take]=a[take];remaining[take]=0
    assert np.array_equal(remaining.astype('uint16')+part.astype('uint16'),a.astype('uint16'))
    return remaining,part
