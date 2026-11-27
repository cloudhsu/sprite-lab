"""Freeze both denied preflight history and exact generated/rejected result."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    assert not (BASE/'checkpoints/C001').exists()
    assert read(BASE/'checks/progress-browser.json')['status']=='PASS'
    assert read(BASE/'checks/preflight-unit-v2-result.json')['exit_code']==0 and read(BASE/'checks/replay.json')['count']==5
    proof=read(BASE/'contracts/preflight-v1.json')
    for row in proof['bound_files']:assert sha(APP/row['path'])==row['sha256'],row['path']
    test=proof['external_test_source'];assert sha(ROOT/test['path'])==test['sha256']
    cross=read(BASE/'history/preflight-v1/source-crosswalk.json')
    for row in cross['files']:assert sha(APP/row['preserved_path'])==row['sha256']
    assert sha(APP/cross['external_test']['preserved_path'])==cross['external_test']['sha256']
    assert sha(APP/cross['preflight_path'])==cross['preflight_sha256']
    recipe=read(BASE/'composites/F02-CANDIDATE.json');assert recipe['final_sha256']==sha(BASE/'composites/F02-CANDIDATE.png')
    assert recipe['raster_reads_in_local_export']==read(BASE/'checks/candidate-raster-reads.json')['raster_reads']
    assert 'HISTORICAL_INPUT' in recipe['historical_parent_recipe']['scope']
    exact=read(BASE/'checks/CANDIDATE-full-artifact-path.json');raw=BASE/'attempts/R039-SE-F02-BLADE-MATERIAL-A01/raw.png'
    assert exact['raw_sha256']==sha(raw) and Path(exact['actual_source_full_path']).read_bytes()==raw.read_bytes()
    hold=read(BASE/'contracts/hold-close-receipt.json');assert hold['remaining_image_call_budget']==0 and hold['active'] and hold['current_runtime_sha256']==sha(APP/'runtime/generation-hold.json')
    assert sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-after-0.28.snapshot.md')
    old=[]
    for n in range(17,39):
        r=BASE.parent/f'R{n:03d}';p=r/'checkpoints/C001/inventory.json';inv=read(p)
        for row in inv['files']:assert sha(r/row['path'])==row['sha256'],(r.name,row['path'])
        old.append({'round':r.name,'source_files':len(inv['files']),'inventory_sha256':sha(p)})
    save(BASE/'checks/preservation.json',{'status':'PASS','prior_frozen_inventories':old,'denied_preflight48files_and_externaltest_equal':True})
    shutil.copyfile(ROOT/'tests/test_r039_material_protection.py',BASE/'checks/test-r039.snapshot.py')
    save(BASE/'checks/final-validation.json',{'status':'PASS','image_calls':1,'rawSHA256':sha(raw),'actual_role_model':'gpt-6-luna','backing_image_model':'UNKNOWN',
        'standard_unittest':123,'exact_replay_rasters':5,'prior_frozen_inventories_equal':22,'prior_catalog_versions_equal':99,
        'raw_outsideRGBA_changed_pixels':80200,'applied_RGB_changed_pixels':1987,'applied_outsideRGBA_changes':0,'all_alpha_changes':0,
        'candidate_AI_disposition':'REJECT_MATERIAL_SEAMS','old_F02_retained':True,'new_formal_frames':0,'new_eightframe_direction_animations':0,
        'method_used':'0.27','method_after':'0.28','owner_acceptance':'NOT_REVIEWED'})
    cp=BASE/'checkpoints/C001';cp.mkdir(parents=True)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(cp/'inventory.json',{'id':'R039-C001','status':'FROZEN_MATERIAL_REJECTED_TECHNICAL_PROTECTION_SUPPORTED','recorded_at_utc':datetime.now(timezone.utc).isoformat(),
        'image_calls':1,'new_formal_frames':0,'owner_acceptance':'NOT_REVIEWED','method_used':'0.27','method_after':'0.28','files':files,'corrections':'Append amendments, never rewrite frozen sources'})
    print(json.dumps({'status':'FROZEN','source_files':len(files),'inventory_sha256':sha(cp/'inventory.json')}))


if __name__=='__main__':main()
