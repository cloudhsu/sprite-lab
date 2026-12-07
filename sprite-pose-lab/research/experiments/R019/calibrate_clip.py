"""One declared similarity transform for the ENTIRE clip, never frame fitting."""
from pathlib import Path
import copy
import hashlib
import json
import numpy as np
from PIL import Image

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))


def proxies(path,rois):
    a=np.array(Image.open(path));result=[]
    for key,box in rois.items():
        x0,y0,x1,y1=box;v=a[y0:y1,x0:x1];mask=v[:,:,3]>=128
        if key=='head':mask&=v[:,:,:3].min(2)>130
        if key=='belt':
            r,g,b=v[:,:,:3].astype(float).transpose(2,0,1);mask&=(r>90)&(r<190)&(r>g*1.15)&(g>b)&(g<b*1.4)
        y,x=np.where(mask)
        if not len(x):raise ValueError('Invisible proxy '+key)
        x=x+x0;y=y+y0
        result.append([float(np.median(x[y>=y.max()-1])),float(y.max())]if'sole'in key else[float(np.median(x)),float(np.median(y))])
    return np.array(result)


def main():
    target=APP/'evidence/experiments/R006/exports/NW/raw-cells/F06.png'
    source=BASE/'exports/atk02/NW/native-cells/F01.png'
    old_rois={'head':(130,125,205,185),'belt':(175,225,245,275),'Lsole':(100,320,180,375),'Rsole':(250,340,330,410)}
    new_rois={'head':(130,70,240,150),'belt':(175,200,260,260),'Lsole':(80,320,185,390),'Rsole':(270,335,390,415)}
    old=proxies(target,old_rois);new=proxies(source,new_rois);matrix=[];values=[]
    for (x,y),(u,v)in zip(new,old):matrix.extend([[x,1,0],[y,0,1]]);values.extend([u,v])
    scale,tx,ty=np.linalg.lstsq(np.array(matrix),np.array(values),rcond=None)[0]
    if not .5<scale<1.5:raise ValueError('Unexpected scale; diagnose before exporting')
    out=BASE/'derived-common-calibration/NW'
    if out.exists():raise ValueError('Retain prior derived export')
    out.mkdir(parents=True);frames=[];hashes=[]
    for i in range(6):
        src=BASE/f'exports/atk02/NW/native-cells/F{i+1:02}.png';before=sha(src)
        with Image.open(src)as image:
            derived=image.transform((418,418),Image.Transform.AFFINE,(1/scale,0,-tx/scale,0,1/scale,-ty/scale),Image.Resampling.BICUBIC)
            derived.save(out/f'F{i+1:02}.png');frames.append(derived)
        if sha(src)!=before:raise ValueError('Source changed')
        hashes.append({'source':src.relative_to(APP).as_posix(),'source_sha256':before,'derived_sha256':sha(out/f'F{i+1:02}.png')})
    times=[95,95,120,65,100,130]
    frames[0].save(out/'animation.png',save_all=True,append_images=frames[1:],duration=times,loop=1,disposal=0,blend=0)
    with Image.open(out/'animation.png')as animation:
        if animation.n_frames!=6:raise ValueError('Unexpected decoded action count')
        for i,image in enumerate(frames):
            animation.seek(i)
            if animation.convert('RGBA').tobytes()!=image.tobytes()or animation.info['duration']!=times[i]:raise ValueError('Derived playback differs')
    receipt={'status':'COMMON_CLIP_TRANSFORM_NOT_RAW_GENERATION_PASS','method':'Single isotropic scale/translation fitted ONLY from same-pose first-frame rendered proxies; exactly same matrix onALL6frames.',
        'same_pose':'R006 NW atk01/F06 vs R019 atk02/F01; world source identical, artist contours/proxies differ',
        'source_reference':{'path':target.relative_to(APP).as_posix(),'sha256':sha(target)},'raw_candidate':{'path':source.relative_to(APP).as_posix(),'sha256':sha(source)},
        'proxy_names':list(old_rois),'proxy_kind':'Rendered hair-color center, brown belt-color center, visible sole bottoms. Not bones/joints.',
        'target_rois':old_rois,'source_rois':new_rois,'proxy_uncertainty_px':{'head':6,'belt':5,'Lsole':4,'Rsole':4},
        'source_points':new.tolist(),'target_points':old.tolist(),'s':float(scale),'translation':[float(tx),float(ty)],
        'before_residual_xy':(new-old).tolist(),'after_residual_xy':(new*scale+[tx,ty]-old).tolist(),
        'held_out_blade_tip':{'source_estimate':[73,296],'target_estimate':[93,300],'estimated_uncertainty_px':4,'transformed':(np.array([73,296])*scale+[tx,ty]).tolist(),'used_in_fit':False},
        'held_out_guard':{'status':'UNKNOWN_UNTIL_VISIBLE_MARKER_REVIEW','used_in_fit':False},
        'frames':hashes,'duration_ms':605,'per_frame_fitting':False,'final_raw_edited':False,'model_calls':0,'owner_review':'NOT_REVIEWED',
        'limits':'No anatomy certification, no per-frame foot correction, no claim that generation retained original scale. Derived edges, motion and remaining residuals need review.'}
    (out/'recipe.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    # Comparison figure, not a replacement character asset.
    board=Image.new('RGBA',(1254,836),'#f5f1e7')
    with Image.open(target)as im:board.alpha_composite(im,(0,0))
    with Image.open(source)as im:board.alpha_composite(im,(418,0))
    board.alpha_composite(frames[0],(836,0))
    for i in range(3):board.alpha_composite(frames[i+3],(i*418,418))
    board.convert('RGB').save(out/'comparison-and-tail.png')
    print(json.dumps({'s':float(scale),'translate':[float(tx),float(ty)],'max_proxy_residual_px':float(np.linalg.norm(new*scale+[tx,ty]-old,axis=1).max()),'model_calls':0}))


if __name__=='__main__':main()
