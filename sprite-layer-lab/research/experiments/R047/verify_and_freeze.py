"""Replay all exposures, preserve original64 bytes, then freeze the diagnostic."""
from datetime import datetime,timezone
import sys,shutil,json,subprocess
import numpy as np
from PIL import Image
from prepare import BASE,APP,read,save,sha
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def main():
    assert not (BASE/'checkpoints/C001').exists()
    browser=read(BASE/'checks/viewer-browser.json');assert browser['status']=='PASS' and browser['observed_phase_order']==[0,1,2,3,4,5,6,7,0]
    contract=read(BASE/'contracts/trial-v1.json')
    for row in contract['inputs']:
        if row.get('copy'):assert sha(BASE/row['copy'])==row['sha256']
        if row['path']!='METHOD.md':assert sha(APP/row['path'])==row['sha256'],row['path']
    assert sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-after-0.33.md')
    replay=APP/'runtime/REPLAY-R047';assert not replay.exists();replay.mkdir();outputs=[]
    for group in ['CONTROL','SINGLE-SOURCE']:
        folder=replay/group;folder.mkdir();images=[]
        for i in range(1,9):
            key=f'F{i:02}';recipe=read(BASE/'composites'/group/(key+'.json'));image,log=compose_locked(recipe,APP)
            assert log['raster_reads']==recipe['raster_reads'];p=folder/(key+'.png')
            if i==8:assert np.array_equal(np.asarray(image),np.asarray(images[0]));shutil.copyfile(folder/'F01.png',p)
            else:image.save(p)
            assert sha(p)==recipe['final_sha256']==sha(BASE/'composites'/group/p.name);outputs.append({'path':'composites/'+group+'/'+p.name,'sha256':sha(p),'byte_exact':True});images.append(image)
        for scale in [1254,512]:
            ims=[im.resize((scale,scale),Image.Resampling.NEAREST) for im in images];p=replay/(group+'-'+str(scale)+'-loop.apng');ims[0].save(p,format='PNG',save_all=True,append_images=ims[1:],duration=[90,90,140,65,65,95,110,90],loop=0,disposal=0,blend=0);assert sha(p)==sha(BASE/'previews'/p.name);outputs.append({'path':'previews/'+p.name,'sha256':sha(p),'byte_exact':True})
    # Verify actual bytes, not only an unchanged path or index status.
    root=APP.parent;parent='04c84ee8335db2716ebb23c68cd85e4855b0ab3f'
    catbytes=subprocess.check_output(['git','show',parent+':sprite-layer-lab/viewer/catalog.json'],cwd=root);old=json.loads(catbytes);original=next(v for v in old['versions'] if v['id']=='R016-V002');current=next(v for v in read(APP/'viewer/catalog.json')['versions'] if v['id']=='R016-V002');assert original==current
    paths=[(APP/'viewer'/f['image']).resolve().relative_to(root).as_posix() for d in original['directions'].values() for f in d['frames']];assert len(paths)==64
    data=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(parent+':'+p+'\n' for p in paths).encode());pos=0
    for name in paths:
        end=data.index(b'\n',pos);head=data[pos:end].split();assert head[1]==b'blob';size=int(head[2]);assert data[end+1:end+1+size]==(root/name).read_bytes(),name;pos=end+size+2
    for i in range(1,9):
        a=np.asarray(Image.open(BASE/'composites/CONTROL'/f'F{i:02}.png').convert('RGBA'));b=np.asarray(Image.open(BASE/'composites/SINGLE-SOURCE'/f'F{i:02}.png').convert('RGBA'));assert np.array_equal(a[850:,:,:],b[850:,:,:])
    parents=[]
    for name,count in [('R045',44),('R046',75)]:
        folder=BASE.parent/name;p=folder/'checkpoints/C001/inventory.json';v=read(p);assert len(v['files'])==count
        for row in v['files']:assert sha(folder/row['path'])==row['sha256']
        parents.append({'round':name,'files':count,'inventory_sha256':sha(p)})
    save(BASE/'checks/replay.json',{'status':'PASS_ALL_SOURCE_BYTE_REPLAYS','outputs':outputs,'byte_equal_outputs':20,'distinct_replayed_contents':len({v['sha256'] for v in outputs}),'original_R016_catalog_entry_unchanged':True,'original64_PNGs_byte_equal_to_parent':64,'lowerbody_rows850_to1254_A_B_RGBA_equal_frames':8,'reference_ground_pivot_unchanged':'627,959.7679596858778,all8phases; no footanatomy orgroundcontact acceptance implied','source_index_files':85,'parents_preserved':parents,'generation_hold_byte_equal':sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')})
    from record_workflow_step import record_event
    prefix='evidence/experiments/R047/';coverage=[f'F{i:02}' for i in range(1,9)];manifest={'path':prefix+'checks/sequence-stage-manifest.json','kind':'SEQUENCE_MANIFEST'}
    record_event(APP,{'event_id':'R047-S05-REUSED-SOURCES','round_id':'R047','actor':'root','action':'atk01','direction':'NE','frame':'CLIP','stage':'generate','execution':'DONE','verdict':'NOT_APPLICABLE','frame_coverage':coverage,'operation':'不呼叫產圖；沿用85檔已釘hash的原始部件與完整父來源','reason':'此輪只比較既有來源政策，沒有新模型回圖','inputs':[prefix+'inputs/source-index.json'],'outputs':[manifest,prefix+'checks/replay.json'],'checks':[{'name':'source_reuse','verdict':'PASS','source':prefix+'checks/replay.json'}]})
    record_event(APP,{'event_id':'R047-S06-ARCHIVE','round_id':'R047','actor':'root+existingAstra','action':'atk01','direction':'NE','frame':'CLIP','stage':'archive','archive_scope':'TRIAL','execution':'DONE','verdict':'REVIEW','operation':'NE完整八格來源政策候選保留，原64格不替換；正式接受0','reason':'三底及七獨特相位支持甲緣一致與可見接合，共同缺陷及live感知未知保留','inputs':[prefix+'contracts/trial-v1.json'],'outputs':[prefix+'outcome.json',prefix+'checks/replay.json',prefix+'WORKFLOW.md'],'checks':[{'name':'software_playback','verdict':'PASS','source':prefix+'checks/viewer-browser.json'},{'name':'AI_art_scope','verdict':'REVIEW','source':prefix+'reviews/astra-art.json'}]})
    from build_stage_board import build;build(APP)
    cp=BASE/'checkpoints/C001';cp.mkdir(parents=True);files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(cp/'inventory.json',{'id':'R047-C001','status':'FROZEN_NE_COMPLETE8_SOURCE_POLICY_CANDIDATE_WITH_LIMITS','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.32','method_after':'0.33','image_calls':0,'direction_policy_candidates':1,'owner_acceptance':'NOT_REVIEWED','files':files,'corrections':'Append amendments; never overwrite frozen artifacts'})
    print(json.dumps({'status':'FROZEN','source_files':len(files),'inventory_sha256':sha(cp/'inventory.json'),'byte_replay_outputs':20,'original64_preserved':64}))

if __name__=='__main__':main()
