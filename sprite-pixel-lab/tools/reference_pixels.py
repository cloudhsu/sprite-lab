"""R004 reference conversion and explicit local raster edits; not independent redraw."""
from pathlib import Path
import argparse
import hashlib
import json
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pixel_paint import apply_operation

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'sprite-pixel-lab/research/experiments/R004'
ARMS={'A':'PIXEL-R004-ILLUSTRATION-A01','B':'PIXEL-R004-PIXEL-B01'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def put(p,obj):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8')as s:s.write(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')


def convert(source):
    """Uniform static fit; quantize visible RGB only, preserve source raw separately."""
    im=source.convert('RGBA');alpha=im.getchannel('A');box=alpha.point(lambda a:255 if a>=128 else 0).getbbox()
    if not box:raise ValueError('No alpha>=128 foreground')
    w,h=box[2]-box[0],box[3]-box[1];factor=min(104/w,100/h)
    size=(max(1,round(w*factor)),max(1,round(h*factor)));offset=((128-size[0])//2,116-size[1])
    reduced=im.crop(box).resize(size,Image.Resampling.BOX)
    pixels=np.array(reduced);visible=pixels[:,:,3]>=128
    colors=Image.fromarray(pixels[:,:,:3][visible][None,:,:]).quantize(colors=32,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).convert('RGB')
    quantized=np.zeros_like(pixels);quantized[:,:,:3][visible]=np.array(colors)[0];quantized[:,:,3][visible]=255
    final=Image.new('RGBA',(128,128));final.paste(Image.fromarray(quantized),offset)
    return final,{'source_alpha_bbox':list(box),'scale_nominal':factor,'resized_size':list(size),'translation':list(offset),'fit_box':[12,16,116,116],'anchor':[64,116],'resampling':'BOX','alpha_threshold':128,'palette_budget':32,'dither':'NONE','height_basis':'full foreground bbox; body height excluding sword NOT inferred'}


def previews(image,folder,prefix):
    for label,color in [('light','#eee9df'),('dark','#252b3a')]:
        for scale in [1,4]:
            c=Image.new('RGBA',image.size,color);c.alpha_composite(image)
            c.resize((image.width*scale,image.height*scale),Image.Resampling.NEAREST).convert('RGB').save(folder/f'{prefix}-{label}-{scale}x.png')


def base(arm):
    job=BASE/'attempts'/ARMS[arm];dest=BASE/'processed'/arm;dest.mkdir(parents=True,exist_ok=False)
    started=time.perf_counter()
    with Image.open(job/'raw.png')as raw:im,transform=convert(raw)
    im.save(dest/'converted.png');previews(im,dest,'converted')
    palette=sorted({tuple(int(x)for x in p)for p in np.array(im).reshape(-1,4)if p[3]});put(dest/'palette.json',{f'c{i:02}':list(c)for i,c in enumerate(palette)})
    put(dest/'conversion.json',{'arm':arm,'source_path':(job/'raw.png').relative_to(ROOT).as_posix(),'source_sha256':sha(job/'raw.png'),'output_sha256':sha(dest/'converted.png'),'transform':transform,'visible_colors':len(palette),'alpha_values':[int(x)for x in np.unique(np.array(im)[:,:,3])],'tool_elapsed_seconds':time.perf_counter()-started,'renderer_sha256':sha(__file__),'method':'automatic conversion; zero AI repaint operations','owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    print(json.dumps({'arm':arm,'visible_colors':len(palette),'output':str(dest/'converted.png')}))


def patch(arm,recipe_path):
    dest=BASE/'processed'/arm;recipe_path=Path(recipe_path).resolve();recipe=json.loads(recipe_path.read_bytes());src=dest/'converted.png'
    if sha(src)!=recipe['base_sha256']:raise ValueError('Changed base')
    if len(recipe['operations'])>8:raise ValueError('Patch budget exceeded')
    before=Image.open(src).convert('RGBA');final=before.copy();start=time.perf_counter()
    for op in recipe['operations']:apply_operation(final,op,recipe['palette'])
    a=np.array(before);b=np.array(final);changed=np.any(a!=b,axis=2)
    roi=np.zeros((128,128),dtype=bool)
    for x0,y0,x1,y1 in recipe['allowed_rois']:roi[y0:y1+1,x0:x1+1]=True
    if np.any(changed&~roi):raise ValueError('Edit outside declared ROIs')
    palette={tuple(p)for p in b.reshape(-1,4)if p[3]}
    if len(palette)>32:raise ValueError('Color budget exceeded')
    if (dest/'retouched.png').exists():raise ValueError('Never overwrite retouch')
    final.save(dest/'retouched.png')
    layer=np.zeros_like(b);layer[changed]=b[changed];Image.fromarray(layer).save(dest/'patch-visible.png')
    Image.fromarray((changed*255).astype('uint8')).save(dest/'patch-mask.png');previews(final,dest,'retouched')
    replay=before.copy()
    for op in json.loads(recipe_path.read_bytes())['operations']:apply_operation(replay,op,recipe['palette'])
    put(dest/'retouch.json',{'method':'converted raster base plus AI-authored local pixel edit; NOT an independent redraw','recipe_path':recipe_path.relative_to(ROOT).as_posix(),'recipe_sha256':sha(recipe_path),'base_sha256':sha(src),'output_sha256':sha(dest/'retouched.png'),'operations':len(recipe['operations']),'changed_pixels':int(changed.sum()),'outside_roi_changes':int((changed&~roi).sum()),'visible_colors':len(palette),'replay_pixels_equal':replay.tobytes()==final.tobytes(),'tool_elapsed_seconds':time.perf_counter()-start,'ai_reasoning_time_seconds':'UNKNOWN','owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    print(json.dumps({'arm':arm,'changed_pixels':int(changed.sum()),'operations':len(recipe['operations'])}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['base','patch']);p.add_argument('--arm',choices=ARMS,required=True);p.add_argument('--recipe');a=p.parse_args()
    if a.command=='base':base(a.arm)
    else:patch(a.arm,a.recipe)
