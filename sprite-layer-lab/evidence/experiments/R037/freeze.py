"""Final source, exact-replay and preservation checks for the diagnostic pair."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,sys
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    assert not (BASE/'checkpoints/C001').exists()
    report=read(BASE/'checks/viewer-browser.json');assert report['status']=='PASS' and report['prior_catalog_versions_identical']==95
    assert read(BASE/'checks/composition.json')['outside_mapped_window_changed_pixels']==0
    for row in read(BASE/'contracts/trial-v1.json')['fixed_inputs']:assert sha(APP/row['source'])==sha(APP/row['copy'])==row['sha256'],row['source']
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    sys.path.insert(0,str(APP/'tools'));from export_locked_frame import compose_locked
    outputs=[]
    for group in ['CONTROL','CANDIDATE']:
        recipe=read(BASE/'composites'/(group+'.json'));im,log=compose_locked(recipe,APP)
        assert np.array_equal(np.array(im),np.array(Image.open(BASE/'composites'/(group+'.png')).convert('RGBA')))
        assert log['guide_raster_reads']==0 and log['initial_canvas_rgba']==[0,0,0,0]
        outputs.append({'group':group,'sha256':sha(BASE/'composites'/(group+'.png')),'replay_changed_pixels':0})
    old=[]
    for n in range(17,37):
        r=BASE.parent/f'R{n:03d}';p=r/'checkpoints/C001/inventory.json';inv=read(p)
        for row in inv['files']:assert sha(r/row['path'])==row['sha256'],(r.name,row['path'])
        old.append({'round':r.name,'source_files':len(inv['files']),'inventory_sha256':sha(p)})
    save(BASE/'checks/preservation.json',{'status':'PASS','prior_frozen_inventories':old,'generation_hold_unchanged':True})
    snapshots=BASE/'checks/executed-viewer-source';snapshots.mkdir()
    for name in ['index.html','composite-preview.js']:shutil.copyfile(APP/'viewer'/name,snapshots/name)
    shutil.copyfile(APP/'tools/export_locked_frame.py',BASE/'checks/export_locked_frame.snapshot.py')
    save(BASE/'checks/final-validation.json',{'status':'PASS','exact_replays':outputs,'input_pairs_unchanged':19,'prior_frozen_inventories_unchanged':20,
        'prior_catalog_versions_unchanged':95,'new_viewer_entries':2,'actual_layer_xray50percent':'PASS','old_viewer_formal_default':'UNCHANGED',
        'workflow_sources':126,'new_image_calls':0,'new_formal_frames':0,'new_direction_animations':0,'method_used':'0.26','method_after':'0.26','owner_acceptance':'NOT_REVIEWED'})
    cp=BASE/'checkpoints/C001';cp.mkdir(parents=True)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(cp/'inventory.json',{'id':'R037-C001','status':'FROZEN_FULLBODY_DIAGNOSTIC_GEOMETRY_UNKNOWN','recorded_at_utc':datetime.now(timezone.utc).isoformat(),
        'image_calls':0,'new_formal_frames':0,'owner_acceptance':'NOT_REVIEWED','method_used':'0.26','method_after':'0.26','files':files,'corrections':'Append amendments, never rewrite frozen sources'})
    print(json.dumps({'status':'FROZEN','source_files':len(files),'inventory_sha256':sha(cp/'inventory.json')}))


if __name__=='__main__':main()
