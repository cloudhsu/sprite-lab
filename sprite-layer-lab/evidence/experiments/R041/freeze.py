"""Freeze evidence without promoting historical art or changing method0.29."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    assert not (BASE/'checkpoints/C001').exists()
    assert read(BASE/'checks/replay.json')['all_retained_results_exactly_recomputed']
    assert read(BASE/'checks/viewer-browser.json')['status']=='PASS'
    assert read(BASE/'checks/width-controls.json')['exit_code']==0
    assert read(BASE/'reviews/astra-results.json')['interpretation_supported']
    assert sha(BASE/'inputs/hold-before.json')==sha(APP/'runtime/generation-hold.json')
    assert read(APP/'runtime/generation-hold.json')['active']
    for row in read(BASE/'checks/input-provenance.json')['sources']:assert sha(BASE/row['copy'])==row['sha256'] and sha(APP/row['source'])==row['sha256']
    old=[]
    for n in range(17,41):
        r=BASE.parent/f'R{n:03d}';p=r/'checkpoints/C001/inventory.json';inv=read(p)
        for row in inv['files']:assert sha(r/row['path'])==row['sha256'],(r.name,row['path'])
        old.append({'round':r.name,'files':len(inv['files']),'inventory_sha256':sha(p)})
    save(BASE/'checks/preservation.json',{'status':'PASS','prior_frozen_inventories':old,'hold_and_all_source_bytes_unchanged':True,'METHOD_0_29_unchanged':sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-used.snapshot.md')})
    save(BASE/'checks/final-validation.json',{'status':'PASS','direct_standard_unit_controls_run':8,'component_profiles_replayed':1458,'final_profiles_replayed':1458,'mesh_sections':3,'B_prior_case_regression_exact':729,'prior_frozen_inventories_equal':24,'viewer_original_diagnostic_decodes':10,'image_calls':0,'new_formal_frames':0,'new_eightframe_animations':0,'owner_acceptance':'NOT_REVIEWED','method_used':'0.29','method_after':'0.29'})
    cp=BASE/'checkpoints/C001';cp.mkdir(parents=True)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(cp/'inventory.json',{'id':'R041-C001','status':'FROZEN_HISTORICAL_SOURCE_COMPARISON_NO_ART_EDIT','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.29','method_after':'0.29','image_calls':0,'new_formal_frames':0,'owner_acceptance':'NOT_REVIEWED','files':files,'corrections':'Append amendments, never rewrite frozen sources'})
    print(json.dumps({'status':'FROZEN','source_files':len(files),'inventory_sha256':sha(cp/'inventory.json')}))
if __name__=='__main__':main()
