"""Collect the completed R040 batch byte-for-byte and prepare blinded static review."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import random
import statistics

import numpy as np
from PIL import Image,ImageDraw

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
WORK=Path('D:/Cloud/sprite-lab-worktrees/action-inventory-20261209/sprite-pose-lab/research/experiments/R040')


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_bytes())
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8',newline='\n') as out:
        json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')


def copy_new(source,dest):
    data=source.read_bytes()
    if dest.exists():
        if dest.read_bytes()!=data:raise ValueError('Preserve existing artifact: '+str(dest))
        return False
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as out:out.write(data)
    if sha(source)!=sha(dest):raise ValueError('Custody mismatch')
    return True


def checker(size):
    image=Image.new('RGBA',size,'#cbd9d4');draw=ImageDraw.Draw(image)
    for y in range(0,size[1],20):
        for x in range(0,size[0],20):
            if (x//20+y//20)%2:draw.rectangle((x,y,x+19,y+19),fill='#eef2ef')
    return image


def main():
    if (HERE/'measurements.json').exists():raise FileExistsError('Keep completed analysis')
    batch=read(WORK/'batch-result.json')
    packet=read(WORK/'packet-v2.json')
    for bound in packet['bound_inputs']:
        if sha(Path(bound['path']))!=bound['sha256']:raise ValueError('Changed execution input')
    if sha(Path(packet['parent_hold_path']))!=packet['parent_hold_sha256']:
        raise ValueError('Parent hold not restored')
    copied=[]
    for source in sorted(WORK.rglob('*')):
        if source.is_file() and '__pycache__' not in source.parts:
            destination=HERE/source.relative_to(WORK)
            is_new=copy_new(source,destination)
            copied.append({'path':destination.relative_to(ROOT).as_posix(),'sha256':sha(destination),
                           'new_file':is_new,'source':str(source)})
    rows=[]
    for job in packet['jobs']:
        folder=HERE/'attempts'/job['job_id']
        if not (folder/'result.json').exists():continue
        result=read(folder/'result.json')
        row={'job_id':job['job_id'],'case':job['case'],'model':job['model'],'replicate':job['replicate'],
             'execution_status':result['status'],'elapsed_wall_seconds':result['elapsed_wall_seconds'],
             'cli_reported_edit_seconds':result.get('cli_reported_edit_seconds'),
             'raw_path':(folder/'raw.png').relative_to(ROOT).as_posix() if (folder/'raw.png').exists() else None}
        if row['raw_path']:
            raw=folder/'raw.png'
            with Image.open(raw) as im:
                im.load();alpha=np.asarray(im.convert('RGBA'))[:,:,3]
                border=np.zeros(alpha.shape,dtype=bool);border[[0,-1],:]=True;border[:,[0,-1]]=True
                row['mechanical']={'format':im.format,'size':list(im.size),'mode':im.mode,
                    'sha256':sha(raw),'alpha_extrema':[int(alpha.min()),int(alpha.max())],
                    'fully_transparent_pixels':int((alpha==0).sum()),'nonzero_alpha_pixels':int((alpha>0).sum()),
                    'border_alpha16_pixels':int(((alpha>=16)&border).sum()),
                    'alpha16_bbox':Image.fromarray((alpha>=16).astype('uint8')*255).getbbox(),
                    'png':'PASS' if im.format=='PNG' else 'FAIL',
                    'size_check':'PASS' if im.size==(1024,1024) else 'FAIL',
                    'native_alpha':'PASS' if (alpha==0).any() and (alpha>0).any() else 'FAIL',
                    'limits':'Alpha presence and bounds do not certify clean edges, correct anatomy or guide following.'}
        rows.append(row)
    summaries=[]
    for model in ('gpt-image-2.6-sunburst','gpt-image-2.6-flare'):
        group=[r for r in rows if r['model']==model]
        times=[r['elapsed_wall_seconds'] for r in group]
        summaries.append({'requested_model':model,'planned':6,'executed':len(group),
            'image_returns':sum(r['execution_status']=='API_IMAGE_RETURNED' for r in group),
            'seconds':{'sum':round(sum(times),3),'median':statistics.median(times),
                       'min':min(times),'max':max(times)} if times else None,
            'mechanical_failures':sum(any(r.get('mechanical',{}).get(k)=='FAIL' for k in ('png','size_check','native_alpha')) for r in group)})
    save(HERE/'custody.json',{'completed_at_utc':datetime.now(timezone.utc).isoformat(),
        'policy':'Copy exact bytes; keep worker originals and existing records; no output resizing or cleanup.',
        'files':copied})
    save(HERE/'measurements.json',{'batch':batch,'rows':rows,'per_model':summaries,
        'provider_returned_model':'UNKNOWN','http_attempts':'UNKNOWN','usage_tokens':None,'actual_cost_usd':None,
        'independent_case_count':2,'replicates_per_case_per_model':3,
        'AI_review':'PENDING','owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    candidates=[r for r in rows if r.get('raw_path')]
    random.Random(20261215).shuffle(candidates)
    (HERE/'review-images').mkdir();(HERE/'previews').mkdir()
    key=[];review=[]
    for index,row in enumerate(candidates,1):
        code=f'C{index:02}'
        alias=HERE/f'review-images/{code}.png';copy_new(ROOT/row['raw_path'],alias)
        key.append({'blind_id':code,'job_id':row['job_id'],'case':row['case'],'model':row['model']})
        review.append({'blind_id':code,'case':row['case'],'image':alias.relative_to(ROOT).as_posix(),'sha256':sha(alias)})
    for case in ('SE-F05','W-F01'):
        selected=[x for x in review if x['case']==case]
        board=Image.new('RGBA',(1536,1116),'#13222d');draw=ImageDraw.Draw(board)
        draw.text((16,12),f'{case} / {len(selected)} raw candidates / identical 512 preview scale',fill='white')
        for n,item in enumerate(selected):
            x=(n%3)*512;y=(n//3)*536+40
            with Image.open(ROOT/item['image']) as im:small=im.convert('RGBA').resize((512,512),Image.Resampling.LANCZOS)
            background=checker((512,512));background.alpha_composite(small);board.paste(background,(x,y+20))
            draw.text((x+12,y+3),item['blind_id'],fill='white')
        board.save(HERE/f'previews/{case}-blind.png')
    save(HERE/'blind-key.json',{'mapping':key,'review_labels':'No model names on reviewer boards; key withheld until verdict recorded.'})
    save(HERE/'review-packet.json',{'scope':'Independent static review; do not read blind-key/measurements/model-named folders before verdict.',
        'candidates':review,
        'guide_images':{'SE-F05':'sprite-pose-lab/research/experiments/R040/inputs/SE-F05-guide1024.png',
                        'W-F01':'sprite-pose-lab/research/experiments/R040/inputs/W-F01-guide1024.png'},
        'rubric':['visible weapon attachment to anatomical hand','SE right elbow follows bent guide',
                  'W near left hand remains empty and far right may be occluded','joint continuity',
                  'grip/blade axis','identity/style and guide-mark contamination','feet/canvas completeness'],
        'verdicts':['SUPPORTED_VISIBLE','DEFECT_VISIBLE','UNKNOWN','NOT_APPLICABLE'],
        'rule':'Occluded grip/fingers are UNKNOWN. Do not infer handedness from guide alone. No overall anatomy pass from program or AI. First-pass drafts only; n=3/cell not general success rate.',
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    print(json.dumps({'executed':len(rows),'per_model':summaries,'blind_candidates':len(review)},ensure_ascii=False))


if __name__=='__main__':main()
