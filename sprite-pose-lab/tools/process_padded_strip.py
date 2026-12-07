"""Deterministic fixed-column source preservation and shared inverse mapping."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import hashlib
import json
import math
import subprocess
import sys
import numpy as np
from PIL import Image

APP=relocate(Path(__file__)).resolve().parents[1]
sha=lambda p:hashlib.sha256(relocate(Path(p)).read_bytes()).hexdigest()

def write(path,data):
    path=relocate(Path(path));path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8')as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')

def split_columns(image,count=8):
    bounds=[i*image.width//count for i in range(count+1)]
    columns=[image.crop((bounds[i],0,bounds[i+1],image.height))for i in range(count)]
    joined=Image.new('RGBA',image.size)
    for i,im in enumerate(columns):joined.paste(im,(bounds[i],0))
    if joined.tobytes()!=image.tobytes():raise ValueError('SourceRGBA reconstruction failed')
    return bounds,columns

def map_column(image,width,top=348):
    padded=Image.new('RGBA',(width,image.height));padded.paste(image,(0,0))
    scale=418/width;a=np.array(padded)[:,:,3];y,x=np.nonzero(a)
    u=scale*(x+.5);v=scale*(y+.5)-top;outside=(u<0)|(u>=418)|(v<0)|(v>=418);lost=a[y[outside],x[outside]]
    info={'right_transparent_padding':width-image.width,'outside_source_pixels':int(outside.sum()),'outside_max_alpha':int(lost.max())if len(lost)else 0,'outside_alpha_ge128':int((lost>=128).sum())}
    result=padded.transform((418,418),Image.Transform.AFFINE,(1/scale,0,0,0,1/scale,top/scale),Image.Resampling.BICUBIC)
    return result,info

def process(base,job,inputs,meta,publish,checker):
    action,direction=inputs['action'],inputs['direction'];n=inputs['source_cells'];raw=job/'raw.png'
    if sha(raw)!=meta['raw_sha256']:raise ValueError('Changed raw')
    contract=json.loads((base/'contract.json').read_text(encoding='utf-8'));gate=contract['return_gate']
    with Image.open(raw)as im:
        if im.mode!='RGBA':raise ValueError('NativeRGBA required, no fabricated alpha')
        if abs(im.width/im.height-gate['aspect'])>gate['absolute_tolerance']or im.width//8<gate['minimum_column_width']:raise ValueError('Returned native aspect/columnresolution outside declaredgate; no guessed extraction')
        bounds,columns=split_columns(im);dimensions=list(im.size)
    out=base/f'exports/{action}/{direction}'
    if out.exists():raise ValueError('Retain prior outputs')
    native=out/'native-cells';native.mkdir(parents=True);derived=out/'derived-cells';derived.mkdir();checks=base/f'checks/{action}/{direction}';checks.mkdir(parents=True,exist_ok=False)
    width=math.ceil(dimensions[0]/8);frames=[];alpha=[];mapping=[]
    for i,col in enumerate(columns):
        name=f'F{i+1:02}'if i<n else f'UNUSED{i+1:02}';path=native/(name+'.png');col.save(path)
        a=np.array(col)[:,:,3];edges=np.concatenate([a[:,:2].ravel(),a[:,-2:].ravel()]);hist=col.getchannel('A').histogram()
        info={'index':i,'source_window':[bounds[i],0,bounds[i+1],dimensions[1]],'native_dimensions':list(col.size),'source_sha256':sha(path),'occupied_source':i<n,'max_alpha':int(a.max()),'alpha_ge128':int(sum(hist[128:])),'left_right_edge_alpha_ge128':int((edges>=128).sum())};alpha.append(info)
        if i<n:
            image,loss=map_column(col,width,inputs['padding']['top']);image.save(derived/(name+'.png'));frames.append(image);mapping.append({'source':name,**loss,'derived_sha256':sha(derived/(name+'.png'))})
            # Keep edit-target and independent actual3D sources distinct in viewer.
            src=base/'inputs'/f'{direction}-first-anchor.png'
            if action=='atk03'and i==n-1:src=base/'inputs'/f'{direction}-last-anchor.png'
            (native/(name+'-guide.png')).write_bytes(src.read_bytes())
    receipt={'status':'FIXED_COLUMNS_RETAINED_SHARED_MAPPING_REVIEW_PENDING','source_raw_sha256':sha(raw),'native_canvas':dimensions,'source_layout':'FLOOR_EQUAL_FULL_HEIGHT_COLUMNS','grid':[8,1],'columns':alpha,'all_raw_rgba_reconstructed':True,'shared_scale':418/width,'shared_translation':[0,-inputs['padding']['top']],'source_center_mapping':'u+0.5=s*(x+0.5)+tx; v+0.5=s*(y+0.5)+ty','same_matrix_all_sources':True,'mapping':mapping,'raw_edited':False,'model_calls':0,'owner_review':'NOT_REVIEWED'}
    write(out/'column-and-mapping-receipt.json',receipt)
    for label,color in [('light','#f5f1e7'),('dark','#24343e'),('teal','#007e82')]:
        board=Image.new('RGBA',(1254,1254),color)
        for i,image in enumerate(frames):board.alpha_composite(image,(i%3*418,i//3*418))
        board.convert('RGB').save(checks/(label+'-atlas.png'))
    if any(r['outside_alpha_ge128']for r in mapping):raise ValueError('Declared common mapping discards solid character pixels; retain columns/diagnostic only')
    if any(r['left_right_edge_alpha_ge128']for r in alpha[:n])or any(r['alpha_ge128']for r in alpha[n:]):raise ValueError('Solid cross-column/unused-column content; retain raw and sources, no adoption')
    modes=['edge-clip','stray-fragment','matte-residue','edge-fringe']
    def inspect(pair):
        i,mode=pair;result=subprocess.run([sys.executable,'-X','utf8',str(checker),mode,str(derived/f'F{i+1:02}.png')],capture_output=True,text=True)
        (checks/f'F{i+1:02}-{mode}.stdout.log').write_text(result.stdout,encoding='utf-8');(checks/f'F{i+1:02}-{mode}.stderr.log').write_text(result.stderr,encoding='utf-8')
        return {'frame':f'F{i+1:02}','mode':mode,'exit_code':result.returncode}
    with ThreadPoolExecutor(max_workers=4)as pool:qc=list(pool.map(inspect,[(i,m)for i in range(n)for m in modes]))
    selected=[frames[i]for i in inputs['selected_sources']];durations=inputs['timing_ms'];frame_dir=out/'frames';frame_dir.mkdir()
    for i,image in enumerate(selected):image.save(frame_dir/f'F{i+1:02}.png')
    selected[0].save(out/'animation.png',save_all=True,append_images=selected[1:],duration=durations,loop=0 if inputs['loop']else 1,disposal=0,blend=0)
    with Image.open(out/'animation.png')as animation:
        intervals=[]
        for i in range(animation.n_frames):animation.seek(i);intervals.append((animation.convert('RGBA').tobytes(),int(animation.info['duration'])))
        cursor=0
        for pixels,time in intervals:
            elapsed=0
            while elapsed<time:
                if cursor>=len(selected)or selected[cursor].tobytes()!=pixels:raise ValueError('Decoded exposure differs')
                elapsed+=durations[cursor];cursor+=1
            if elapsed!=time:raise ValueError('Decoded exposure boundaries differ')
        if cursor!=len(selected)or sum(t for _,t in intervals)!=sum(durations):raise ValueError('Decoded timeline differs')
    receipt.update(status='SHARED_REFERENCE_CANVAS_MAPPING_EXPORTED_NOT_ART_ACCEPTANCE',native_candidate_cells=n,exposure_count=len(selected),duration_ms=sum(durations),playback='loop'if inputs['loop']else'once',decoded_exposure_pixels_verified=True)
    write(out/'receipt.json',receipt)
    findings={'status':'MECHANICAL_QC_COMPLETE_AI_REVIEW_PENDING','checker_sha256':sha(checker),'checker_invocations':len(qc),'flagged_invocations':sum(r['exit_code']!=0 for r in qc),'flagged_unique_cells':len({r['frame']for r in qc if r['exit_code']}),'rows':qc,'native_alpha':alpha,'raw_candidate_cells':n,'owner_review':'NOT_REVIEWED','common_mapping':receipt['shared_scale'],'export_receipt_sha256':sha(out/'receipt.json')}
    write(checks/'receipt.json',findings)
    publish(base,job,out,inputs,meta,findings)
    cat_path=APP/'viewer/catalog.json';cat=json.loads(cat_path.read_text(encoding='utf-8'));vid=f'ATLAS-{action.upper()}-P{base.name[1:]}'
    clip=next(v for v in cat['sequences']if v['id']==vid)['directions'][direction];clip['derivation']='../'+lab_relative(out/'receipt.json', APP).as_posix()
    for i,f in enumerate(clip['frames']):
        f['native_note']='固定全高來源欄；原始寬度floor等分，未當正方格。播放是全段同矩陣還原的418衍生，來源與配方保留。'
        f['note']='單排固定全高欄，先RGBA重建原圖；全部來源同s='+str(418/width)+'、t[0,-348]。沒有逐格擬合／置中；作者尚未驗收。'
        source=inputs['selected_sources'][i]
        for key,name in [('motion_guide','volume.png'),('line_guide','lineart.png')]:
            local=base/f'guides/{action}/{direction}/F{source+1:02}'/name
            if local.is_file():f[key]='../'+lab_relative(local, APP).as_posix();f[key+'_sha256']=sha(local)
        if action=='atk01'and i==7:
            native8=native/'F08.png';f.update(native_raw='../'+lab_relative(native8, APP).as_posix(),native_sha256=sha(native8),native_source='F08',native_note='模型原生第8全高欄另檢；播放第8曝光顯式重用F01，沒有把這次重用當模型自然回站。')
            for key,name in [('native_motion_guide','volume.png'),('native_line_guide','lineart.png')]:
                local=base/f'guides/{action}/{direction}/F08'/name
                if local.is_file():f[key]='../'+lab_relative(local, APP).as_posix()
    cat_path.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with (base/'WORKFLOW.md').open('a',encoding='utf-8')as f:f.write(f'\nS04-{direction}：raw {meta["raw_sha256"]}，原生{dimensions}，固定8欄重建相等；全部{n}來源同s{418/width}/t[0,-348]，0實色出框，{len(qc)}檢查/{findings["flagged_invocations"]}旗標。完整欄、衍生、三底、動畫保留；AI覆核／作者驗收分列。\n')
    import measure_generation_timing_v2 as measure_generation_timing
    measure_generation_timing.measure('M-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    print(json.dumps({'processed':job.name,'layout':'PADDED_EQUAL_COLUMNS','native_sources':n,'version':vid,'qc_flags':findings['flagged_invocations']}))
