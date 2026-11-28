"""Replay the18 diagnostic files; preserve parents and current main selection."""
from datetime import datetime,timezone
import sys,json,subprocess
from PIL import Image
import numpy as np
from prepare import BASE,APP,ROOT,read,save,sha
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked
def main():
    assert not (BASE/'checkpoints/C001').exists();assert read(BASE/'reviews/astra-package.json')['status']=='APPROVED_DIAGNOSTIC_PACKAGE_WITH_LIMITS';trial=read(BASE/'contracts/trial-v1.json');index=read(BASE/'inputs/source-index.json');assert sha(BASE/'inputs/source-index.json')==trial['input_index_sha256']
    for row in index['files']:
        p=BASE/row['copy'] if row['path']=='METHOD.md' else APP/row['path'];assert sha(p)==row['sha256'],row['path']
    for row in read(BASE/'contracts/AD001-historical-baseline-lineage.json')['files']:assert sha(APP/row['path'])==row['sha256']
    replay=APP/'runtime/REPLAY-R052';assert not replay.exists();replay.mkdir();outputs=[]
    for row in read(BASE/'checks/source-attribution.json')['diagnostics']:
        recipe=read((BASE/row['path']).with_suffix('.json'));im,log=compose_locked(recipe,APP);assert log['raster_reads']==recipe['raster_reads'];p=replay/(row['group']+'-'+Path(row['path']).name);im.save(p);assert sha(p)==row['sha256']==sha(BASE/row['path']);outputs.append({'path':row['path'],'sha256':sha(p),'byte_equal':True})
    assert len(outputs)==18 and read(BASE/'checks/viewer-browser.json')['status']=='PASS_TWO_SINGLE_CELL_DIAGNOSTICS_MAIN_PRESERVED'
    cp=APP/'evidence/experiments/R051/checkpoints/C001/inventory.json';assert sha(cp)=='f27ac2e5ad98afb24a5ce22b991c647abafffb98b54d4b0bca6f43b893da3800'
    for row in read(cp)['files']:assert sha(cp.parents[2]/row['path'])==row['sha256']
    parent='0852e6c327c343c427ac0cf17578d001f5e43168';old=json.loads(subprocess.check_output(['git','show',parent+':sprite-layer-lab/viewer/catalog.json'],cwd=ROOT));now=read(APP/'viewer/catalog.json')
    for id in ['R016-V002','R051-INTEGRATED']:
        assert next(v for v in old['versions'] if v['id']==id)==next(v for v in now['versions'] if v['id']==id)
    v=next(v for v in old['versions'] if v['id']=='R016-V002');paths=[(APP/'viewer'/f['image']).resolve().relative_to(ROOT).as_posix() for d in v['directions'].values() for f in d['frames']];assert len(paths)==64;payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(parent+':'+p+'\n' for p in paths).encode());pos=0
    for p in paths:
        end=payload.index(b'\n',pos);h=payload[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert payload[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    assert now['versions'][-1]['id']=='R051-INTEGRATED' and sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    save(BASE/'checks/replay.json',{'status':'PASS18_BYTE_REPLAYS_PARENT760_ORIGINAL64_PRESERVED','outputs':outputs,'replay_files':18,'R051_frozen_files':760,'R016_original64_byte_equal_parent':64,'original_master_entries_unchanged':['R016-V002','R051-INTEGRATED'],'hold_unchanged':True,'art_candidates':0,'new_image_calls':0,'owner_review':'NOT_REVIEWED'})
    from record_workflow_step import record_event
    prefix='evidence/experiments/R052/';record_event(APP,{'event_id':'R052-S05-ARCHIVE','round_id':'R052','actor':'root+existingAstra','action':'atk01','direction':'S','frame':'F02','stage':'archive','archive_scope':'TRIAL','execution':'DONE','verdict':'REVIEW','operation':'兩因來源歸層完成；18診斷可重播，0修圖候選','reason':'修補需下一輪新契約，整袖座省略會開洞，作者尚未驗收','inputs':[prefix+'contracts/trial-v1.json'],'outputs':[prefix+'WORKFLOW.md',prefix+'outcome.json',prefix+'checks/replay.json'],'checks':[{'name':'source_replay','verdict':'PASS','source':prefix+'checks/replay.json'}],'owner_review':{'status':'NOT_REVIEWED','source':None}})
    from build_stage_board import build;build(APP)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(BASE/'checkpoints/C001/inventory.json',{'id':'R052-C001','status':'FROZEN_SOURCE_ATTRIBUTION_NO_REPAIR','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.37','method_after':'0.38','new_image_calls':0,'art_candidates':0,'files':files,'owner_review':{'status':'NOT_REVIEWED'},'corrections':'Append only'})
    print(json.dumps({'status':'R052_FROZEN','files':len(files),'inventory_sha256':sha(BASE/'checkpoints/C001/inventory.json'),'diagnostic_byte_replays':18}))
if __name__=='__main__':
    from pathlib import Path
    main()
