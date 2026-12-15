"""One bounded revision of native commands; frozen A01 is retained byte-for-byte."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
from pixel_paint import export
RUN=Path(__file__).resolve().parents[1]/'research/experiments/R002'

def main():
    source=json.loads((RUN/'drawing-A01.json').read_bytes())
    for layer in source['layers']:
        if layer['id']=='hair':
            for op in layer['operations']:
                if 'points' in op:
                    op['points']=[[x,min(y,28) if 55<=x<=73 and y>=29 else y] for x,y in op['points']]
        if layer['id']=='sword':
            for op in layer['operations']:
                if op['tool']=='polygon' and op['points']==[[40,70],[43,70],[42,79],[39,79]]:
                    op['points']=[[40,74],[43,74],[42,82],[39,82]]
                elif op['tool']=='line' and op['points']==[[41,72],[41,76]]:
                    op['points']=[[41,75],[41,79]]
                elif op['tool']=='polygon' and op['points']==[[35,78],[45,79],[46,82],[35,81]]:
                    op['points']=[[35,81],[45,82],[46,84],[35,83]]
                elif op['tool']=='line' and op['points']==[[36,79],[43,80]]:
                    op['points']=[[36,82],[43,83]]
        if layer['id']=='hands':
            for op in layer['operations']:
                if op['tool']=='polygon' and op['points']==[[83,78],[87,77],[90,80],[90,85],[88,87],[84,85],[82,82]]:
                    op['points']=[[83,78],[86,78],[87,81],[89,82],[89,85],[87,87],[85,85],[84,82],[83,83],[81,82],[81,80]]
                elif op['tool']=='polygon' and op['points']==[[84,79],[86,79],[88,81],[88,85],[85,83]]:
                    op['points']=[[84,79],[86,80],[86,82],[88,83],[87,85],[85,83],[83,81]]
                elif op['tool']=='line' and op['points']==[[85,79],[87,81],[87,83]]:
                    op['points']=[[84,80],[85,81],[87,83]]
            layer['operations'].append({'tool':'line','color':'skinLight','stage':3,'points':[[43,76],[45,77]],'width':1})
    source['id']='PIXEL-R002-NORMAL-S-A02'
    path=RUN/'drawing-A02.json'
    with path.open('x',encoding='utf-8') as f:json.dump(source,f,ensure_ascii=False,indent=2);f.write('\n')
    result=export(path,RUN/'A02')
    a=np.asarray(Image.open(RUN/'A01/final.png'));b=np.asarray(Image.open(RUN/'A02/final.png'))
    changed=np.any(a!=b,axis=2);allowed=np.zeros(changed.shape,dtype=bool)
    regions=[[50,23,77,41],[34,69,49,85],[80,75,93,89]]
    for x0,y0,x1,y1 in regions:allowed[y0:y1,x0:x1]=True
    outside=int(np.logical_and(changed,~allowed).sum())
    if outside:raise ValueError('Revision changed pixels outside declared review regions')
    for name,color in [('dark','#252b3a'),('light','#ece8dc')]:
        board=Image.new('RGBA',(512,512),color)
        with Image.open(RUN/'A02/final.png') as im:board.alpha_composite(im.resize((512,512),Image.Resampling.NEAREST))
        board.convert('RGB').save(RUN/f'A02-{name}-4x.png')
    receipt={'status':'BOUNDED_REVISION_WRITTEN','source_A01_sha256':hashlib.sha256((RUN/'drawing-A01.json').read_bytes()).hexdigest(),
      'source_A02_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'changed_pixels':int(changed.sum()),'outside_review_regions':outside,
      'regions':regions,'reason':'Astra A01: hidden eyes, pommel/bracer ambiguity, blocky empty hand',
      'generation_calls':0,'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    with (RUN/'revision-A02.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps(receipt,ensure_ascii=False))

if __name__=='__main__':main()
