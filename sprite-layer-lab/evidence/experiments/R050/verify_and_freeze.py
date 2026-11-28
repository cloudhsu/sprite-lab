"""Replay the complete NW policy and freeze only after separate visual and UI gates."""
from datetime import datetime,timezone
import json,sys,subprocess,shutil
import numpy as np
from PIL import Image
from prepare import BASE,APP,ROOT,read,save,sha
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def main():
    assert not (BASE/'checkpoints/C001').exists();assert read(BASE/'reviews/astra-package.json')['status']=='APPROVED_NW_FULL_POLICY_PACKAGE'
    browser=read(BASE/'checks/viewer-browser.json');assert browser['status']=='PASS' and browser['observed_phase_order']==[0,1,2,3,4,5,6,7,0]
    trial=read(BASE/'contracts/trial-v1.json')
    for row in trial['inputs']:
        if row.get('copy'):assert sha(BASE/row['copy'])==row['sha256']
        if row['path']!='METHOD.md':assert sha(APP/row['path'])==row['sha256'],row['path']
    assert sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-after-0.36.md')
    replay=APP/'runtime/REPLAY-R050';assert not replay.exists();replay.mkdir();outputs=[]
    for group in ['CONTROL','POLICY']:
        folder=replay/group;folder.mkdir();images=[]
        for i in range(1,9):
            key=f'F{i:02}';recipe=read(BASE/'composites'/group/(key+'.json'));image,log=compose_locked(recipe,APP);assert log['raster_reads']==recipe['raster_reads'];p=folder/(key+'.png')
            if i==8:assert np.array_equal(np.asarray(image),np.asarray(images[0]));shutil.copyfile(folder/'F01.png',p)
            else:image.save(p)
            assert sha(p)==recipe['final_sha256']==sha(BASE/'composites'/group/p.name);outputs.append({'path':'composites/'+group+'/'+p.name,'sha256':sha(p),'byte_equal':True});images.append(image)
        for size in [1254,512]:
            ims=[im.resize((size,size),Image.Resampling.NEAREST) for im in images];p=replay/(group+'-'+str(size)+'-loop.apng');ims[0].save(p,format='PNG',save_all=True,append_images=ims[1:],duration=[90,90,140,65,65,95,110,90],loop=0,disposal=0,blend=0);assert sha(p)==sha(BASE/'previews'/p.name);outputs.append({'path':'previews/'+p.name,'sha256':sha(p),'byte_equal':True})
    previous=[]
    for name,count in [('R048',232),('R049',73)]:
        folder=BASE.parent/name;cp=folder/'checkpoints/C001/inventory.json';iv=read(cp);assert len(iv['files'])==count
        for row in iv['files']:assert sha(folder/row['path'])==row['sha256']
        previous.append({'round':name,'files':count,'inventory_sha256':sha(cp)})
    parent='f7fed927d49937305f68b0363c17cc5e7ee9346d';old=json.loads(subprocess.check_output(['git','show',parent+':sprite-layer-lab/viewer/catalog.json'],cwd=ROOT));original=next(v for v in old['versions'] if v['id']=='R016-V002');assert original==next(v for v in read(APP/'viewer/catalog.json')['versions'] if v['id']=='R016-V002')
    paths=[(APP/'viewer'/f['image']).resolve().relative_to(ROOT).as_posix() for d in original['directions'].values() for f in d['frames']];assert len(paths)==64
    payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(parent+':'+p+'\n' for p in paths).encode());pos=0
    for p in paths:
        end=payload.index(b'\n',pos);h=payload[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert payload[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    save(BASE/'checks/replay.json',{'status':'PASS_ALL20_BYTE_REPLAYS_AND_PARENTS','outputs':outputs,'byte_equal_outputs':20,'distinct_output_contents':len({v['sha256'] for v in outputs}),'original64_PNGs_byte_equal_to_parent':64,'R016_original_catalog_entry_unchanged':True,'parents_preserved':previous,'generation_hold_byte_equal':True,'owner_review':{'status':'NOT_REVIEWED'}})
    from record_workflow_step import record_event
    prefix='evidence/experiments/R050/';coverage=[f'F{i:02}' for i in range(1,9)];manifest={'path':prefix+'checks/sequence-stage-manifest.json','kind':'SEQUENCE_MANIFEST'}
    record_event(APP,{'event_id':'R050-S05-REUSE','round_id':'R050','actor':'root','action':'atk01','direction':'NW','frame':'CLIP','stage':'generate','execution':'DONE','verdict':'NOT_APPLICABLE','frame_coverage':coverage,'operation':'沿111份已釘來源，F07重用原值衍生層；無新模型回圖','reason':'本輪比較方向來源政策，不把曝光或重用候選當產圖呼叫','inputs':[prefix+'contracts/trial-v1.json'],'outputs':[manifest,prefix+'checks/replay.json'],'checks':[{'name':'source_reuse','verdict':'PASS','source':prefix+'checks/replay.json'}]})
    record_event(APP,{'event_id':'R050-S06-ARCHIVE','round_id':'R050','actor':'root+existingAstra','action':'atk01','direction':'NW','frame':'CLIP','stage':'archive','archive_scope':'TRIAL','execution':'DONE','verdict':'REVIEW','operation':'完整NW八格候選保留；三底接合與甲族有支持，作者尚未驗收','reason':'技術／AI／主觀live與作者接受分欄，原紫邊與掌足未知保留','inputs':[prefix+'contracts/trial-v1.json'],'outputs':[prefix+'outcome.json',prefix+'WORKFLOW.md',prefix+'checks/replay.json'],'checks':[{'name':'software_playback','verdict':'PASS','source':prefix+'checks/viewer-browser.json'},{'name':'AI_ordered_stills','verdict':'REVIEW','source':prefix+'reviews/astra-art.json'}]})
    from build_stage_board import build;build(APP)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(BASE/'checkpoints/C001/inventory.json',{'id':'R050-C001','status':'FROZEN_NW_FULL8_SOURCE_POLICY_CANDIDATE','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.35','method_after':'0.36','image_calls':0,'direction_policy_candidates':1,'owner_review':{'status':'NOT_REVIEWED'},'files':files,'corrections':'Append amendments, do not rewrite frozen evidence'})
    print(json.dumps({'status':'FROZEN','files':len(files),'inventory_sha256':sha(BASE/'checkpoints/C001/inventory.json'),'byte_replays':20}))

if __name__=='__main__':main()
