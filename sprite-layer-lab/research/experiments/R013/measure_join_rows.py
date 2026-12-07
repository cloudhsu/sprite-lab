from pathlib import Path
import json
import numpy as np
from PIL import Image
r=Path(__file__).resolve().parent
paths={'old':r.parent/'R008/composites/R008-V002/NW-F05.png','V1':r/'composites/R013-V001/NW-F05.png','V2':r/'composites/R013-V002/NW-F05.png'}
arrays={k:np.asarray(Image.open(v).convert('RGBA')) for k,v in paths.items()};rows=[]
for y in range(890,923):
 row={'y':y}
 for label,a in arrays.items():
  xs=np.flatnonzero(a[y,640:745,3]>128)+640
  row[label]=[int(xs[0]),int(xs[-1])] if xs.size else None
 rows.append(row)
(r/'checks/rear-join-alpha-rows.json').write_text(json.dumps({'alpha_threshold':128,'rows':rows},indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows))
