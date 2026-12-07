"""Zero-generation assembly; publish only after a hash-bound original-Astra review."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import argparse,json,shutil
from PIL import Image
import motion_production as p
from process_chunked_strip import validate_pair
from process_motion_job import publish,save

def source_base_for(folder,base):
    if not(folder/'source-origin.json').exists():return base
    origin=p.read(folder/'source-origin.json');source_base=relocate(Path(origin['source_base'])).resolve()
    source_receipt=relocate(Path(origin['source_receipt'])).resolve()
    if(not lab_contains(source_base, relocate(p.APP/'evidence/experiments').resolve())
       or not lab_contains(source_receipt, source_base)
       or p.sha(source_receipt)!=origin['source_receipt_sha256']
       or p.sha(folder/'receipt.json')!=origin['source_receipt_sha256']):
        raise ValueError('Borrowed source binding changed')
    return source_base

def rendered_targets(inputs):
    """Recover each column's actual submitted rendering context, not this round's anchor."""
    ref=inputs['references'][1];path=relocate(Path(ref['path']));top=inputs['padding']['top']
    if p.sha(path)!=ref['sha256']:raise ValueError('Submitted reference changed')
    with Image.open(path)as image:
        if image.mode!='RGBA'or inputs['grid']!=[4,1]or image.size!=(4*418,top+418+inputs['padding']['bottom']):
            raise ValueError('Unexpected rendered-context layout')
        return [image.crop((i*418,top,(i+1)*418,top+418))for i in range(4)]

def assemble(base,direction):
    base=relocate(Path(base)).resolve();parts=[base/f'parts/{direction}/PART{i}'for i in [1,2]]
    receipts=[p.read(x/'receipt.json')for x in parts];validate_pair(*receipts)
    out=base/f'exports/move/{direction}';native=out/'native-cells';native.mkdir(parents=True,exist_ok=False);frames=out/'frames';frames.mkdir()
    images=[];sources=[];extras={};scale=receipts[0]['shared_matrix']['scale'];top=-receipts[0]['shared_matrix']['translation'][1]
    for folder,r in zip(parts,receipts):
        source_base=source_base_for(folder,base)
        job=source_base/'attempts'/r['source_job'];meta=p.read(job/'gui-result.json');inp=p.read(job/'inputs.json')
        if p.sha(job/'raw.png')!=r['raw_sha256']:raise ValueError('Raw changed since extraction')
        targets=rendered_targets(inp)
        sources.append({'job':r['source_job'],'raw_sha256':r['raw_sha256'],'path':str(job/'raw.png'),'input':str(job/'inputs.json')})
        for local,row in enumerate(r['records']):
            target=targets[local]
            f=row['frame'];src=folder/'native-cells'/(f+'.png');art=folder/'derived-cells'/(f+'.png')
            if p.sha(src)!=row['native_sha256']or p.sha(art)!=row['derived_sha256']:raise ValueError('Part bytes changed')
            shutil.copyfile(src,native/(f+'.png'));shutil.copyfile(art,frames/(f+'.png'));target.save(native/(f+'-guide.png'))
            with Image.open(art)as image:images.append(image.convert('RGBA'))
            with Image.open(src)as image:size=image.size
            extra={'note':'兩張來源依global相位合併；八格共用預定矩陣，沒有逐格或每半獨立擬合；作者尚未驗收。',
                   'native_note':'原始四欄之一，全高來源與418播放衍生分開；native參照使用相同預定映射的逆向展示，不是解剖通過。'}
            references=[('native_guide',target)]
            for field,name in [('native_motion_guide','volume.png'),('native_line_guide','lineart.png')]:
                with Image.open(base/f'guides/move/{direction}/{f}/{name}')as image:references.append((field,image.convert('RGBA')))
            for field,reference in references:
                mapped=reference.transform(size,Image.Transform.AFFINE,(scale,0,0,0,scale,-top),Image.Resampling.BICUBIC)
                dest=native/(f+'-'+field+'.png');mapped.save(dest);extra[field]='../'+lab_relative(dest, p.APP).as_posix()
            extras[f]=extra
    duration=p.read(base/'inputs/motion-catalog.json')['actions']['move']['times']
    images[0].save(out/'animation.png',save_all=True,append_images=images[1:],duration=duration,loop=0,disposal=0,blend=0)
    with Image.open(out/'animation.png')as animation:
        if animation.n_frames!=8 or animation.info['loop']!=0:raise ValueError('Not declared8frame loop')
        for i in range(8):
            animation.seek(i)
            if animation.convert('RGBA').tobytes()!=images[i].tobytes()or int(animation.info['duration'])!=duration[i]:raise ValueError('Decoded exposure differs')
    w,h=receipts[0]['dimensions'];joined=Image.new('RGBA',(2*w,h));guides=[]
    for i,s in enumerate(sources):
        with Image.open(s['path'])as image:joined.paste(image,(i*w,0))
        inputs=p.read(s['input'])
        with Image.open(inputs['references'][1]['path'])as image:guides.append(image.convert('RGBA'))
    joined.save(out/'combined-raw-preview.png')
    g=Image.new('RGBA',(guides[0].width*2,guides[0].height))
    for i,image in enumerate(guides):g.paste(image,(i*image.width,0))
    g.save(out/'combined-guide-preview.png')
    for label,color in [('light','#f5f1e7'),('dark','#24343e'),('teal','#007e82')]:
        board=Image.new('RGBA',(1672,836),color)
        for i,image in enumerate(images):board.alpha_composite(image,(i%4*418,i//4*418))
        board.convert('RGB').save(out/(label+'-contact.png'))
    qc=[row for r in receipts for row in r['qc_rows']]
    report={'status':'PAIR_ASSEMBLED_AI_JOIN_REVIEW_PENDING','sources':sources,'native_sources':8,'exposure_count':8,'duration_ms':sum(duration),'playback':'loop',
       'same_dimensions':receipts[0]['dimensions'],'shared_matrix':receipts[0]['shared_matrix'],'per_frame_or_chunk_fitting':False,
       'decoded_exposure_pixels_verified':True,'animation_sha256':p.sha(out/'animation.png'),'combined_preview_sha256':p.sha(out/'combined-raw-preview.png'),
       'combined_preview_kind':'DERIVED_CONCATENATION_OF_TWO_RAW_SHEETS_NOT_MODEL_RAW',
       'solid_mapping_loss':sum(x['outside_alpha_ge128']for r in receipts for x in r['records']),
       'all_nonzero_mapping_loss':sum(x['outside_source_pixels']for r in receipts for x in r['records']),
       'mapping_loss_max_alpha':max(x['outside_max_alpha']for r in receipts for x in r['records']),
       'checker_invocations':len(qc),'flagged_invocations':sum(x['exit_code']!=0 for x in qc),'qc_rows':qc,
       'frame_overrides':extras,'model_calls_for_assembly':0,'actual_model_image_calls':len(list((base/'attempts').glob('*/gui-result.json'))),'source_model_image_calls':len(sources),
       'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    p.put(out/'receipt.json',report)
    p.put(base/f'checks/move/{direction}/receipt.json',report)
    print(json.dumps({'status':report['status'],'dimensions':report['same_dimensions'],'solid_lost':report['solid_mapping_loss'],'exposures':8,'duration_ms':sum(duration),'animation_sha256':report['animation_sha256']}))

def publish_reviewed(base,direction):
    base=relocate(Path(base)).resolve();out=base/f'exports/move/{direction}';report=p.read(out/'receipt.json')
    approval=p.read(base/'reviews/join-astra-approval-A01.json')
    if approval['status']not in ['DIAGNOSTIC_PAIR_SUPPORTED','DIAGNOSTIC_WITH_JOIN_DEFECTS']or approval['animation_sha256']!=p.sha(out/'animation.png')or approval['source_hashes']!=[s['raw_sha256']for s in report['sources']]:raise ValueError('No bound join review')
    job=(base/'attempts'/report['sources'][-1]['job']);inputs=p.read(job/'inputs.json')
    inputs.update(source_cells=8,selected_sources=list(range(8)),timing_ms=p.read(base/'inputs/motion-catalog.json')['actions']['move']['times'],loop=True)
    artifacts={'atlas_path':out/'combined-raw-preview.png','atlas_sha256':p.sha(out/'combined-raw-preview.png'),'guide_atlas_path':out/'combined-guide-preview.png',
       'atlas_note':'兩張原始四欄圖的合併檢視，非單次模型原圖。各原始PNG另有連結；全部native欄及共同映射保留。',
       'atlas_kind':'DERIVED_CONCATENATION','frames':report['frame_overrides'],'source_image_calls':len(report['sources']),
       'review_sha256':p.sha(base/'reviews/join-astra-approval-A01.json'),
       'select_for_production':approval['status']=='DIAGNOSTIC_PAIR_SUPPORTED',
       'source_summary':'本輪E由2張原始四欄圖組成8格；其他方向保留歷史來源與各自限制。',
       'source_atlases':[{'label':f'原始PART{i+1}','path':'../'+lab_relative(relocate(Path(s['path'])), p.APP).as_posix(),'sha256':s['raw_sha256']}for i,s in enumerate(report['sources'])]}
    findings={'checker_invocations':report['checker_invocations'],'flagged_invocations':report['flagged_invocations']}
    publish(base,job,out,inputs,{'raw_sha256':artifacts['atlas_sha256']},findings,artifacts=artifacts)
    cat=p.read(p.APP/'viewer/catalog.json');seq=next(s for s in cat['sequences']if s['id']==f'ATLAS-MOVE-P{base.name[1:]}')
    seq['variant_note']='本輪只有E為四欄兩圖完整循環；其他方向若沿歷史預覽，缺陷仍保留，不列本方法通過。'
    if not artifacts['select_for_production']:
        seq['status']='八格診斷循環已留存；兩個接點有尺度跳變，未替換move/E選用版本。'
        seq['variant_note']='只供失敗診斷：E兩半來源尺度不同；原圖與共同映射保留，未獨立修半張或逐格置中。'
    save(p.APP/'viewer/catalog.json',cat,True)
    print(json.dumps({'published':seq['id'],'direction':direction,'owner_review':'NOT_REVIEWED'}))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--base',required=True);a.add_argument('--direction',required=True);a.add_argument('--publish',action='store_true');v=a.parse_args()
    publish_reviewed(v.base,v.direction)if v.publish else assemble(v.base,v.direction)
