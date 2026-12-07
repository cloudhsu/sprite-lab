"""Lossless fixed-grid extraction and once-only action playback projection."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import argparse
import hashlib
import json
import shutil
from PIL import Image

APP=relocate(Path(__file__)).resolve().parents[1]
TIMES=[90,90,140,65,65,95,110,90]
LABELS=['平常持劍','抬肘','舉劍過頭','前踏啟斬','主斬','隨揮','回收','回站姿']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    assert not path.exists(),'Retain previous export: '+str(path)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def extract(raw,out,guide=None):
    """Equal native cells only; never infer bounding boxes or registration."""
    with Image.open(raw)as native:
        width,height=native.size
        if native.mode!='RGBA':raise ValueError('Native atlas must be RGBA; no alpha fabrication')
        if width!=height or width%3:raise ValueError('No square divisible-by-three grid; no guessed extraction')
        atlas=native.copy()
    if out.exists():raise ValueError('Export destination already exists')
    cell=width//3;out.mkdir(parents=True);rows=[]
    for i in range(9):
        f=f'F{i+1:02}' if i<8 else 'EMPTY09';x=i%3*cell;y=i//3*cell
        im=atlas.crop((x,y,x+cell,y+cell));p=out/'raw-cells'/f'{f}.png';p.parent.mkdir(exist_ok=True);im.save(p)
        alpha=im.getchannel('A');opaque=alpha.point(lambda v:255 if v>=128 else 0)
        borders=[opaque.crop(box)for box in [(0,0,cell,2),(0,cell-2,cell,cell),(0,0,2,cell),(cell-2,0,cell,cell)]]
        edge_pixels=sum(band.histogram()[255]for band in borders)
        rows.append({'frame':f,'rect':[x,y,x+cell,y+cell],'raw_cell':lab_relative(p, out).as_posix(),'sha256':sha(p),
                     'alpha_nonzero':cell*cell-alpha.histogram()[0],'alpha_ge128':sum(alpha.histogram()[128:]),'edge_2px_alpha_ge128':edge_pixels})
        if guide and i<8:
            with Image.open(guide)as g:g.crop((i%3*g.width//3,i//3*g.height//3,(i%3+1)*g.width//3,(i//3+1)*g.height//3)).save(out/'raw-cells'/f'{f}-guide.png')
    selected=out/'frames';selected.mkdir();frames=[]
    for i in range(8):
        src=out/'raw-cells'/('F01.png' if i==7 else f'F{i+1:02}.png');dest=selected/f'F{i+1:02}.png';shutil.copyfile(src,dest);assert sha(src)==sha(dest)
        frames.append({'id':f'F{i+1:02}','label':LABELS[i],'duration_ms':TIMES[i],'source':lab_relative(src, out).as_posix(),'selected':lab_relative(dest, out).as_posix(),'sha256':sha(dest)})
    images=[Image.open(selected/f'F{i+1:02}.png').convert('RGBA')for i in range(8)]
    apng=out/'atk01-once.png';images[0].save(apng,save_all=True,append_images=images[1:],duration=TIMES,loop=1,disposal=0,blend=0)
    with Image.open(apng)as anim:
        assert anim.n_frames==8 and anim.info['loop']==1
        for i,im in enumerate(images):anim.seek(i);assert anim.convert('RGBA').tobytes()==im.tobytes() and anim.info['duration']==TIMES[i]
    receipt={'native_canvas':[width,height],'native_mode':'RGBA','requested_canvas_status':'MATCH' if width==1254 else 'FAIL_RETAIN_DIAGNOSTIC_FIXED_NATIVE_GRID',
       'cell':[cell,cell],'rows':rows,'frames':frames,'exposures':8,'selected_distinct_hashes':len({f['sha256']for f in frames}),
       'raw_F08_retained':True,'selected_F08_byte_copy_F01':frames[-1]['sha256']==frames[0]['sha256'],
       'ninth_cell':'EMPTY' if rows[-1]['alpha_nonzero']==0 else 'NONEMPTY_REQUIRES_REVIEW',
       'animation':{'path':apng.name,'sha256':sha(apng),'total_ms':745,'loop_count':1,'decoded_pixels_equal_selected':True},
       'transforms':['Fixed native rectangular cell extraction only; F08 reuses F01'],'per_frame_registration_corrections':[],
       'pivot_in_cell':[cell/2,cell*959.7679596858778/1254],'world_displacement_owner':'RUNTIME','owner_animation':'NOT_REVIEWED'}
    save(out/'extraction.json',receipt)
    return receipt


def raw_for_direction(round_path,direction,job_id=None):
    base=relocate(Path(round_path)).resolve()
    name=job_id or f'POSE-{base.name}-{direction}-ATLAS-A01'
    if not name.isascii() or not name.replace('-','').isalnum() or not name.startswith(f'POSE-{base.name}-{direction}-ATLAS-'):
        raise ValueError('Explicit job must belong to this round and direction')
    job=base/'attempts'/name
    raw=job/'raw.png'
    meta=json.loads((job/'gui-result.json').read_text(encoding='utf-8'))
    inputs=json.loads((job/'inputs.json').read_text(encoding='utf-8'))
    if meta['job_id']!=job.name or meta['raw_sha256']!=sha(raw):raise ValueError('Job identity/raw SHA mismatch')
    if relocate(Path(meta['raw_destination'])).resolve()!=raw or relocate(Path(inputs['output_path'])).resolve()!=raw:raise ValueError('Artifact destination mismatch')
    return raw


def project(round_path,direction,receipt,out,version_id,job_id=None,guide_path=None):
    round_path=relocate(Path(round_path)).resolve();out=relocate(Path(out)).resolve();app=relocate(APP).resolve()
    atlas_path=raw_for_direction(round_path,direction,job_id)
    guide_path=relocate(Path(guide_path)).resolve() if guide_path else round_path/'guides'/f'{direction}-action-atlas.png'
    if not lab_contains(guide_path, relocate(round_path/'guides').resolve()):raise ValueError('Guide escaped round guides')
    # Independently prove every cut cell belongs to this exact raw, before projection.
    with Image.open(atlas_path)as native:
        assert list(native.size)==receipt['native_canvas']
        for row in receipt['rows']:
            cell_path=out/row['raw_cell'];assert sha(cell_path)==row['sha256']
            with Image.open(cell_path)as cell:
                if cell.convert('RGBA').tobytes()!=native.crop(tuple(row['rect'])).convert('RGBA').tobytes():raise ValueError('Cell pixels belong to another atlas: '+direction+'/'+row['frame'])
    for f in receipt['frames']:
        expected_source='raw-cells/'+('F01'if f['id']=='F08'else f['id'])+'.png'
        if f['source']!=expected_source or sha(out/f['selected'])!=f['sha256'] or (out/f['selected']).read_bytes()!=(out/expected_source).read_bytes():raise ValueError('Selected exposure custody mismatch: '+f['id'])
    catalog=app/'viewer/catalog.json';data=json.loads(catalog.read_text(encoding='utf-8'))
    seq=next((s for s in data.get('sequences',[])if s['id']==version_id),None)
    if not seq:
        seq={'id':version_id,'kind':'sequence','directions':{},'summary':[]};data.setdefault('sequences',[]).append(seq)
    entries=[]
    for f in receipt['frames']:
        guide_id='F01' if f['id']=='F08' else f['id'];guide=out/'raw-cells'/f'{guide_id}-guide.png'
        entries.append({**f,'raw':'../'+lab_relative(out/f['selected'], app).as_posix(),'guide':'../'+lab_relative(guide, app).as_posix(),
          'native_raw':'../'+lab_relative(out/'raw-cells'/(f['id']+'.png'), app).as_posix(),'native_sha256':receipt['rows'][int(f['id'][1:])-1]['sha256'],
          'note':('新圖集F05候選，並非作者接受的原B。' if f['id']=='F05' else '圖集候選；作者尚未驗收。')+('F08逐位元重用F01；原生第8格另存。' if f['id']=='F08' else ''),
          'canvas':receipt['cell']})
    seq['directions'][direction]={'scope':f'{round_path.name}：1次圖集呼叫／8個原生候選格／8次播放曝光。固定{receipt["cell"][0]}²格窗；F08 copy F01，745ms once。此序列F05是新候選；原B請選R001。','frames':entries,'source_round':round_path.name,'extraction':'../'+lab_relative(out/'extraction.json', app).as_posix(),'raw_atlas':'../'+lab_relative(atlas_path, app).as_posix(),'atlas_sha256':sha(atlas_path),'guide_atlas':'../'+lab_relative(guide_path, app).as_posix()}
    count=len(seq['directions']);seq['status']=f'atk01整段圖集診斷：已抽出{count}/8方向；新格與動畫作者尚未驗收。各方向缺陷與AI判讀另列，抽幀成功不等於動作通過。'
    seq['summary']=[['目標','完整atk01八方向；其餘動作按階段規劃'],['來源粒度',f'{count}張方向圖集，不是{count*8}次獨立生成'],['解析度',f'本方向固定{receipt["cell"][0]}×{receipt["cell"][1]}；較獨立1254²單格低'],['F05來源','此序列重新生成；已接受B保留在R001/R002/R003'],['動畫','745ms非等速，一次停F08；原生第8格保留但播放重用F01'],['接受','新圖與完整動畫作者尚未驗收']]
    catalog.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def export_direction(base,direction,version_id='ATLAS-V001',job_id=None,guide_path=None,output_subdir=None):
    base=relocate(Path(base)).resolve();raw=raw_for_direction(base,direction,job_id)
    out=relocate(base/'exports'/(output_subdir or direction)).resolve()
    guide=relocate(Path(guide_path)).resolve() if guide_path else base/'guides'/f'{direction}-action-atlas.png'
    if not lab_contains(out, relocate(base/'exports').resolve()) or out==base/'exports':raise ValueError('Export escaped round exports')
    if not lab_contains(guide, relocate(base/'guides').resolve()):raise ValueError('Guide escaped round guides')
    receipt=extract(raw,out,guide)
    save(out/'source-binding.json',{'job_id':raw.parent.name,'raw_sha256':sha(raw),'metadata_sha256':sha(raw.parent/'gui-result.json'),'inputs_sha256':sha(raw.parent/'inputs.json'),'exporter_sha256':sha(relocate(Path(__file__))),'guide_sha256':sha(guide),'mapping':'Exact named job only; nine raw cells verified pixel-equal before viewer projection'})
    project(base,direction,receipt,out,version_id,job_id,guide)
    return receipt


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--round',required=True);p.add_argument('--direction',required=True);p.add_argument('--version',default='ATLAS-V001');a=p.parse_args()
    b=relocate(APP/'evidence/experiments'/a.round).resolve();assert lab_contains(b, relocate(APP/'evidence/experiments'))
    r=export_direction(b,a.direction,a.version)
    print(json.dumps({'round':a.round,'direction':a.direction,'cell':r['cell'],'ninth_cell':r['ninth_cell'],'duration_ms':745,'raw_cells':8,'selected_exposures':8}))
