"""Fixed-canvas resampling experiment. No generation, author-source writes or recentering."""
from pathlib import Path
import argparse
import hashlib
import importlib.metadata
import json
import platform
import sys
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont

APP = Path(__file__).resolve().parents[1]
ROOT = APP.parent
RUN = APP / 'research/experiments/R001'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError('Frozen destination exists: ' + str(path))
    path.write_bytes(data)


def write_json(path, value):
    put(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode())


def prepare():
    import pyxel
    catalog = ROOT / 'sprite-pose-lab/viewer/catalog.json'
    seq = next(x for x in json.loads(catalog.read_bytes())['sequences'] if x['id'] == 'ATLAS-W-P011')
    rows = []
    for frame in seq['directions']['W']['frames']:
        source = (ROOT/'sprite-pose-lab/viewer'/frame['raw']).resolve()
        # Only this inventoried, read-only historical reference is resolved.
        source = Path(str(source).replace('sprite-pose-lab\\evidence\\', 'sprite-pose-lab\\research\\'))
        if sha(source) != frame['sha256']:
            raise ValueError('Source hash differs from catalog')
        with Image.open(source) as im:
            if im.size != (418, 418):
                raise ValueError('Source canvas changed')
        rows.append({'id': frame['id'], 'path': source.relative_to(ROOT).as_posix(),
                     'sha256': sha(source), 'duration_ms': frame['duration_ms'],
                     'source_canvas': [418,418], 'target_canvas': [128,128],
                     'logical_draw_size': [128,128], 'display_scale': 3,
                     'decision': 'DERIVED_DOWNSAMPLE',
                     'reuse': 'F01 intentional byte equivalent' if frame['id']=='F08' else None,
                     'source_status': 'Historical selected candidate, not native pixel art',
                     'runtime_limit': 'Desktop headless Pyxel only; device/collision not evaluated'})
    palette = list(pyxel.colors)
    if len(palette) != 16:
        raise ValueError('Expected default 16-color palette')
    contract = {
        'id':'PIXEL-R001', 'date':'2026-12-15', 'lab_id':'pixel',
        'question':'What changes when only the downsampling filter changes before the same palette mapping?',
        'hypothesis':'NEAREST preserves hard samples but may disconnect thin blades; LANCZOS may retain coverage differently. No aesthetic winner predefined.',
        'source': {'catalog':str(catalog.relative_to(ROOT)).replace('\\','/'), 'sha256':sha(catalog),
                   'sequence':'ATLAS-W-P011', 'direction':'W', 'action':'atk01',
                   'known_limits':['F03 to F04 source foot-height change 21px','source alpha fringes retained in provenance',
                                   'F08 intentionally reuses F01; not an eighth independent image']},
        'frames':rows, 'changed_factor':'Pillow whole-canvas resize filter NEAREST vs LANCZOS',
        'fixed':{'target':[128,128], 'scale':128/418, 'pivot':[64,112],
                 'pivot_meaning':'Nominal world anchor, source point [209,365.75]; not measured sole contact',
                 'ground_y':112, 'ground_meaning':'Nominal reference only; does not certify foot contact',
                 'palette_rgb':palette, 'transparent_index':0, 'visible_indices':list(range(1,16)),
                 'alpha_threshold':128, 'dithering':False,
                 'color_distance':'Squared Euclidean RGB in sRGB code values; fixed for both, not perceptual',
                 'alignment':'Uniform whole canvas 418->128; no per-frame translation, crop, flip or scale',
                 'timing_ms':[x['duration_ms'] for x in rows], 'cycle_ms':sum(x['duration_ms'] for x in rows)},
        'budget':{'api_calls':0,'new_ai_images':0,'source_exposures':8,'variants':2,'derived_frames':16,'retries':0},
        'checks':['source SHA before/after','fixed canvas and palette','binary alpha and reserved transparency',
                  'F08/F01 equivalence','two-background composites','native Pyxel headless framebuffer',
                  '745ms nonuniform timeline; browser integer display scaling'],
        'stop':'Any source hash change, frozen output collision, or invalid palette stops; no automatic retries.',
        'acceptance':{'mechanical':'Checks can pass independently of visual quality',
                      'aesthetic':'Owner decision required; NOT_REVIEWED',
                      'anatomy_hidden_grip':'UNKNOWN; conversion cannot reconstruct hidden geometry'},
        'environment':{'python':platform.python_version(),'Pillow':importlib.metadata.version('Pillow'),
                       'numpy':np.__version__,'pyxel':importlib.metadata.version('pyxel'),
                       'runner_sha256':sha(Path(__file__))},
    }
    write_json(RUN/'contract.json', contract)
    print(json.dumps({'prepared':contract['id'],'contract_sha256':sha(RUN/'contract.json')}))


def quantize(rgba, palette, threshold=128):
    pixels = np.asarray(rgba, dtype=np.int32)
    colors = np.array([[(c>>16)&255,(c>>8)&255,c&255] for c in palette[1:]],dtype=np.int32)
    distances = ((pixels[:,:,:3,None] - colors.T[None,None,:,:])**2).sum(axis=2)
    indices = (np.argmin(distances,axis=2)+1).astype(np.uint8)
    indices[pixels[:,:,3] < threshold] = 0
    out = Image.fromarray(indices)
    flat = [part for c in palette for part in [(c>>16)&255,(c>>8)&255,c&255]]
    out.putpalette(flat+[0]*(768-len(flat)))
    out.info['transparency']=0
    return out


def measure(im):
    a = np.asarray(im.convert('RGBA'))[:,:,3] > 0
    ys,xs = np.where(a)
    return {'visible_pixels':int(a.sum()),'bbox':list(map(int,[xs.min(),ys.min(),xs.max()+1,ys.max()+1])) if len(xs) else None,
            'visible_palette_indices':sorted(int(x) for x in np.unique(np.asarray(im)) if x),
            'binary_alpha':set(np.unique(np.asarray(im.convert('RGBA'))[:,:,3])).issubset({0,255})}


def execute():
    start=time.perf_counter()
    c=json.loads((RUN/'contract.json').read_bytes())
    if c['environment']['runner_sha256']!=sha(Path(__file__)):
        raise ValueError('Runner changed after contract')
    for row in c['frames']:
        if sha(ROOT/row['path'])!=row['sha256']:
            raise ValueError('Input changed')
    if (RUN/'result.json').exists() or (RUN/'variants').exists():
        raise FileExistsError('Experiment already executed; create a new round')
    records=[]; all_images={}
    for name,method in [('A_NEAREST',Image.Resampling.NEAREST),('B_LANCZOS',Image.Resampling.LANCZOS)]:
        frames=[];all_images[name]=[]
        for row in c['frames']:
            with Image.open(ROOT/row['path']) as source:
                rgba=source.convert('RGBA').resize(tuple(c['fixed']['target']),method)
            im=quantize(rgba,c['fixed']['palette_rgb'])
            path=RUN/'variants'/name/(row['id']+'.png');path.parent.mkdir(parents=True,exist_ok=True)
            im.save(path,transparency=0)
            stat=measure(im)
            frames.append({**row,'output':path.relative_to(APP).as_posix(),'output_sha256':sha(path),**stat})
            all_images[name].append(im.convert('RGBA'))
        records.append({'id':name,'frames':frames,
                        'F08_equals_F01':frames[0]['output_sha256']==frames[7]['output_sha256']})
    # Source vs derived images on contrasting scene backgrounds, all phases.
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',18)
    for bgname,bg in [('dark','#252b3a'),('light','#ece8dc')]:
        board=Image.new('RGB',(8*160,3*182),bg);d=ImageDraw.Draw(board)
        color='#dddddd' if bgname=='dark' else '#333333'
        for i,row in enumerate(c['frames']):
            with Image.open(ROOT/row['path']) as src:
                im=src.convert('RGBA').resize((128,128),Image.Resampling.LANCZOS)
            imgs=[im,all_images['A_NEAREST'][i],all_images['B_LANCZOS'][i]]
            for j,im in enumerate(imgs):
                x=i*160+16;y=j*182+28;board.paste(im,(x,y),im)
                d.line((x,y+112,x+128,y+112),fill='#587a73')
                d.text((x,y+132),['Source','A nearest','B lanczos'][j]+' '+row['id'],font=font,fill=color)
        board.save(RUN/('contact-'+bgname+'.png'))
    deltas=[]
    for i,row in enumerate(c['frames']):
        a=np.asarray(all_images['A_NEAREST'][i]);b=np.asarray(all_images['B_LANCZOS'][i])
        deltas.append({'frame':row['id'],'different_rgba_pixels':int(np.any(a!=b,axis=2).sum()),
                       'alpha_coverage_xor_pixels':int(np.logical_xor(a[:,:,3]>0,b[:,:,3]>0).sum())})
    unchanged=all(sha(ROOT/x['path'])==x['sha256'] for x in c['frames'])
    result={'id':c['id'],'contract_sha256':sha(RUN/'contract.json'),'variants':records,'differences':deltas,
            'counts':{'api_calls':0,'new_ai_images':0,'source_exposures':8,'unique_source_hashes':len({x['sha256'] for x in c['frames']}),
                      'derived_frames':16,'new_directions':0,'conversion_variants':2},
            'source_hashes_unchanged':unchanged,'conversion_elapsed_seconds':round(time.perf_counter()-start,6),
            'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'},
            'anatomy_and_native_pixel_art_quality':'NOT_EVALUATED',
            'conclusion':'Measured coverage/color differences only; no superiority or reconstruction claim.'}
    write_json(RUN/'result.json',result)
    write_json(APP/'viewer/data.json',{'id':c['id'],'fixed':c['fixed'],'variants':records,
        'contract':'../research/experiments/R001/contract.json','result':'../research/experiments/R001/result.json'})
    print(json.dumps({'executed':c['id'],'derived_frames':16,'unchanged_sources':unchanged}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','execute']);args=p.parse_args()
    (prepare if args.mode=='prepare' else execute)()
