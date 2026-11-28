"""Byte replay all diagnostic outputs; freeze negative result without rewriting parents."""
from datetime import datetime,timezone
import subprocess,sys,json
import numpy as np
from PIL import Image
from prepare import BASE,APP,ROOT,read,save,sha
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def main():
    assert not (BASE/'checkpoints/C001').exists()
    assert read(BASE/'reviews/astra-package.json')['status']=='APPROVED_NEGATIVE_RESULT_PACKAGE'
    assert read(BASE/'checks/viewer-browser.json')['status']=='PASS'
    contract=read(BASE/'contracts/trial-v1.json')
    for row in contract['inputs']:
        if row.get('copy'):assert sha(BASE/row['copy'])==row['sha256']
        if row['path']!='METHOD.md':assert sha(APP/row['path'])==row['sha256'],row['path']
    assert sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-after-0.34.md')
    replay=APP/'runtime/REPLAY-R048-v2';assert not replay.exists();replay.mkdir();outputs=[]
    for rp in sorted((BASE/'composites').rglob('*.json')):
        recipe=read(rp);image,log=compose_locked(recipe,APP);assert log['raster_reads']==recipe['raster_reads'];expected=rp.with_suffix('.png');assert np.array_equal(np.asarray(image),np.asarray(Image.open(expected).convert('RGBA')))
        p=replay/(rp.parent.name+'-'+rp.stem+'.png');image.save(p);assert sha(p)==sha(expected)==recipe['final_sha256'];outputs.append({'path':expected.relative_to(BASE).as_posix(),'sha256':sha(p),'byte_equal':True})
    assert len(outputs)==30
    parent='7b2986a13850eba297eec99e0e2cb774ca4852a2';old=json.loads(subprocess.check_output(['git','show',parent+':sprite-layer-lab/viewer/catalog.json'],cwd=ROOT));original=next(v for v in old['versions'] if v['id']=='R016-V002');current=next(v for v in read(APP/'viewer/catalog.json')['versions'] if v['id']=='R016-V002');assert original==current
    paths=[(APP/'viewer'/f['image']).resolve().relative_to(ROOT).as_posix() for d in original['directions'].values() for f in d['frames']];assert len(paths)==64
    payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(parent+':'+p+'\n' for p in paths).encode());pos=0
    for p in paths:
        end=payload.index(b'\n',pos);head=payload[pos:end].split();assert head[1]==b'blob';size=int(head[2]);assert payload[end+1:end+1+size]==(ROOT/p).read_bytes(),p;pos=end+size+2
    prior=BASE.parent/'R047';inventory=read(prior/'checkpoints/C001/inventory.json');assert len(inventory['files'])==124
    for row in inventory['files']:assert sha(prior/row['path'])==row['sha256']
    assert not list((BASE/'sequences').iterdir()) and not list((BASE/'previews').iterdir())
    assert not (BASE/'composites/NW-CONTROL').exists() and not (BASE/'composites/NW-SINGLE-SOURCE').exists()
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    failures=list((BASE/'checks').glob('viewer-failure-*.json'));assert len(failures)==1
    save(BASE/'checks/replay.json',{'status':'PASS_ALL30_DIAGNOSTIC_BYTE_REPLAYS','outputs':outputs,'control_and_ablation_PNGs':30,'original_R016_catalog_entry_unchanged':True,'original64_PNGs_byte_equal_to_parent':64,'R047_frozen_files_unchanged':124,'generation_hold_byte_equal':True,'method_after':'0.34','NW_direction_export':'NOT_RUN_PREFLIGHT_FAILED','image_calls':0,'source_RGBA_edits':0,'browser_initial_failure':'One verificationselector g.node didnotmatch actual rect[data-node-id]. Initialscript/error preserved; corrected47actualimage decodesPASS. Renderer itself notchanged.','browser_failure_files':[p.relative_to(BASE).as_posix() for p in failures]})
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(BASE/'checkpoints/C001/inventory.json',{'id':'R048-C001','status':'FROZEN_NEGATIVE_NW_PREFLIGHT_SOURCE_ORDER_GATE','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.33','method_after':'0.34','image_calls':0,'direction_policy_candidates':0,'owner_review':{'status':'NOT_REVIEWED'},'files':files,'corrections':'Append amendments; do not rewrite frozen evidence'})
    print(__import__('json').dumps({'status':'FROZEN','files':len(files),'inventory_sha256':sha(BASE/'checkpoints/C001/inventory.json'),'replayed_PNGs':30,'original64_preserved':64}))

if __name__=='__main__':main()
