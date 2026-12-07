"""Explicit zero-generation derived recovery; original3x3 grid remains FAIL.

All3 fixed full-height columns are preserved first. One pose-calibrated
similarity transform is then applied equally, with discarded-alpha accounting.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import numpy as np
from PIL import Image

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    raw=BASE/'attempts/POSE-R022-IDLE-N-A01/raw.png';target=BASE/'inputs/N-appearance-only.png'
    out=BASE/'derived-column-recovery/N'
    if out.exists():raise ValueError('Retain prior recovery')
    out.mkdir(parents=True)
    contract={'status':'ZERO_GENERATION_DERIVED_TRIAL_NOT_NATIVE_GRID_PASS','source_raw':str(raw),'source_sha256':sha(raw),
        'original_requested_grid':[3,3],'original_grid_status':'FAIL_SOLID_BOOT_PIXELS_IN_EMPTY_SECOND_ROW',
        'fixed_source_windows':[[0,0,418,1254],[418,0,836,1254],[836,0,1254,1254]],
        'policy':'No per-frame bbox search, shifted source origins or per-frame fitting. Preserve every raw pixel in full columns; fit one common similarity fromsame-pose frame1 to originalNstance. Record all out-of-canvas source alpha, retain originals.',
        'admitted_by':'Original Astra review of actual disjoint column contents; y>=440 maxalpha1, nativeFAIL retained',
        'budget_model_calls':0,'owner_review':'NOT_REVIEWED'}
    (out/'contract.json').write_text(json.dumps(contract,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with Image.open(raw)as im:
        columns=[im.crop(box)for box in contract['fixed_source_windows']]
        for i,column in enumerate(columns):column.save(out/f'full-column-F{i+1:02}.png')
        joined=Image.new('RGBA',im.size)
        for i,column in enumerate(columns):joined.paste(column,(i*418,0))
        if joined.tobytes()!=im.tobytes():raise ValueError('Columns do not preserve entire raw')
    helper=APP/'evidence/experiments/R019/calibrate_clip.py';spec=importlib.util.spec_from_file_location('reviewed_visible_proxies',helper);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    source_rois={'head':(140,135,275,205),'belt':(180,250,245,280),'Lsole':(150,370,210,450),'Rsole':(215,370,280,450)}
    target_rois={'head':(140,110,275,180),'belt':(180,225,245,250),'Lsole':(150,340,210,418),'Rsole':(215,340,280,418)}
    source_points=module.proxies(out/'full-column-F01.png',source_rois);target_points=module.proxies(target,target_rois)
    matrix=[];values=[]
    for(x,y),(u,v)in zip(source_points,target_points):matrix.extend([[x,1,0],[y,0,1]]);values.extend([u,v])
    s,tx,ty=np.linalg.lstsq(np.array(matrix),np.array(values),rcond=None)[0]
    if not .8<s<1.2:raise ValueError('Unexpected common scale; diagnose')
    native=[];loss=[]
    for i,column in enumerate(columns):
        a=np.array(column)[:,:,3];y,x=np.nonzero(a);u=s*x+tx;v=s*y+ty;outside=(u<0)|(u>=418)|(v<0)|(v>=418)
        removed=a[y[outside],x[outside]]
        info={'source':i+1,'source_pixels_outside_output':int(outside.sum()),'outside_max_alpha':int(removed.max())if len(removed) else 0,'outside_alpha_ge128':int((removed>=128).sum())}
        if info['outside_alpha_ge128']:raise ValueError('Common transform would discard real solid body pixels')
        image=column.transform((418,418),Image.Transform.AFFINE,(1/s,0,-tx/s,0,1/s,-ty/s),Image.Resampling.BICUBIC)
        image.save(out/f'native-derived-F{i+1:02}.png');native.append(image);loss.append(info)
    selected=[native[i]for i in[0,1,2,1]]
    for i,image in enumerate(selected):image.save(out/f'F{i+1:02}.png')
    selected[0].save(out/'animation.png',save_all=True,append_images=selected[1:],duration=[700,400,500,400],loop=0,disposal=0,blend=0)
    with Image.open(out/'animation.png')as animation:
        if animation.n_frames!=4:raise ValueError('Unexpected exposure count')
        for i,image in enumerate(selected):
            animation.seek(i)
            if animation.convert('RGBA').tobytes()!=image.tobytes():raise ValueError('Decoded recovery differs')
    receipt={**contract,'status':'DERIVED_RECOVERY_EXPORTED_REVIEW_PENDING','s':float(s),'translation':[float(tx),float(ty)],
        'source_proxy_points':source_points.tolist(),'target_proxy_points':target_points.tolist(),'source_rois':source_rois,'target_rois':target_rois,
        'proxy_uncertainty_px':5,'residual_xy':(source_points*s+[tx,ty]-target_points).tolist(),
        'fit_proxies':'Rendered hair/belt color centers and visible soles, NOT bones; sword/guard excluded',
        'all_raw_pixels_preserved_in_columns':True,'discarded_alpha_accounting':loss,'same_transform_all3sources':True,
        'selected_sources':[0,1,2,1],'duration_ms':2000,'loop':True,'model_calls':0,'raw_edited':False,
        'reference_sha256':sha(target),'proxy_helper_sha256':sha(helper)}
    (out/'recipe.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for label,color in [('light','#f5f1e7'),('dark','#24343e'),('teal','#007e82')]:
        board=Image.new('RGBA',(1254,418),color)
        for i,image in enumerate(native):board.alpha_composite(image,(418*i,0))
        board.convert('RGB').save(out/f'{label}-three-phases.png')
    print(json.dumps({'derived_recovery':'N','s':float(s),'translation':[float(tx),float(ty)],'max_proxy_residual_px':float(np.linalg.norm(source_points*s+[tx,ty]-target_points,axis=1).max()),'discarded':loss,'original_grid':'STILL_FAIL','model_calls':0}))


if __name__=='__main__':main()
