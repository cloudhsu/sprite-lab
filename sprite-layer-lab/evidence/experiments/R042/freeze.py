"""Freeze failed source, successful restoration and exact preflight evolution."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    assert not (BASE/'checkpoints/C001').exists()
    assert read(BASE/'checks/viewer-browser.json')['status']=='PASS'
    assert read(BASE/'checks/replay.json')['exact_raster_count']==4
    assert read(BASE/'checks/preflight-unit-v2-result.json')['exit_code']==0
    assert not (BASE/'composites/F02-CANDIDATE.png').exists()
    proof=read(BASE/'contracts/preflight-v1.json')
    for row in proof['bound_files']:assert sha(APP/row['path'])==row['sha256'],row['path']
    external=proof['external_test_source'];assert sha(ROOT/external['path'])==external['sha256']
    history=read(BASE/'history/preflight-v1/source-crosswalk.json')
    for row in history['files']:assert sha(APP/row['preserved_path'])==row['sha256']
    assert sha(APP/history['external_test']['preserved_path'])==history['external_test']['sha256']
    assert sha(BASE/history['original_preflight'])==history['original_preflight_sha256']
    exact=read(BASE/'checks/CANDIDATE-full-artifact-path.json');raw=BASE/'attempts/R042-SE-F02-VISIBLE-BLADE-A01/raw.png';assert Path(exact['actual_source_full_path']).read_bytes()==raw.read_bytes() and sha(raw)==exact['raw_sha256']
    hold=read(BASE/'contracts/hold-close-receipt.json');assert hold['remaining_image_call_budget']==0 and hold['active'] and hold['current_runtime_sha256']==sha(APP/'runtime/generation-hold.json')
    for row in read(BASE/'checks/input-provenance.json')['sources']:
        assert sha(BASE/row['copy'])==row['sha256']
        if row['source'] not in ['METHOD.md','runtime/generation-hold.json']:assert sha(APP/row['source'])==row['sha256']
    assert sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-after-0.30.snapshot.md')
    previous=[]
    for n in range(17,42):
        r=BASE.parent/f'R{n:03d}';p=r/'checkpoints/C001/inventory.json';inv=read(p)
        for row in inv['files']:assert sha(r/row['path'])==row['sha256'],(r.name,row['path'])
        previous.append({'round':r.name,'files':len(inv['files']),'inventory_sha256':sha(p)})
    save(BASE/'checks/preservation.json',{'status':'PASS','prior_frozen_inventories':previous,'v1_76_bound_files_and_oldtest_equal':True,'raw_native_bytes_exact':True})
    shutil.copyfile(ROOT/'tests/test_r042_blade_replacement.py',BASE/'checks/test-r042.snapshot.py')
    save(BASE/'checks/final-validation.json',{'status':'PASS_RESEARCH_NOT_ART_ACCEPTANCE','standard_suite':139,'direct_round_controls':8,'derived_rasters_exactly_replayed':4,'source_raw_native_extent_violation_pixels':2630,'source_raw_canonical_extent_violation_pixels':2630,'source_AI_rejected':1,'actual_image_calls':1,'automatic_retries':0,'new_candidate_composites':0,'new_formal_frames':0,'new_eightframe_animations':0,'owner_acceptance':'NOT_REVIEWED','method_used':'0.29','method_after':'0.30'})
    cp=BASE/'checkpoints/C001';cp.mkdir(parents=True)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(cp/'inventory.json',{'id':'R042-C001','status':'FROZEN_SOURCE_GEOMETRY_REJECTED_CLEANPLATE_SUPPORTED','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.29','method_after':'0.30','image_calls':1,'new_formal_frames':0,'owner_acceptance':'NOT_REVIEWED','files':files,'corrections':'Append amendments, never rewrite frozen sources'})
    print(json.dumps({'status':'FROZEN','source_files':len(files),'inventory_sha256':sha(cp/'inventory.json')}))
if __name__=='__main__':main()
