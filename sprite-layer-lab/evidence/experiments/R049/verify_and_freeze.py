"""Freeze the reproducible local result before a separate NW direction contract."""
from datetime import datetime,timezone
import subprocess,sys,json
import numpy as np
from PIL import Image
from prestudy import BASE,APP,ROOT,read,save,sha
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def main():
    assert read(BASE/'reviews/astra-package.json')['status']=='APPROVED_LOCAL_PACKAGE'
    assert read(BASE/'checks/viewer-browser.json')['status']=='PASS'
    assert not (BASE/'checkpoints/C001').exists();contract=read(BASE/'contracts/trial-v1.json')
    for row in contract['inputs']:
        if row.get('copy'):assert sha(BASE/row['copy'])==row['sha256']
        if row['path']!='METHOD.md':assert sha(APP/row['path'])==row['sha256'],row['path']
    assert sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-after-0.35.md')
    replay=APP/'runtime/REPLAY-R049';assert not replay.exists();replay.mkdir();outputs=[]
    for key in ['A','B','C','D','E']:
        recipe=read(BASE/'composites'/(key+'.json'));image,log=compose_locked(recipe,APP);assert log['raster_reads']==recipe['raster_reads'];p=replay/(key+'.png');image.save(p);assert sha(p)==recipe['final_sha256']==sha(BASE/'composites'/p.name);outputs.append({'path':'composites/'+p.name,'sha256':sha(p),'byte_exact':True})
    oldbody=np.asarray(Image.open(APP/next(v['source'] for v in read(APP/contract['fixed_case']['recipe'])['layers'] if v['id']=='BODY-old-pauldron-cleared')).convert('RGBA'));remaining=np.asarray(Image.open(BASE/'layers/BODY-minus-core1254.png').convert('RGBA'));core=np.asarray(Image.open(BASE/'layers/OLD-CAP-core1254.png').convert('RGBA'));assert np.array_equal(remaining.astype('uint16')+core.astype('uint16'),oldbody.astype('uint16'))
    previous=BASE.parent/'R048';iv=read(previous/'checkpoints/C001/inventory.json');assert len(iv['files'])==232
    for row in iv['files']:assert sha(previous/row['path'])==row['sha256']
    parent='f7fed927d49937305f68b0363c17cc5e7ee9346d';old=json.loads(subprocess.check_output(['git','show',parent+':sprite-layer-lab/viewer/catalog.json'],cwd=ROOT));original=next(v for v in old['versions'] if v['id']=='R016-V002');assert original==next(v for v in read(APP/'viewer/catalog.json')['versions'] if v['id']=='R016-V002')
    paths=[(APP/'viewer'/f['image']).resolve().relative_to(ROOT).as_posix() for d in original['directions'].values() for f in d['frames']];assert len(paths)==64
    payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(parent+':'+p+'\n' for p in paths).encode());pos=0
    for p in paths:
        end=payload.index(b'\n',pos);h=payload[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert payload[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    save(BASE/'checks/replay.json',{'status':'PASS_5_BYTE_REPLAYS_AND_PARENT_PRESERVATION','outputs':outputs,'byte_equal_PNGs':5,'distinct_output_contents':4,'original64_PNGs_byte_equal_parent':64,'R016_catalog_entry_unchanged':True,'R048_frozen_files_unchanged':232,'BODY_partition_reconstruction':'PASS_UINT16','hold_byte_unchanged':True,'new_direction_animation':0})
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(BASE/'checkpoints/C001/inventory.json',{'id':'R049-C001','status':'FROZEN_LOCAL_CORE_ORDER_E_SUPPORTED','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.34','method_after':'0.35','image_calls':0,'art_candidates':1,'full_direction_candidates':0,'owner_review':{'status':'NOT_REVIEWED'},'files':files,'corrections':'Append amendments, no frozenrewrite'})
    print(json.dumps({'status':'FROZEN','files':len(files),'inventory_sha256':sha(BASE/'checkpoints/C001/inventory.json')}))

if __name__=='__main__':main()
