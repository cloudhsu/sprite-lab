"""Freeze input preparation and moderated non-return, never a fictional source."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    assert not (BASE/'checkpoints/C001').exists();assert read(BASE/'checks/viewer-browser.json')['status']=='PASS';assert read(BASE/'checks/replay.json')['guide_and_overlay_byte_exact']==2
    assert read(BASE/'checks/preflight-unit-v1-result.json')['exit_code']==0;assert read(BASE/'checks/no-image-close-tests.json')['exit_code']==0
    proof=read(BASE/'contracts/preflight-v1.json')
    for row in proof['bound_files']:assert sha(APP/row['path'])==row['sha256'],row['path']
    external=proof['external_test_source'];assert sha(ROOT/external['path'])==external['sha256']
    job=BASE/'attempts/R043-SE-F02-VISIBLE-BLADE-A01';selected=read(job/'selected-no-image-execution.json');assert selected['attempted_image_tool_calls']==1 and selected['returned_images']==0
    assert not (job/'raw.png').exists() and not (job/'gui-result.json').exists() and not (BASE/'composites/F02-CANDIDATE.png').exists()
    hold=read(BASE/'contracts/hold-close-receipt.json');assert hold['active'] and hold['remaining_image_call_budget']==0 and hold['current_runtime_sha256']==sha(APP/'runtime/generation-hold.json')
    assert read(APP/'runtime/generation-hold.json')['completed_trial_jobs'][-1]=='R042-SE-F02-VISIBLE-BLADE-A01'
    for row in read(BASE/'checks/input-provenance.json')['sources']:
        assert sha(BASE/row['copy'])==row['sha256']
        if row['copy']!='inputs/hold-before.json':assert sha(APP/row['source'])==row['sha256']
    assert sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-used.snapshot.md')
    old=[]
    for n in range(17,43):
        r=BASE.parent/f'R{n:03d}';p=r/'checkpoints/C001/inventory.json';inv=read(p)
        for row in inv['files']:assert sha(r/row['path'])==row['sha256'],(r.name,row['path'])
        old.append({'round':r.name,'files':len(inv['files']),'inventory_sha256':sha(p)})
    save(BASE/'checks/preservation.json',{'status':'PASS','prior_frozen_inventories':old,'METHOD0_30_unchanged':True,'raw_and_gui_absent_no_fake_artifact':True})
    for name in ['test_r043_guide_alignment.py','test_r043_no_image_hold.py']:shutil.copyfile(ROOT/'tests'/name,BASE/'checks'/(name+'.snapshot'))
    save(BASE/'checks/final-validation.json',{'status':'PASS_RECORD_INTEGRITY_MODEL_EFFECT_UNOBSERVED','pre_call_full_suite':142,'pre_call_newguide_tests':3,'post_call_targeted_close_tests':2,'postcall_full144suite_not_claimed':True,'input_guide_overlay_byte_replays':2,'image_tool_attempts':1,'returned_images':0,'source_quality':'UNOBSERVED','reference_effect':'UNOBSERVED','new_model_composites':0,'new_animations':0,'owner_acceptance':'NOT_REVIEWED','method_used':'0.30','method_after':'0.30','journal':'DEFERRED_KEEP48'})
    cp=BASE/'checkpoints/C001';cp.mkdir(parents=True);files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(cp/'inventory.json',{'id':'R043-C001','status':'FROZEN_INPUT_GUIDE_NO_IMAGE_MODEL_EFFECT_UNOBSERVED','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.30','method_after':'0.30','image_tool_attempts':1,'returned_images':0,'owner_acceptance':'NOT_REVIEWED','files':files,'corrections':'Append amendments, never rewrite frozen sources'})
    print(json.dumps({'status':'FROZEN_NO_IMAGE_OUTCOME','source_files':len(files),'inventory_sha256':sha(cp/'inventory.json')}))
if __name__=='__main__':main()
