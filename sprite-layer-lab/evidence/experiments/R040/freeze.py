"""Freeze read-only study after independent review, replay and viewer checks."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(path,v):
    with path.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    assert not (BASE/'checkpoints/C001').exists()
    assert read(BASE/'checks/replay.json')['recomputed_profiles_equal']
    assert read(BASE/'checks/viewer-browser.json')['status']=='PASS'
    assert read(BASE/'checks/unittest.json')['exit_code']==0
    assert read(BASE/'reviews/astra-results.json')['measurement_interpretation_supported']
    assert sha(BASE/'inputs/hold-before.json')==sha(APP/'runtime/generation-hold.json')
    assert read(APP/'runtime/generation-hold.json')['active']
    contract=read(BASE/'contracts/trial-v1.json');assert sha(BASE/'width_core.py')==contract['source_code_sha256']
    for r in read(BASE/'checks/input-provenance.json')['sources']:assert sha(APP/r['source'])==sha(APP/r['copy']) if r['source']!='METHOD.md' else sha(APP/r['copy'])==r['sha256']
    old=[]
    for n in range(17,40):
        r=BASE.parent/f'R{n:03d}';p=r/'checkpoints/C001/inventory.json';inv=read(p)
        for row in inv['files']:assert sha(r/row['path'])==row['sha256'],(r.name,row['path'])
        old.append({'round':r.name,'files':len(inv['files']),'inventory_sha256':sha(p)})
    save(BASE/'checks/preservation.json',{'status':'PASS','prior_frozen_inventories':old,'hold_unchanged':True,'all_character_sources_unchanged':True})
    shutil.copyfile(ROOT/'tests/test_r040_projected_width.py',BASE/'checks/test-r040.snapshot.py')
    save(BASE/'checks/final-validation.json',{'status':'PASS','standard_suite':131,'direct_round_controls':8,'replay_component_profiles':2187,'replay_final_profiles':2187,'mesh_sections':9,'prior_frozen_inventories':23,'viewer_diagnostics_decoded':9,'image_calls':0,'new_formal_frames':0,'new_eightframe_animations':0,'owner_acceptance':'NOT_REVIEWED','method_used':'0.28','method_after':'0.29'})
    cp=BASE/'checkpoints/C001';cp.mkdir(parents=True)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(cp/'inventory.json',{'id':'R040-C001','status':'FROZEN_MEASUREMENT_ONLY_NO_CHARACTER_EDIT','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.28','method_after':'0.29','image_calls':0,'new_formal_frames':0,'owner_acceptance':'NOT_REVIEWED','files':files,'corrections':'Append amendments, never rewrite frozen sources'})
    print(json.dumps({'status':'FROZEN','source_files':len(files),'inventory_sha256':sha(cp/'inventory.json')}))
if __name__=='__main__':main()
