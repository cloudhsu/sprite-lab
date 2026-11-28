"""Independent from-scratch raster replay and direct-parent preservation, then freeze."""
from datetime import datetime,timezone
from pathlib import Path
import sys,shutil,json
import numpy as np
from PIL import Image
from prepare import BASE,APP,read,save,sha
from edge_core import transfer
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def main():
    assert not (BASE/'checkpoints/C001').exists()
    assert read(BASE/'checks/viewer-browser.json')['status']=='PASS'
    assert read(BASE/'checks/unit-tests.json')['exit_code']==0
    root=APP/'runtime/REPLAY-R044';assert not root.exists();root.mkdir()
    source=np.asarray(Image.open(BASE/'inputs/SOCKET-below-sleeve1254.png').convert('RGBA'));mapping=np.array(read(BASE/'contracts/donor-map.json')['rows'],dtype=np.int32)
    im=Image.fromarray(transfer(source,mapping));im.save(root/'SOCKET-RGB-B1254.png');assert sha(root/'SOCKET-RGB-B1254.png')==sha(BASE/'layers/SOCKET-RGB-B1254.png')
    outputs=[{'path':'layers/SOCKET-RGB-B1254.png','byte_exact':True}]
    for group in ['CONTROL','RGB-B']:
        recipe=read(BASE/'composites'/(group+'.json'));image,log=compose_locked(recipe,APP);image.save(root/(group+'.png'));assert sha(root/(group+'.png'))==sha(BASE/'composites'/(group+'.png'))
        outputs.append({'path':'composites/'+group+'.png','byte_exact':True})
        frames=[Image.open(BASE/'inputs/F02-common.png').convert('RGBA'),image,Image.open(BASE/'inputs/F04-common.png').convert('RGBA')]
        for scale in [1254,512]:
            ims=[im.resize((scale,scale),Image.Resampling.NEAREST) for im in frames];path=root/(group+'-'+str(scale)+'-once.apng')
            ims[0].save(path,format='PNG',save_all=True,append_images=ims[1:],duration=[90,140,65],loop=1,disposal=0,blend=0)
            assert sha(path)==sha(BASE/'previews'/path.name);outputs.append({'path':'previews/'+path.name,'byte_exact':True})
    save(BASE/'checks/replay.json',{'status':'PASS_BYTE_EXACT_FROM_SOURCE','outputs':outputs,'independent_pixel_edits':0,'scope':'Three art rasters plus four transparent APNGs; paired annotated APNG decode checked separately','runtime_cache_ignored':True})
    parents=[]
    for name in ['R037','R038','R043']:
        p=BASE.parent/name/'checkpoints/C001/inventory.json';inv=read(p)
        for row in inv['files']:assert sha(p.parents[2]/row['path'])==row['sha256'],(name,row['path'])
        parents.append({'round':name,'files_checked':len(inv['files']),'inventory_sha256':sha(p)})
    for v in read(BASE/'inputs/source-manifest.json')['files']:
        assert sha(APP/v['copy'])==v['sha256']
        if v['source']!='METHOD.md':assert sha(APP/v['source'])==v['sha256'],v['source']
    assert sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-after-0.31.md')
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    save(BASE/'checks/preservation.json',{'status':'PASS','direct_frozen_parent_checks':parents,'initial_source_copies':14,'METHOD':'0.30 snapshot kept; after0.31 exact current','generation_hold_byte_unchanged':True,'old_sources_modified':False})
    shutil.copyfile(APP.parent/'tests/test_r044_local_rgb.py',BASE/'checks/test_r044_local_rgb.py.snapshot')
    from record_workflow_step import record_event
    prefix='evidence/experiments/R044/'
    record_event(APP,{'event_id':'R044-S07-ARCHIVE','round_id':'R044','actor':'root+existingAstra','action':'atk01','direction':'SE','frame':'CLIP','stage':'archive','archive_scope':'TRIAL','execution':'DONE','verdict':'REVIEW','operation':'局部修色候選保留，原圖層與短序列凍結；非完整方向採用','reason':'三底局部改善但仍有灰紫／平色，live動作未知','inputs':[prefix+'contracts/trial-v1.json'],'outputs':[prefix+'WORKFLOW.md',prefix+'outcome.json',prefix+'checks/replay.json',prefix+'checks/preservation.json'],'checks':[{'name':'replay','verdict':'PASS','source':prefix+'checks/replay.json'},{'name':'local_art','verdict':'REVIEW','source':prefix+'reviews/astra-art.json'}]})
    from build_stage_board import build;build(APP)
    cp=BASE/'checkpoints/C001';cp.mkdir(parents=True)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(cp/'inventory.json',{'id':'R044-C001','status':'FROZEN_LOCAL_RGB_IMPROVEMENT_WITH_LIMITS','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.30','method_after':'0.31','image_calls':0,'derived_candidates':1,'owner_acceptance':'NOT_REVIEWED','files':files,'corrections':'Append amendments; never overwrite frozen files'})
    print(json.dumps({'status':'FROZEN','files':len(files),'inventory_sha256':sha(cp/'inventory.json'),'byte_replay_outputs':len(outputs)}))

if __name__=='__main__':main()
