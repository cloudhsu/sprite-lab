import numpy as np
def mask(cell_rgba):
 y,x=np.mgrid[:cell_rgba.shape[0],:cell_rgba.shape[1]]
 return (cell_rgba[:,:,3]>=160)&(x>260)&(x<350)&(y>365)
