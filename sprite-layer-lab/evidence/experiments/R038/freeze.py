"""Freeze the three-exposure study without claiming a complete attack sequence."""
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
    browser=read(BASE/'checks/playback-browser.json');assert len(browser['traces'])==4 and len(browser['captures'])==6
    assert all(row['timing_observation_supported'] for row in browser['traces']) and browser['old_cycle_wrap']=='PASS'
    assert read(BASE/'checks/progress-browser.json')['full_sequence_completion'] is False
    assert read(BASE/'checks/node-tests-result.json')['exit_code']==0 and read(BASE/'checks/replay.json')['regenerated_files']==4
    for row in read(BASE/'contracts/trial-v1.json')['fixed_inputs']:
        assert sha(APP/row['copy'])==row['sha256']
        if row['source'] not in ['METHOD.md','viewer/app.js']:assert sha(APP/row['source'])==row['sha256'],row['source']
    proof=read(BASE/'contracts/execution-addendum-v1.json')
    for row in proof['implementation_files']:assert sha(ROOT/row['path'])==row['sha256']
    mask=proof['supplemental_fixed_analysis_mask'];assert sha(APP/mask['source'])==sha(APP/mask['copy'])==mask['sha256']
    assert sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-after-0.27.snapshot.md')
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    old=[]
    for n in range(17,38):
        r=BASE.parent/f'R{n:03d}';p=r/'checkpoints/C001/inventory.json';inv=read(p)
        for row in inv['files']:assert sha(r/row['path'])==row['sha256'],(r.name,row['path'])
        old.append({'round':r.name,'files':len(inv['files']),'inventory_sha256':sha(p)})
    save(BASE/'checks/preservation.json',{'status':'PASS','prior_frozen_inventories':old,'hold_unchanged':True})
    for source,name in [(APP/'viewer/app.js','viewer-app-after.snapshot.js'),(APP/'viewer/index.html','viewer-index-after.snapshot.html'),(ROOT/'tests/test_viewer_playback.mjs','test-viewer-playback.snapshot.mjs')]:shutil.copyfile(source,BASE/'checks'/name)
    save(BASE/'checks/final-validation.json',{'status':'PASS','standard_node_tests':4,'APNG_files':7,'decoded_frames':21,'regenerated_source_APNGs_byte_equal':4,
        'actual_browser_plays':4,'actual_primary_decoded_source_captures':6,'prior_frozen_inventories_equal':21,'prior_catalog_versions_equal':97,
        'partial_action_review':'3of8 only; full_sequence IN_PROGRESS','workflow_sources':129,'method_used':'0.26','method_after':'0.27',
        'image_calls':0,'formal_frames':0,'complete_eightframe_direction_animations':0,'subjective1x_motion':'UNKNOWN','owner_acceptance':'NOT_REVIEWED'})
    cp=BASE/'checkpoints/C001';cp.mkdir(parents=True)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(cp/'inventory.json',{'id':'R038-C001','status':'FROZEN_THREE_FRAME_DIAGNOSTIC_ONE_X_UNKNOWN','recorded_at_utc':datetime.now(timezone.utc).isoformat(),
        'image_calls':0,'new_formal_frames':0,'owner_acceptance':'NOT_REVIEWED','method_used':'0.26','method_after':'0.27','files':files,'corrections':'Append amendments, never rewrite frozen sources'})
    print(json.dumps({'status':'FROZEN','source_files':len(files),'inventory_sha256':sha(cp/'inventory.json')}))


if __name__=='__main__':main()
