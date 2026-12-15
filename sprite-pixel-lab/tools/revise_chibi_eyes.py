"""Separate Q-portrait revision: dark pupil clusters, native pixels, unchanged surrounding art."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
from pixel_paint import export
RUN=Path(__file__).resolve().parents[1]/'research/experiments/R003'

def main():
    s=json.loads((RUN/'drawing-A01.json').read_bytes());s['id']='PIXEL-R003-CHIBI-S-A02'
    # Finishing layer is explicitly restricted to the visible eye interiors.
    s['layers'].append({'id':'pupil-finishing','kind':'body','operations':[
        {'tool':'line','color':'ink','stage':3,'points':[[58,65],[58,67]],'width':1},
        {'tool':'line','color':'ink','stage':3,'points':[[70,65],[70,67]],'width':1},
        {'tool':'pixels','color':'metalHi','stage':3,'points':[[58,64],[70,64]]}]})
    path=RUN/'drawing-A02.json'
    with path.open('x',encoding='utf-8') as f:json.dump(s,f,ensure_ascii=False,indent=2);f.write('\n')
    export(path,RUN/'A02')
    a=np.asarray(Image.open(RUN/'A01/final.png'));b=np.asarray(Image.open(RUN/'A02/final.png'));changed=np.any(a!=b,axis=2)
    allowed=np.zeros(changed.shape,dtype=bool);allowed[63:69,53:62]=True;allowed[63:69,67:76]=True
    if np.any(changed&~allowed):raise ValueError('Pupil edit affected other art')
    for name,color in [('dark','#252b3a'),('light','#ece8dc')]:
        board=Image.new('RGBA',(512,512),color)
        with Image.open(RUN/'A02/final.png') as im:board.alpha_composite(im.resize((512,512),Image.Resampling.NEAREST))
        board.convert('RGB').save(RUN/f'A02-{name}-4x.png')
    r={'status':'EYE_ONLY_REVISION','changed_pixels':int(changed.sum()),'outside_eye_regions':0,
       'source_A01_sha256':hashlib.sha256((RUN/'drawing-A01.json').read_bytes()).hexdigest(),
       'source_A02_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'generation_calls':0,
       'reason':'Astra A01: white eye interiors lacked directional dark pupil clusters',
       'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    with (RUN/'revision-A02.json').open('x',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps(r,ensure_ascii=False))

if __name__=='__main__':main()
