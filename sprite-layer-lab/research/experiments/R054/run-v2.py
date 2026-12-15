"""R054: frozen, zero-generation local partition-order comparison."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import copy
import hashlib
import json
import platform
import sys

import numpy as np
from PIL import Image, ImageDraw, __version__ as pillow_version

HERE = Path(__file__).resolve().parent
APP = HERE.parents[2]
ROOT = APP.parent
sys.path.insert(0, str(APP / 'tools'))
from export_locked_frame import compose_locked
from evidence_paths import relocate

BOX = (505, 570, 553, 604)  # Existing closeout seam window; not selected after B.
POINTS = ((514,595),(520,592),(525,590),(530,587),(535,585),(540,582),(546,581),(567,618))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def source(value):
    return relocate(APP / value)


def rgba(path):
    with Image.open(path) as image:
        return image.convert('RGBA')


def prepare():
    exp = APP / 'research/experiments'
    index = read(exp / 'R052/inputs/source-index.json')
    recipe_path = exp / 'R051/composites/INTEGRATED/S/F02.json'
    recipe = read(recipe_path)
    paths = {Path(__file__), APP/'tools/export_locked_frame.py', ROOT/'tools/evidence_paths.py',
             exp/'R052/inputs/source-index.json', recipe_path,
             exp/'R053/inputs/timeline-used.json',
             source(index['RIGHT512']), source(index['class512']), source(index['complete_RIGHT']),
             exp/'R016/formal-layers/R016-S-V004/F02/replacement-mask1254.png'}
    paths.update(source(layer['source']) for layer in recipe['layers'])
    for frame in range(1,9):
        paths.add(exp/f'R051/composites/INTEGRATED/S/F{frame:02}.png')
    contract = {
        'experiment_id':'R054', 'status':'FROZEN_TRIAL', 'action':'atk01', 'direction':'S',
        'frame_ids':[f'F{i:02}' for i in range(1,9)], 'target_frame':'F02',
        'hypothesis':'At the actual interleaved stack, native-canvas partitioning can reduce the sleeve resampling seam without changing placement or other phases.',
        'control':'R051 S/F02 unchanged; historical RIGHT parts cut at 512 then LANCZOS resized.',
        'treatment':'Resize the same complete 512 RIGHT once to 1254, classify by NEAREST mask, then replace only both RIGHT layers inside the pre-existing scope AND fixed seam rectangle.',
        'single_changed_factor':'partition versus resampling order inside a fixed local window',
        'fixed_window_xyxy':list(BOX), 'image_calls_budget':0, 'candidate_budget':1,
        'fixed':['all other layer bytes','layer order','paste coordinates','full canvas','all other phases','745 ms nonuniform timing'],
        'hard_checks':['source hashes unchanged','baseline exact RGBA replay','zero pixel difference outside allowed mask','other phases exact','zero guide-raster reads','all named original non-RIGHT layers unchanged'],
        'visual_checks':['line continuity','endpoints and shoulder outline','new gaps or hard boundary','light/navy/teal backgrounds','full eight-phase context'],
        'stop':'One candidate only; keep a failure without moving or enlarging the window, repainting, scaling, or retrying.',
        'interpretation':'Mechanical gates do not certify anatomy, live playback quality, or owner acceptance. No promotion of main version.',
        'bound_inputs':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(paths)],
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}
    }
    save(HERE/'contract.json',contract)
    print(json.dumps({'contract_sha256':sha(HERE/'contract-v2.json'),'inputs':len(paths),'image_calls':0}))


def execute():
    contract=read(HERE/'contract-v2.json')
    review=read(HERE/'reviews/preflight.json')
    if review['status']!='APPROVED' or review['contract_sha256']!=sha(HERE/'contract-v2.json'):
        raise ValueError('Exact existing-Astra preflight required')
    for row in contract['bound_inputs']:
        if sha(ROOT/row['path'])!=row['sha256']:
            raise ValueError('Changed input: '+row['path'])
    if (HERE/'results.json').exists() or (HERE/'composites').exists():
        raise FileExistsError('Preserve previous attempt; no rerun into this destination')
    exp=APP/'research/experiments'
    index=read(exp/'R052/inputs/source-index.json')
    original=read(exp/'R051/composites/INTEGRATED/S/F02.json')
    a, a_log=compose_locked(original,APP)
    if a.tobytes()!=rgba(exp/'R051/composites/INTEGRATED/S/F02.png').tobytes():
        raise ValueError('Baseline replay mismatch')
    complete=rgba(source(index['RIGHT512'])).resize(a.size,Image.Resampling.LANCZOS)
    if complete.tobytes()!=rgba(source(index['complete_RIGHT'])).tobytes():
        raise ValueError('Complete parent mismatch')
    classification=rgba(source(index['class512'])).convert('L')
    front=np.asarray(classification.resize(a.size,Image.Resampling.NEAREST))>0
    scope=np.asarray(rgba(exp/'R016/formal-layers/R016-S-V004/F02/replacement-mask1254.png').convert('L'))>0
    allowed=np.zeros(scope.shape,dtype=bool)
    x0,y0,x1,y1=BOX
    allowed[y0:y1,x0:x1]=True
    allowed &= scope
    for name in ('layers','masks','composites','previews','sequences'):
        (HERE/name).mkdir()
    Image.fromarray(allowed.astype('uint8')*255).save(HERE/'masks/allowed1254.png')
    Image.fromarray(front.astype('uint8')*255).save(HERE/'masks/front-class1254.png')
    b_recipe={k:copy.deepcopy(original[k]) for k in ('canvas','layers','forbidden_guide_raster_sha256','motion_reference','world_displacement') if k in original}
    b_recipe.update(id='R054-S-F02-B', baseline_recipe='research/experiments/R051/composites/INTEGRATED/S/F02.json', baseline_png_sha256=sha(exp/'R051/composites/INTEGRATED/S/F02.png'))
    for layer in b_recipe['layers']:
        if layer['id'] not in {'RIGHT-back','RIGHT-front'}:
            continue
        old=np.array(rgba(source(layer['source'])))
        new=np.array(complete)
        selected=front if layer['id']=='RIGHT-front' else ~front
        new[~selected]=0
        old[allowed]=new[allowed]
        path=HERE/f"layers/{layer['id']}-native-partition1254.png"
        Image.fromarray(old).save(path)
        layer.update(source=path.relative_to(APP).as_posix(),sha256=sha(path))
    b_recipe.update(experiment_id='R054',diagnostic_only=True,production_composite_allowed=False,
                    final_sha256=None,derivation=contract['treatment'])
    b,b_log=compose_locked(b_recipe,APP)
    a.save(HERE/'composites/A.png'); b.save(HERE/'composites/B.png')
    b_recipe.update(final_sha256=sha(HERE/'composites/B.png'), raster_reads=b_log['raster_reads'])
    save(HERE/'composites/A.json',original);save(HERE/'composites/B.json',b_recipe)
    delta=np.array(b).astype('int16')-np.array(a).astype('int16')
    changed=np.any(delta!=0,axis=2)
    if changed[~allowed].any():
        raise ValueError('Changed outside allowed mask')
    if [x['id'] for x in original['layers']]!=[x['id'] for x in b_recipe['layers']]:
        raise ValueError('Layer order changed')
    if [x['paste_xy'] for x in original['layers']]!=[x['paste_xy'] for x in b_recipe['layers']]:
        raise ValueError('Placement changed')
    if a_log['guide_raster_reads']!=0 or b_log['guide_raster_reads']!=0:
        raise ValueError('Guide raster read')
    rows={}
    for xy in POINTS:
        x,y=xy
        rows[f'{x},{y}']={'A':list(a.getpixel(xy)),'B':list(b.getpixel(xy)),
                         'in_allowed_mask':bool(allowed[y,x])}
    backgrounds={'light':'#eef2ef','navy':'#121b2a','teal':'#007f7f'}
    for label,color in backgrounds.items():
        board=Image.new('RGBA',((x1-x0)*10*2,(y1-y0)*10+30),color)
        draw=ImageDraw.Draw(board)
        for i,(name,im) in enumerate((('A split then resize',a),('B resize then split',b))):
            crop=Image.alpha_composite(Image.new('RGBA',im.size,color),im).crop(BOX)
            board.paste(crop.resize(((x1-x0)*10,(y1-y0)*10),Image.Resampling.NEAREST),(i*(x1-x0)*10,30))
            draw.text((i*(x1-x0)*10+8,8),name,fill='white' if label!='light' else 'black')
        board.save(HERE/f'previews/seam10x-{label}.png')
    board=Image.new('RGBA',(1024,540),'#121b2a')
    for i,(name,im) in enumerate((('A CONTROL',a),('B LOCAL CANDIDATE',b))):
        board.alpha_composite(im.resize((512,512),Image.Resampling.LANCZOS),(i*512,28))
        ImageDraw.Draw(board).text((i*512+10,9),name,fill='white')
    board.save(HERE/'previews/fullbody512.png')
    Image.fromarray(changed.astype('uint8')*255).save(HERE/'masks/actual-difference1254.png')
    times=[x['duration_ms'] for x in read(exp/'R053/inputs/timeline-used.json')['frames']]
    if len(times)!=8 or sum(times)!=745:
        raise ValueError('Timeline changed')
    frames=[rgba(exp/f'R051/composites/INTEGRATED/S/F{i:02}.png') for i in range(1,9)]
    sequence_checks={}
    pair_frames=[]
    for i,frame in enumerate(frames):
        pair=Image.new('RGBA',(1024,540),'#121b2a')
        for j,im in enumerate((frame,b if i==1 else frame)):
            pair.alpha_composite(im.resize((512,512),Image.Resampling.LANCZOS),(j*512,28))
        ImageDraw.Draw(pair).text((10,8),f'A CONTROL / B CANDIDATE    F{i+1:02}    {times[i]} ms',fill='white')
        pair_frames.append(pair)
    for label,seq in (('A',frames),('B',[b if i==1 else f for i,f in enumerate(frames)]),('PAIR',pair_frames)):
        preview=[im.resize((512,512),Image.Resampling.LANCZOS) for im in seq] if label!='PAIR' else seq
        path=HERE/f'sequences/{label}-once.apng'
        preview[0].save(path,save_all=True,append_images=preview[1:],duration=times,loop=1,disposal=0,blend=0)
        with Image.open(path) as decoded:
            if decoded.n_frames!=8 or decoded.info['loop']!=1:
                raise ValueError('Animation packaging mismatch')
            for i,im in enumerate(preview):
                decoded.seek(i)
                if decoded.info['duration']!=times[i] or decoded.convert('RGBA').tobytes()!=im.tobytes():
                    raise ValueError('Animation exposure mismatch')
        sequence_checks[label]={'exposures':8,'duration_ms':745,'rgba_and_timing':'PASS'}
    if not all(sha(ROOT/r['path'])==r['sha256'] for r in contract['bound_inputs']):
        raise ValueError('Input changed during execution; no PASS receipt')
    result={'experiment_id':'R054','completed_at_utc':datetime.now(timezone.utc).isoformat(),
            'python':platform.python_version(),'pillow':pillow_version,'numpy':np.__version__,
            'generation_calls':0,'new_raws':0,'control_frames':1,'candidate_frames':1,
            'new_direction_production':0,'new_layers':2,'independent_cases':1,
            'allowed_pixels':int(allowed.sum()),'rgba_changed_pixels':int(changed.sum()),
            'outside_allowed_difference':int(changed[~allowed].sum()),
            'alpha_increased_pixels':int((delta[:,:,3]>0).sum()),'alpha_decreased_pixels':int((delta[:,:,3]<0).sum()),
            'points':rows,'sequence_checks':sequence_checks,
            'input_hashes_rechecked':all(sha(ROOT/r['path'])==r['sha256'] for r in contract['bound_inputs']),
            'hard_checks':'PASS','guide_raster_reads':0,
            'ai_visual_review':'PENDING','live_playback_quality':'UNKNOWN',
            'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    save(HERE/'results.json',result)
    save(HERE/'checks/read-log.json',{'A':a_log,'B':b_log})
    print(json.dumps({k:v for k,v in result.items() if k not in {'points','sequence_checks'}},ensure_ascii=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare',action='store_true')
    args=parser.parse_args()
    prepare() if args.prepare else execute()
