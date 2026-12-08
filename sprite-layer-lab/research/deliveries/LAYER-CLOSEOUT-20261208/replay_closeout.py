"""Read-only Layer diagnostic. Write only to a new runtime output directory."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, __version__ as pillow_version

APP = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(APP/'tools'))
from export_locked_frame import compose_locked
from evidence_paths import relocate

EXP = APP/'research/experiments'
POINTS = ((514,595),(540,582),(546,581),(567,618))
LINE = ((520,592),(525,590),(530,587),(535,585),(540,582))
BOX = (505,570,553,604)
SIZES = (512,128,96,64)  # square canvas sizes, not character heights
DIRECTIONS = ('E','N','NE','NW','S','SE','SW','W')
BASE = '681cd2840ba44cf96bd6eee040131d76652da763'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def rgba(p):
    with Image.open(p) as im:
        return im.convert('RGBA')


def array(im):
    return np.asarray(im)


def path(value):
    return relocate(APP/value)


def metric(a, b, box=None):
    if box:
        a, b = a.crop(box), b.crop(box)
    d = array(a).astype(np.int16)-array(b).astype(np.int16)
    alpha = d[:,:,3]
    different = np.any(d!=0,axis=2)
    visible = (array(a)[:,:,3]!=0) | (array(b)[:,:,3]!=0)
    return dict(rgba_diff_pixels=int(different.sum()), visible_rgba_diff_pixels=int((different & visible).sum()),
                alpha_deficit_pixels=int((alpha<0).sum()), alpha_excess_pixels=int((alpha>0).sum()),
                absolute_alpha_error=int(np.abs(alpha).sum()),
                max_absolute_alpha_error=int(np.abs(alpha).max()))


def flatten(im, color):
    return Image.alpha_composite(Image.new('RGBA',im.size,color),im)


def combine(*images):
    out=Image.new('RGBA',images[0].size)
    for im in images:
        out.alpha_composite(im)
    return out


def split(im, front):
    p = array(im)
    return [Image.fromarray(np.where(m[:,:,None],p,0)) for m in (~front,front)]


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    dest=args.output.resolve()
    if not dest.is_relative_to((APP/'runtime').resolve()) or dest == (APP/'runtime').resolve():
        raise ValueError('Use a new directory below sprite-layer-lab/runtime')
    dest.mkdir(parents=True)
    frozen = []
    splits = {}
    expected = [(d, f'F{i:02}') for d in DIRECTIONS for i in range(1,9)]
    recipes = [EXP/f'R051/composites/INTEGRATED/{d}/{f}.json' for d,f in expected]
    recipes.append(EXP/'R053/composites/CANDIDATE.json')
    for p in recipes:
        im, log = compose_locked(read(p), APP)
        control_file = p.with_suffix('.png')
        buf=io.BytesIO(); im.save(buf, format='PNG')
        delta=metric(im,rgba(control_file))
        assert log['guide_raster_reads']==0
        frozen.append({'recipe':p.relative_to(APP).as_posix(),'recipe_sha256':sha(p.read_bytes()),
                       'reference_png_sha256':sha(control_file.read_bytes()),
                       'replay_png_sha256':sha(buf.getvalue()),'rgba_diff_pixels':delta['rgba_diff_pixels'],
                       'guide_raster_reads':0})
    idx=read(EXP/'R052/inputs/source-index.json')
    control_recipe = read(path(idx['recipe']))
    a, _ = compose_locked(control_recipe, APP)
    assert metric(a,rgba(EXP/'R053/composites/CONTROL.png'))['rgba_diff_pixels']==0
    with Image.open(EXP/'R053/masks/sleeve-interior-band1254.png') as m:
        mask=np.asarray(m)>0
    observed={}
    for pt in POINTS:
        x,y=pt
        contributors=[{'id':l['id'],'rgba':list(rgba(path(l['source'])).getpixel(pt))}
                      for l in control_recipe['layers']]
        without = {}
        for i,l in enumerate(control_recipe['layers']):
            if not contributors[i]['rgba'][3]:
                continue
            alt={**control_recipe,'layers':[k for j,k in enumerate(control_recipe['layers']) if j!=i]}
            om,_=compose_locked(alt,APP)
            without[l['id']]=list(om.getpixel(pt))
        observed[f'{x},{y}']={'protected_outside_R053_mask':not bool(mask[y,x]),
                              'baseline_rgba':list(a.getpixel(pt)), 'contributors':contributors,
                              'omission_pixel_rgba':without}
    src = path(idx['RIGHT512']); cls = path(idx['class512']); complete_file = path(idx['complete_RIGHT'])
    native = rgba(src)
    with Image.open(cls) as m:
        mask512=m.convert('L').point(lambda v:255 if v else 0)
    resizing=lambda im: im.resize((1254,1254),Image.Resampling.LANCZOS)
    full=resizing(native)
    assert metric(full,rgba(complete_file))['rgba_diff_pixels']==0
    a_left,a_right=[resizing(im) for im in split(native,array(mask512)>0)]
    upstream=src.parent
    assert metric(a_left,rgba(upstream/'RIGHT-back-export1254.png'))['rgba_diff_pixels']==0
    assert metric(a_right,rgba(upstream/'RIGHT-front-export1254.png'))['rgba_diff_pixels']==0
    old=combine(a_left,a_right)
    b_left,b_right=split(full,array(mask512.resize(full.size,Image.Resampling.NEAREST))>0)
    new=combine(b_left,b_right)
    for label,image in [('A_split_then_resize',old),('B_resize_then_split',new)]:
        splits[label]={'whole_parent':metric(image,full),'seam_window':metric(image,full,BOX),
                       'line_alpha':[image.getpixel(pt)[3] for pt in LINE]}
    splits['unsplit_parent_line_alpha']=[full.getpixel(pt)[3] for pt in LINE]
    splits['source_sha256']={'parent512':sha(src.read_bytes()),'classifier512':sha(cls.read_bytes()),
                              'complete1254':sha(complete_file.read_bytes())}
    splits['composition_scope']='RIGHT only; branches adjacent, no BODY/armour/socket in between'
    baseline=[rgba(EXP/f'R051/composites/INTEGRATED/S/F{i:02}.png') for i in range(1,9)]
    candidate=baseline.copy()
    candidate[1]=rgba(EXP/'R053/composites/CANDIDATE.png')
    diff=np.any(array(baseline[1])!=array(candidate[1]),axis=2)
    assert np.array_equal(mask,diff) and int(diff.sum())==65
    source_timeline=EXP/'R053/inputs/timeline-used.json'
    times=[f['duration_ms'] for f in read(source_timeline)['frames']]
    assert len(times)==8 and sum(times)==745
    sizes={}
    for side in SIZES:
        sizes[str(side)]={}
        for bg in ('#eef2ef','#121b2a','#007f7f'):
            def preview(im):
                return flatten(im,bg).resize((side,side),Image.Resampling.LANCZOS)
            groups=dict(A=[preview(im) for im in baseline],B=[preview(im) for im in candidate])
            check=[metric(x,y) for x,y in zip(groups['A'],groups['B'])]
            assert [i+1 for i,d in enumerate(check) if d['rgba_diff_pixels']]==[2]
            sizes[str(side)][bg]=check[1]['rgba_diff_pixels']
            if side==512 and bg=='#007f7f':
                for group, frames in groups.items():
                    p=dest/f'{group}-atk01-S-745ms.png'
                    frames[0].save(p,save_all=True,append_images=frames[1:],duration=times,loop=1,disposal=0,blend=0)
                    with Image.open(p) as decoded:
                        assert decoded.n_frames==8 and decoded.info['loop']==1
                        for i, frame in enumerate(frames):
                            decoded.seek(i)
                            assert decoded.info['duration']==times[i] and decoded.convert('RGBA').tobytes()==frame.tobytes()
                pair=[]
                for i in range(8):
                    board=Image.new('RGBA',(1024,542),'#121b2a')
                    board.paste(groups['A'][i],(0,30))
                    board.paste(groups['B'][i],(512,30))
                    draw=ImageDraw.Draw(board)
                    draw.text((8,9),f'A  R051   F{i+1:02} / {times[i]} ms',fill='white')
                    draw.text((520,9),f'B  R053 F02 only   F{i+1:02} / {times[i]} ms',fill='white')
                    pair.append(board)
                paired=dest/'sprite-layer-south-comparison.png'
                pair[0].save(paired,save_all=True,append_images=pair[1:],duration=times,loop=1,disposal=0,blend=0)
                with Image.open(paired) as im:
                    assert im.n_frames==8 and im.info['loop']==1
                    for i,board in enumerate(pair):
                        im.seek(i)
                        assert im.info['duration']==times[i] and im.convert('RGBA').tobytes()==board.tobytes()
    report={'evidence_base_commit':BASE,'author_acceptance':'NOT_REVIEWED',
            'pillow':pillow_version,'numpy':np.__version__,'image_generation_calls':0,'new_art_candidates':0,
            'replay':{'count':len(frozen),'rgba_equal':sum(x['rgba_diff_pixels']==0 for x in frozen),
                      'encoded_png_equal':sum(x['reference_png_sha256']==x['replay_png_sha256'] for x in frozen),
                      'rows':frozen},
            'L01_existing_protected_points':observed,
            'L02_existing_right_parent':splits,
            'L03_full_south_diagnostic':{'frame_durations_ms':times,'total_ms':sum(times),'num_plays':1,
                     'reference_R053_mask_pixels':65,'only_native_changed_phase':'F02',
                     'canvas_side_rgba_diff_pixels_by_background':sizes,
                     'baseline_png_sha256':[sha((EXP/f'R051/composites/INTEGRATED/S/F{i:02}.png').read_bytes()) for i in range(1,9)],
                     'candidate_F02_sha256':sha((EXP/'R053/composites/CANDIDATE.png').read_bytes()),
                     'subjective_1x':'NOT_REVIEWED','game_engine_validation':'NOT_RUN'}}
    (dest/'results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({'replay':{k:v for k,v in report['replay'].items() if k!='rows'},'split':splits,'preview':sizes},ensure_ascii=False))

if __name__=='__main__':
    main()
