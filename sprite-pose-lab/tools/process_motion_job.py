"""Lossless per-action export/QC and incremental publication into one viewer."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
from PIL import Image
from attach_motion_references import reference_fields

APP=relocate(Path(__file__)).resolve().parents[1]
ROOT=APP.parent
CHECKER=relocate(Path('D:/Cloud/cloudbox-skills/.agents/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py'))
sha=lambda p:hashlib.sha256(relocate(Path(p)).read_bytes()).hexdigest()
read=lambda p:json.loads(relocate(Path(p)).read_text(encoding='utf-8'))


def save(path,value,replace=False):
    path=relocate(Path(path));path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w'if replace else'x',encoding='utf-8')as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')

def art_binding(clip):
    if not clip:return None
    return {'atlas':clip.get('atlas_sha256'),'sources':[x.get('sha256')for x in clip.get('source_atlases',[])],
            'frames':[(x['id'],x.get('sha256'),x.get('native_sha256'),x.get('duration_ms'))for x in clip.get('frames',[])]}


def process(round_id,job_id):
    base=relocate(APP/'evidence/experiments'/round_id);job=base/'attempts'/job_id
    inputs=read(job/'inputs.json');meta=read(job/'gui-result.json');action=inputs['action'];direction=inputs['direction'];n=inputs['source_cells']
    if inputs.get('layout')=='PADDED_EQUAL_COLUMNS':
        from process_padded_strip import process as padded_process
        return padded_process(base,job,inputs,meta,publish,CHECKER)
    raw=job/'raw.png'
    if sha(raw)!=meta['raw_sha256']:raise ValueError('Changed raw')
    cols,grid_rows=inputs.get('grid',[3,3])
    with Image.open(raw)as image:native_width,native_height=image.size
    if inputs.get('native_square_cells_required')and(native_width%cols or native_height%grid_rows or native_width//cols!=native_height//grid_rows):
        raise ValueError('Returned layout is not the declared square-cell strip; retain raw without guessed extraction')
    recipe={'action':action,'direction':direction,'raw_sha256':sha(raw),'grid':[cols,grid_rows],
            'cells':[{'id':f'F{i+1:02}','index':i}for i in range(n)],
            'exposures':[{'source':f'F{s+1:02}','duration_ms':t}for s,t in zip(inputs['selected_sources'],inputs['timing_ms'])],
            'playback':'loop'if inputs['loop']else'once'}
    save(job/'export-recipe.json',recipe)
    exporter=base/'inputs/exporter.py';spec=importlib.util.spec_from_file_location('pinned_motion_export',exporter);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    out=base/f'exports/{action}/{direction}';receipt=module.export(raw,out,recipe)
    guide=base/f'guides/{action}/{direction}/volume-atlas.png'
    with Image.open(guide)as image:
        for i in range(n):
            gw,gh=image.width//cols,image.height//grid_rows
            image.crop((i%cols*gw,i//cols*gh,(i%cols+1)*gw,(i//cols+1)*gh)).save(out/f'native-cells/F{i+1:02}-guide.png')
    checks=base/f'checks/{action}/{direction}';checks.mkdir(parents=True,exist_ok=False)
    modes=['edge-clip','stray-fragment','matte-residue','edge-fringe']
    def inspect(arg):
        i,mode=arg;path=out/f'native-cells/F{i+1:02}.png'
        result=subprocess.run([sys.executable,'-X','utf8',str(CHECKER),mode,str(path)],capture_output=True,text=True)
        (checks/f'F{i+1:02}-{mode}.stdout.log').write_text(result.stdout,encoding='utf-8');(checks/f'F{i+1:02}-{mode}.stderr.log').write_text(result.stderr,encoding='utf-8')
        return {'frame':f'F{i+1:02}','mode':mode,'exit_code':result.returncode,'meaning':'NO_FLAG'if result.returncode==0 else'FLAG_OR_ERROR_REQUIRES_REVIEW'}
    with ThreadPoolExecutor(max_workers=4)as pool:qc=list(pool.map(inspect,[(i,m)for i in range(n)for m in modes]))
    with Image.open(raw)as atlas:
        for label,color in [('light','#f5f1e7'),('dark','#24343e'),('teal','#007e82')]:
            canvas=Image.new('RGBA',atlas.size,color);canvas.alpha_composite(atlas);canvas.convert('RGB').save(checks/f'{label}-atlas.png')
    alpha=[]
    for i in range(cols*grid_rows):
        path=out/'native-cells'/(f'F{i+1:02}.png'if i<n else f'UNUSED{i+1:02}.png')
        with Image.open(path)as image:
            hist=image.getchannel('A').histogram();alpha.append({'index':i,'occupied_source':i<n,'nonzero':image.width*image.height-hist[0],'alpha_ge128':sum(hist[128:]),'max_alpha':image.getchannel('A').getextrema()[1]})
    findings={'status':'MECHANICAL_QC_COMPLETE_AI_REVIEW_PENDING','checker_sha256':sha(CHECKER),'checker_invocations':len(qc),'flagged_invocations':sum(r['exit_code']!=0 for r in qc),
              'flagged_unique_cells':len({r['frame']for r in qc if r['exit_code']!=0}),'raw_candidate_cells':n,'rows':qc,'native_alpha':alpha,
              'owner_review':'NOT_REVIEWED','raw_edits':0,'hidden_anatomy':'UNKNOWN_UNLESS_OBSERVABLE','export_receipt_sha256':sha(out/'receipt.json')}
    save(checks/'receipt.json',findings)
    publish(base,job,out,inputs,meta,findings)
    with (base/'WORKFLOW.md').open('a',encoding='utf-8')as stream:
        stream.write(f'\nS04-{action}-{direction}：原Luna1次內建回圖，raw SHA `{meta["raw_sha256"]}`、{meta["dimensions"]}，精確call_id output_hint完整來源/SHA核對；保留原圖與所有9窗。{n}原生來源／{len(recipe["exposures"])}曝光、{sum(inputs["timing_ms"])}ms，無逐格變換。{len(qc)}mode檢查／{findings["flagged_invocations"]}旗標，三底已輸出，原Astra與作者覆核尚待。\n')
    import measure_generation_timing_v2 as measure_generation_timing
    measure_generation_timing.measure('M-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    print(json.dumps({'processed':job_id,'native_cells':n,'exposures':len(recipe['exposures']),'qc_flags':findings['flagged_invocations'],'version':f'ATLAS-{action.upper()}-P{base.name[1:]}'}))


def publish(base,job,out,inputs,meta,findings,artifacts=None):
    artifacts=artifacts or{}
    action=inputs['action'];direction=inputs['direction'];vid=f'ATLAS-{action.upper()}-P{base.name[1:]}'
    catalog=read(APP/'viewer/catalog.json');versions=catalog['sequences'];version=next((s for s in versions if s['id']==vid),None)
    if version is None:
        earlier=[s for s in versions if s.get('action')==action and not s['id'].startswith('COMBO-')]
        version={'id':vid,'kind':'sequence','action':action,'directions':dict(earlier[-1]['directions'])if earlier else{},'status':'新動作人物已產製，作者尚未驗收。','summary':[]}
        versions.append(version)
    previous_direction=version['directions'].get(direction)
    rel=lambda p:'../'+lab_relative(p, APP).as_posix()
    motion=read(base/'inputs/motion-catalog.json')['actions'][action];frames=[]
    for i,(source,time)in enumerate(zip(inputs['selected_sources'],inputs['timing_ms'])):
        src=out/f'native-cells/F{source+1:02}.png';frame=out/f'frames/F{i+1:02}.png'
        frames.append({**reference_fields(action,direction,source),'id':f'F{i+1:02}','label':motion['phases'][source]+('（吐氣過渡重用B）'if action=='idle'and i==3 else''),
                       'duration_ms':time,'raw':rel(frame),'sha256':sha(frame),'native_raw':rel(src),'native_sha256':sha(src),
                       'native_source':f'F{source+1:02}','guide':rel(out/f'native-cells/F{source+1:02}-guide.png'),
                       'note':f'新{action}候選；作者尚未驗收。來源原生F{source+1:02}；沒有重畫或逐格置中。',
                       **artifacts.get('frames',{}).get(f'F{i+1:02}',{})})
    version['directions'][direction]={'scope':f'{action}：{inputs["source_cells"]}原生來源／{len(frames)}曝光，{sum(inputs["timing_ms"])}ms；'+('呼吸／步態循環。'if inputs['loop']else'單次。')+'作者尚未驗收。',
        'loop':inputs['loop'],'frames':frames,'source_round':base.name,'raw_atlas':rel(artifacts.get('atlas_path',job/'raw.png')),'atlas_sha256':artifacts.get('atlas_sha256',meta['raw_sha256']),'guide_atlas':rel(artifacts.get('guide_atlas_path',base/f'guides/{action}/{direction}/volume-atlas.png')),
        'extraction':str(lab_relative(out/'receipt.json', APP)),'animation':rel(out/'animation.png')}
    for key in ['atlas_note','source_atlases','atlas_kind']:
        if key in artifacts:version['directions'][direction][key]=artifacts[key]
    same_art=art_binding(previous_direction)==art_binding(version['directions'][direction])
    if same_art and previous_direction.get('reference_correction'):
        version['directions'][direction]['reference_correction']=previous_direction['reference_correction']
        old_frames={x['id']:x for x in previous_direction['frames']}
        for frame in frames:
            for key in ['guide','native_guide']:frame[key]=old_frames[frame['id']][key]
    version['status']=f'{action}目前{len(version["directions"])}/8向有新人物與動畫；程式檢查不等於AI／作者接受。'
    version['summary']=[['方向覆蓋',f'{len(version["directions"])}/8'],['來源',artifacts.get('source_summary','各方向完整原始圖集、全部9窗、timeline與三底檢查保留')],['品質','程式旗標、AI判讀及作者接受分開；作者尚未驗收']]
    save(APP/'viewer/catalog.json',catalog,True)
    qa=read(APP/'viewer/qa-findings.json');previous=[s for s in versions if s.get('action')==action and s['id']!=vid];inherited=qa['versions'].get(previous[-1]['id'],{}).get('directions',{})if previous else{}
    entry=qa['versions'].setdefault(vid,{'directions':dict(inherited),'reviewer':'Original Astra review pending'})
    prior_review=entry['directions'].get(direction)
    keep_review=same_art and prior_review and (not artifacts.get('review_sha256')or prior_review.get('review_sha256')==artifacts['review_sha256'])
    if not keep_review:entry['directions'][direction]={'status':'AI_REVIEW_PENDING','common':[f'{inputs["source_cells"]}原生來源／{artifacts.get("source_image_calls",1)}次模型圖集，非獨立逐格試驗。',f'機械{findings["checker_invocations"]}次檢查、{findings["flagged_invocations"]}旗標；原Astra尚未覆核。'],
        'frames':{},'unknowns':['不可見或不可辨的掌指、握持及承重'],'owner_review':'NOT_REVIEWED','source':str(lab_relative(base/f'checks/{action}/{direction}/receipt.json', APP))}
    if artifacts.get('review_sha256'):entry['directions'][direction]['review_sha256']=artifacts['review_sha256']
    save(APP/'viewer/qa-findings.json',qa,True)
    if artifacts.get('select_for_production',True):
        plan=read(APP/'action-production.json')
        for d in version['directions']:
            clip=next(c for c in plan['clips']if c['action']==action and c['direction']==d)
            if d!=direction and clip.get('selected_version'):continue  # Preserve independently selected derived sources.
            clip.update(production_status='PLAYABLE_DIAGNOSTIC_WITH_LIMITATIONS',selected_version=vid,owner_review='NOT_REVIEWED',owner_note='新動作作者尚未驗收',viewer_url=f'#action={action}&version={vid}&direction={d}&frame=F01')
        produced=sum(c['selected_version']is not None for c in plan['clips']);plan['counts']['existing_playable_diagnostic_clips']=produced;plan['counts']['not_produced_clips']=64-produced
        plan['status']='PRODUCTION_IN_PROGRESS_WITH_RETAINED_LIMITATIONS';save(APP/'action-production.json',plan,True)
    jobs=list((base/'attempts').glob('*/gui-result.json'));stats={'image_calls':len(jobs),'raw_atlases':len(jobs),'raw_candidate_cells':sum(read(p.parent/'inputs.json')['source_cells']for p in jobs),
        'new_owner_accepted_cells':0,'automatic_retries':0,'backing_image_model':'UNKNOWN','scope':'Current round actual raw returns; exposure/candidate/model calls are separate.'}
    save(base/'statistics.json',stats,True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--round',required=True);p.add_argument('--job',required=True);a=p.parse_args()
    try:process(a.round,a.job)
    except Exception as exc:
        base=relocate(APP/'evidence/experiments'/a.round);job=base/'attempts'/a.job
        if(job/'gui-result.json').exists():
            stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
            save(job/('processing-error-'+stamp+'.json'),{'stage':'Native layout/export/QC/publication','error':str(exc),'raw_retained':True,'extra_image_calls':0})
            import measure_generation_timing_v2 as measure_generation_timing
            measure_generation_timing.measure('M-'+stamp)
        raise
