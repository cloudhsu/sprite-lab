"""Exact replay of all4derived layers,2frames and4APNG packages."""
from datetime import datetime,timezone
import sys,json,subprocess
from PIL import Image
import numpy as np
from prepare import BASE,APP,ROOT,read,save,sha
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked
def main():
    assert not (BASE/'checkpoints/C001').exists();assert read(BASE/'reviews/astra-package.json')['status']=='APPROVED_LOCAL_CANDIDATE_PACKAGE_WITH_LIMITS';trial=read(BASE/'contracts/trial-v1.json');index=read(BASE/'inputs/source-index.json');assert sha(BASE/'inputs/source-index.json')==trial['input_index_sha256']
    for row in index['files']:
        p=BASE/row['copy'] if row['path']=='METHOD.md' else APP/row['path'];assert sha(p)==row['sha256'],row['path']
    assert sha(BASE/'masks/sleeve-interior-band1254.png')==trial['mask_sha256'];mask=np.asarray(Image.open(BASE/'masks/sleeve-interior-band1254.png'))>0;assert int(mask.sum())==65
    replay=APP/'runtime/REPLAY-R053';assert not replay.exists();replay.mkdir();outputs=[]
    for v in read(BASE/'checks/composition.json')['source_carrier_partitions']:
        a=np.asarray(Image.open(APP/v['source_original']).convert('RGBA')).copy();a[mask]=0;out=replay/Path(v['derived']).name;Image.fromarray(a).save(out);assert sha(out)==v['derived_sha256'];outputs.append({'path':Path(v['derived']).relative_to(BASE.relative_to(APP)).as_posix(),'sha256':sha(out),'byte_equal':True})
    full=np.asarray(Image.open(APP/index['complete_RIGHT']).convert('RGBA'));patch=np.zeros_like(full);patch[mask]=full[mask];out=replay/'RIGHT-complete-sleeve-band1254.png';Image.fromarray(patch).save(out);assert sha(out)==sha(BASE/'layers'/out.name);outputs.append({'path':'layers/'+out.name,'sha256':sha(out),'byte_equal':True})
    images={}
    for group in ['CONTROL','CANDIDATE']:
        recipe=read(BASE/'composites'/(group+'.json'));im,log=compose_locked(recipe,APP);assert log['raster_reads']==recipe['raster_reads'];out=replay/(group+'.png');im.save(out);assert sha(out)==recipe['final_sha256']==sha(BASE/'composites'/out.name);images[group]=im;outputs.append({'path':'composites/'+out.name,'sha256':sha(out),'byte_equal':True})
        sequence=read(BASE/'sequences'/(group+'.json'));ims=[Image.open(APP/v['image']).convert('RGBA').resize((512,512),Image.Resampling.NEAREST) for v in sequence['frames']];durations=[v['duration_ms'] for v in sequence['frames']];assert durations==[90,90,140]
        for mode,plays in [('once',1),('diagnostic-loop',0)]:
            name=group+'-3phase-'+mode+'.apng';out=replay/name;ims[0].save(out,format='PNG',save_all=True,append_images=ims[1:],duration=durations,loop=plays,disposal=0,blend=0);assert sha(out)==sha(BASE/'previews'/name);outputs.append({'path':'previews/'+name,'sha256':sha(out),'byte_equal':True})
    assert len(outputs)==10;control=np.asarray(images['CONTROL']);candidate=np.asarray(images['CANDIDATE']);assert np.array_equal(candidate[mask],full[mask]) and np.array_equal(candidate[~mask],control[~mask]);assert read(BASE/'checks/viewer-browser.json')['status']=='PASS_FOUR_VIEWS_TWO3PHASE_ONCE_MAIN_UNCHANGED'
    parents=[]
    for name,count,expected in [('R052',100,'7622d6754e38685ec9c89a59fec2ea55dc519850a002803d217d4c37dd594bf5'),('R051',760,'f27ac2e5ad98afb24a5ce22b991c647abafffb98b54d4b0bca6f43b893da3800')]:
        folder=BASE.parent/name;cp=folder/'checkpoints/C001/inventory.json';assert sha(cp)==expected;iv=read(cp);assert len(iv['files'])==count
        for row in iv['files']:assert sha(folder/row['path'])==row['sha256']
        parents.append({'id':name,'files':count,'inventory_sha256':expected})
    old=json.loads(subprocess.check_output(['git','show','0852e6c327c343c427ac0cf17578d001f5e43168:sprite-layer-lab/viewer/catalog.json'],cwd=ROOT));now=read(APP/'viewer/catalog.json')
    for id in ['R016-V002','R051-INTEGRATED']:assert next(v for v in old['versions'] if v['id']==id)==next(v for v in now['versions'] if v['id']==id)
    assert now['versions'][-1]['id']=='R051-INTEGRATED' and sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    save(BASE/'checks/replay.json',{'status':'PASS10_BYTE_REPLAYS_PARENT860_FILES_PRESERVED','outputs':outputs,'byte_replay_outputs':10,'derived_layers':4,'frames':2,'APNG':4,'parents':parents,'master_entries_unchanged':['R016-V002','R051-INTEGRATED'],'R016_original64_preservation_source':'R052checks/replay.json independentlyverified against0852e6c; plusfinalGitwhitelist/audit coversfrozenR016 sources','hold_unchanged':True,'mask_inside_equals_parent':True,'mask_outside_equals_original':True,'owner_review':'NOT_REVIEWED'})
    from record_workflow_step import record_event
    prefix='evidence/experiments/R053/';record_event(APP,{'event_id':'R053-S07-ARCHIVE','round_id':'R053','actor':'root+existingAstra','action':'atk01','direction':'S','frame':'F02','stage':'archive','archive_scope':'TRIAL','execution':'DONE','verdict':'REVIEW','operation':'保留65點袖內帶局部候選；殘線與尖角保留，主八向不改','reason':'10檔精確重播與三格軟體播放通過，不當完整方向或作者接受','inputs':[prefix+'contracts/trial-v1.json'],'outputs':[prefix+'WORKFLOW.md',prefix+'outcome.json',prefix+'checks/replay.json'],'checks':[{'name':'source_replay','verdict':'PASS','source':prefix+'checks/replay.json'},{'name':'sequence_playback','verdict':'PASS','source':prefix+'checks/viewer-browser.json'},{'name':'local_art_disposition','verdict':'REVIEW','source':prefix+'reviews/astra-art.json'}],'owner_review':{'status':'NOT_REVIEWED','source':None}})
    from build_stage_board import build;build(APP)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(BASE/'checkpoints/C001/inventory.json',{'id':'R053-C001','status':'FROZEN_LOCAL65POINT_CANDIDATE_PARTIAL_IMPROVEMENT','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.38','method_after':'0.39','image_calls':0,'art_frame_candidates':1,'files':files,'owner_review':{'status':'NOT_REVIEWED'},'corrections':'Append only'})
    print(json.dumps({'status':'R053_FROZEN','files':len(files),'inventory_sha256':sha(BASE/'checkpoints/C001/inventory.json'),'byte_replays':10}))
if __name__=='__main__':
    from pathlib import Path
    main()
