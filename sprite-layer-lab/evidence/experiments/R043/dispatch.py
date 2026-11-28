"""One write-once existing-role call; no broad hold release."""
from pathlib import Path
import hashlib,json,sys
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
JOBS={'CANDIDATE':'R043-SE-F02-VISIBLE-BLADE-A01'}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))


def validate(key):
    if key not in JOBS:raise ValueError('Unknown job')
    job=BASE/'attempts'/JOBS[key];path=BASE/'contracts/preflight-v1.json';proof=read(path)
    if proof['status']!='MODEL_TRIAL_ALLOWED' or proof['job_ids']!=JOBS or proof['budget']!={'total_image_calls':1,'per_job':1,'automatic_retry':0}:raise ValueError('Wrong reviewedjob/budget')
    hold=read(APP/'runtime/generation-hold.json');allowance=hold['allowed_trial_jobs'].get(job.name)
    if not hold['active'] or not allowance or allowance['preflight_sha256']!=sha(path) or (APP/allowance['preflight']).resolve()!=path.resolve():raise ValueError('No bounded allowance')
    for row in proof['bound_files']:
        p=(APP/row['path']).resolve();p.relative_to(APP.resolve())
        if sha(p)!=row['sha256']:raise ValueError('Reviewed bytes changed: '+row['path'])
    actor=read(APP/'actors.json')['luna']
    if actor['session_id']!=proof['session_id'] or actor['requested_model']!=proof['requested_model']:raise ValueError('Role identity changed')
    for name in ['dispatch.json','raw.png','gui-result.json']:
        if (job/name).exists():raise ValueError('Already started: inspect same handle, never retry')
    packet=read(job/'tool-packet.json');inputs=read(job/'inputs.json')
    if packet['prompt']!=(job/'prompt.txt').read_text('utf-8') or packet['transparent_background'] is not True:raise ValueError('Wrong literal packet')
    if packet['referenced_image_paths']!=[r['path'] for r in inputs['references']] or len(inputs['references'])!=4:raise ValueError('Wrong refs')
    for row in inputs['references']:
        p=Path(row['path']).resolve();p.relative_to((BASE/'inputs').resolve())
        if sha(p)!=row['sha256']:raise ValueError('Reference changed')
    return job,proof


def main():
    key=sys.argv[1];job,proof=validate(key)
    if '--dispatch' not in sys.argv[2:]:print(json.dumps({'status':'GUARD_PASS_NO_DISPATCH','key':key}));return
    envelope=read(job/'dispatch-message.json')
    if envelope['threadId']!=proof['session_id'] or len(envelope['prompt'].encode())>1000:raise ValueError('Wrong dispatch recipient')
    with (job/'dispatch.json').open('x',encoding='utf-8') as stream:json.dump({'state':'PREPARED_FOR_MCP_SEND','existing_session':proof['session_id'],'packet_sha256':sha(job/'tool-packet.json'),
        'envelope_sha256':sha(job/'dispatch-message.json'),'actual_image_calls':None,'requested_image_calls':1,'automatic_retry':False},stream,indent=2);stream.write('\n')
    print(json.dumps(envelope))


if __name__=='__main__':main()
