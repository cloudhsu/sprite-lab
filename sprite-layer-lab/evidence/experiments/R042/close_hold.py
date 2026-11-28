"""Close the used one-call allowance after exact call/artifact mapping."""
from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    proof=read(BASE/'contracts/preflight-v1.json');job=proof['job_ids']['CANDIDATE'];raw=BASE/'attempts'/job/'raw.png'
    assert read(BASE/'attempts'/job/'selected-execution-evidence.json')['actual_image_calls']==1
    exact=read(BASE/'checks/CANDIDATE-full-artifact-path.json');assert exact['raw_sha256']==sha(raw) and exact['original_and_raw_bytes_equal']
    path=APP/'runtime/generation-hold.json';active=path.read_bytes();assert active==(BASE/'contracts/hold-active-R042.json').read_bytes()
    before=(BASE/'contracts/hold-before-R042.json').read_bytes();expected=json.loads(before);expected['completed_trial_jobs'].append(job)
    marker=b'"R039-SE-F02-BLADE-MATERIAL-A01"';assert before.count(marker)==1
    after=before.replace(marker,marker+b',\r\n    "'+job.encode()+b'"');assert json.loads(after)==expected
    with (BASE/'contracts/hold-before-close.json').open('xb') as stream:stream.write(active)
    path.write_bytes(after)
    with (BASE/'contracts/hold-final-state.json').open('xb') as stream:stream.write(after)
    with (BASE/'contracts/hold-close-receipt.json').open('x',encoding='utf-8') as stream:
        json.dump({'active':True,'completed_jobs':[job],'actual_image_calls':1,'remaining_image_call_budget':0,'current_runtime_sha256':sha(path),'original_unrelated_bytes_preserved':True,'new_trial_requires_fresh_preflight':True},stream,indent=2);stream.write('\n')
    print('R042_SINGLE_CALL_CLOSED_HOLD_ACTIVE_BUDGET0')


if __name__=='__main__':main()
