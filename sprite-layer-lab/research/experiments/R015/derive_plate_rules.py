"""Geometry bounds are search seeds only; masks use actual silver BODY pixels."""
from pathlib import Path
import json,sys
import numpy as np
r=Path(__file__).resolve().parent;d=sys.argv[1];rules={}
for i in range(1,8):
 key=f'F{i:02}';mesh=json.loads((r/f'model/shared/{key}-mesh.json').read_text());part=next(m for m in mesh['parts'] if m['name']=='R_SHOULDER_ARMOR');data=np.load(r/f'guides/{d}/{key}/depth-ids.npz');y,x=np.where(data['body_ids']==part['id'])
 if len(x)<4:continue
 box=[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)];rules[key]={'roi':[max(0,box[0]-12),max(0,box[1]-12),min(512,box[2]+12),min(512,box[3]+12)],'seed_xy':[(box[0]+box[2])/2,(box[1]+box[3])/2],'mode':'whole_actual_plate','guide_bbox_search_seed_only':box}
out=r/f'contracts/visibility-{d}-shoulder-v1.json';assert not out.exists();out.write_text(json.dumps({'status':'TRIAL_REQUIRES_ACTUAL_COMPOSITE_REVIEW','direction':d,'policy':'Whole actual gray plate+1px ink contour covers source sleeve root,as SE/NE successful trial;guideRGBnevercopied','frames':rules,'limits':'Guidepartbboxsearchseedonly;BODYmaterialmaskcanmisclassifygrayhair,visuallyverify'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(d,json.dumps(rules))
