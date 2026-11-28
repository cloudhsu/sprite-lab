"""Install exactly the reviewed single-call allowance, leaving hold active."""
from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    review=BASE/'reviews/astra-preflight.json';r=read(review);candidate=BASE/'contracts/preflight-candidate-v1.json';proof=read(candidate)
    assert r['status']=='EXACT_PACKETS_AND_GUARDS_APPROVED' and r['candidate_sha256']==sha(candidate)
    assert read(BASE/'checks/preflight-unit-v1-result.json')['exit_code']==0
    for row in proof['bound_files']:assert sha(APP/row['path'])==row['sha256'],row['path']
    test=proof['external_test_source'];assert sha(APP.parent/test['path'])==test['sha256']
    assert proof['budget']=={'total_image_calls':1,'per_job':1,'automatic_retry':0}
    proof['id']='R043-PREFLIGHT-v1';proof['status']='MODEL_TRIAL_ALLOWED';proof['review']=review.relative_to(APP).as_posix()
    proof['bound_files'].append({'path':proof['review'],'sha256':sha(review)})
    target=BASE/'contracts/preflight-v1.json';assert not target.exists()
    hold_path=APP/'runtime/generation-hold.json';before=hold_path.read_bytes();assert before==(BASE/'inputs/hold-before.json').read_bytes()
    state=json.loads(before);job=proof['job_ids']['CANDIDATE'];assert state['active'] and job not in state['allowed_trial_jobs'] and job not in state['completed_trial_jobs']
    save(target,proof);allowance={'preflight':target.relative_to(APP).as_posix(),'preflight_sha256':sha(target)}
    entry=('    "'+job+'": {\r\n      "preflight": "'+allowance['preflight']+'",\r\n      "preflight_sha256": "'+allowance['preflight_sha256']+'"\r\n    }').encode()
    anchor=b'\r\n  },\r\n  "note":';assert before.count(anchor)==1
    after=before.replace(anchor,b',\r\n'+entry+anchor);expected=json.loads(before);expected['allowed_trial_jobs'][job]=allowance;assert json.loads(after)==expected
    with (BASE/'contracts/hold-before-R043.json').open('xb') as stream:stream.write(before)
    hold_path.write_bytes(after)
    with (BASE/'contracts/hold-active-R043.json').open('xb') as stream:stream.write(after)
    save(BASE/'checks/allowance-install.json',{'status':'SINGLE_ALLOWANCE_INSTALLED','active':True,'job':job,'preflight_sha256':sha(target),'unrelated_hold_bytes_preserved':True,'image_calls':0})
    from dispatch import validate
    validate('CANDIDATE');print('R043_SINGLE_ALLOWANCE_ACTIVE_GUARD_PASS_NO_CALL')


if __name__=='__main__':main()
