"""Close a consumed no-image allowance without pretending it produced a source."""
from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def append_no_image_bytes(before,job):
    expected=json.loads(before)
    if job in expected['no_image_trial_jobs'] or job in expected['completed_trial_jobs'] or job in expected['allowed_trial_jobs']:raise ValueError('Originalstate must precede this allowance and terminalrecord')
    marker=b'"no_image_trial_jobs": [';start=before.index(marker);end=before.index(b'\r\n  ]',start);block=before[start:end]
    if expected['no_image_trial_jobs']:
        last=('"'+expected['no_image_trial_jobs'][-1]+'"').encode();assert block.count(last)==1;new=block.replace(last,last+b',\r\n    "'+job.encode()+b'"')
    else:new=block+b'\r\n    "'+job.encode()+b'"'
    after=before[:start]+new+before[end:];expected['no_image_trial_jobs'].append(job);assert json.loads(after)==expected;return after
def main():
    read=lambda p:json.loads(p.read_text('utf-8-sig'));proof=read(BASE/'contracts/preflight-v1.json');job=proof['job_ids']['CANDIDATE'];attempt=BASE/'attempts'/job;result=read(attempt/'selected-no-image-execution.json')
    assert result['attempted_image_tool_calls']==1 and result['returned_images']==0 and result['raw_file_absent']
    assert not (attempt/'raw.png').exists() and not (attempt/'gui-result.json').exists()
    path=APP/'runtime/generation-hold.json';active=path.read_bytes();assert active==(BASE/'contracts/hold-active-R043.json').read_bytes();before=(BASE/'contracts/hold-before-R043.json').read_bytes();after=append_no_image_bytes(before,job)
    with (BASE/'contracts/hold-before-no-image-close.json').open('xb') as f:f.write(active)
    path.write_bytes(after)
    with (BASE/'contracts/hold-final-state.json').open('xb') as f:f.write(after)
    receipt={'status':'NO_IMAGE_ATTEMPT_CLOSED','active':True,'no_image_jobs':[job],'attempted_image_tool_calls':1,'returned_images':0,'automatic_retries':0,'remaining_image_call_budget':0,'current_runtime_sha256':sha(path),'unrelated_hold_bytes_preserved':True,'error_category':'input moderation:violence','request_id':result['request_id'],'source_quality':'UNOBSERVED'}
    with (BASE/'contracts/hold-close-receipt.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2);f.write('\n')
    print(json.dumps(receipt))
if __name__=='__main__':main()
