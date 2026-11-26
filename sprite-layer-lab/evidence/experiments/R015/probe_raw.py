from pathlib import Path
import json,sys
import numpy as np
from PIL import Image
r=Path(__file__).resolve().parent
for name in sys.argv[1:]:
 folder=r/'attempts'/name;a=np.array(Image.open(folder/'raw.png').convert('RGBA'));print(name,'size',list(a.shape[::-1]),'alpha_hist',np.histogram(a[:,:,3],bins=[0,1,10,32,64,128,200,254,256])[0].tolist())
 inp=json.loads((folder/'inputs.json').read_text());gx,gy=inp['declared_grid'];cw=a.shape[1]//gx;ch=a.shape[0]//gy
 for i,key in enumerate(inp['frames']):
  tile=a[(i//gx)*ch:(i//gx+1)*ch,(i%gx)*cw:(i%gx+1)*cw];rows=[]
  for threshold in [32,128,200,254]:
   yy,xx=np.where(tile[:,:,3]>=threshold);rows.append([threshold,len(xx),[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)] if len(xx) else None])
  print(key,rows,'samples',tile[250,100].tolist(),tile[220,180].tolist())
