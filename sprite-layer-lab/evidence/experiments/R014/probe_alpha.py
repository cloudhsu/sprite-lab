from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image
r=Path(__file__).resolve().parent
raw=r/'attempts/R014-NW-BODY-ATLAS-A01/raw.png'
a=np.array(Image.open(raw).convert('RGBA'));report={'raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'size':list(Image.open(raw).size),'samples':[],'thresholds':{}}
for x,y in [(0,0),(250,200),(250,230),(240,270),(250,310),(180,250),(160,250),(140,250),(120,250),(100,250),(250,430),(250,450),(300,430)]:
 report['samples'].append({'xy':[x,y],'RGBA':a[y,x].tolist()})
for cutoff in [1,10,32,64,96,128,160,192,200,220,230,240,250,253,254,255]:
 m=a[:512,:512,3]>=cutoff;ys,xs=np.where(m)
 report['thresholds'][str(cutoff)]={'pixels':int(m.sum()),'bbox':[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)] if len(xs) else None}
(r/'checks/BODY-A01-alpha-probe.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report))
