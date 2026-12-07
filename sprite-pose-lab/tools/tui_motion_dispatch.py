"""Transport-only adapter for an already loaded original Luna session.

Keep the old preflight, exact packet/wrapper, claim and artifact collector.
Root alone sends the returned prompt through the TUI and closes each lease.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime,timezone
import argparse
import hashlib
import json
import re
import motion_production as p

PACKET_LOADER='import pathlib,hashlib,json,sys;b=pathlib.Path(sys.argv[1]).read_bytes();print(json.dumps([hashlib.sha256(b).hexdigest(),json.loads(b.decode("utf-8"))],ensure_ascii=False))'

def inline_packet_code(job):
    path=str(job/'tool-packet.json')
    if "'"in path:raise ValueError('Unsupported quote in packet path')
    cmd="python -X utf8 -c '"+PACKET_LOADER.replace("'","''")+"' '"+path+"'"
    return '// @exec: {"yield_time_ms":120000,"max_output_tokens":8000}\nconst r=await tools.exec_command('+json.dumps({'cmd':cmd,'max_output_tokens':9000})+');if(r.exit_code!==0){text({image_calls:0,stage:"PREIMAGE_LOAD_FAILED"});exit();}const a=JSON.parse(r.output);if(a[0]!=='+json.dumps(p.sha(job/'tool-packet.json'))+'){text({image_calls:0,stage:"PREIMAGE_LOAD_FAILED"});exit();}const packet=a[1];const result=await tools.image_gen__imagegen(packet);text({job_id:'+json.dumps(job.name)+',actual_tool_packet:packet,output_hint:result.output_hint,image_calls:1});generatedImage(result);'

def record(path,value):
    p.put(relocate(Path(path)),value)

def actual_calls_since(job):
    started=p.read(job/'call-start.json')['recorded_at_utc']
    log=next((Path.home()/'.codex/sessions').glob('**/*'+p.SESSION+'*'))
    calls=[]
    with log.open(encoding='utf-8')as f:
        for line in f:
            if not line.endswith('\n'):break
            r=json.loads(line);v=r.get('payload',{})
            if r.get('timestamp','')>=started and v.get('type')=='custom_tool_call'and 'tools.image_gen__imagegen('in v.get('input',''):
                calls.append(v['call_id'])
    return calls

def begin(round_id,jobs,recovery=None,inline=False):
    if len(jobs)!=1:raise ValueError('TUI claims exactly one job immediately before sending; logical review batches may contain two')
    if not re.fullmatch(r'R\d{3}',round_id)or any(not re.fullmatch(r'POSE-'+round_id+r'-[A-Z0-9_]+(?:-[A-Z0-9_]+)*',job)for job in jobs):raise ValueError('Invalid round/job identity')
    if recovery and inline:raise ValueError('Reviewed SW recovery uses original wrapper')
    if recovery and (round_id!='R024'or jobs!=['POSE-R024-DASH-SW-A01']or recovery!=jobs[0]):raise ValueError('Only the reviewed SW singleton recovery')
    base=relocate(p.APP/'evidence/experiments'/round_id);proof=base/'contracts/preflight-v1.json';approval=p.read(base/'preflight/astra-approval.json')
    if approval['preflight_sha256']!=p.sha(proof):raise ValueError('Changed preflight')
    proof_data=p.read(proof)
    if any(job not in proof_data['jobs']or job not in approval.get('approved_job_ids',proof_data['jobs'])for job in jobs):raise ValueError('Unreviewed job identity')
    if p.sha(p.APP/'tools/motion_production.py')!=p.sha(base/'inputs/producer.py'):raise ValueError('Pinned collector/guard differs')
    baseline=p.HOLD.read_bytes();hold=p.read(p.HOLD)
    if not hold['active']:raise ValueError('Preserve active hold')
    if hold.get('pose_tui_lease'):raise ValueError('Another TUI lease is active')
    proposed=json.loads(json.dumps(hold))
    for job_id in jobs:proposed['allowed_trial_jobs'][job_id]={'preflight':'../sprite-pose-lab/'+lab_relative(proof,p.APP).as_posix(),'preflight_sha256':p.sha(proof)}
    if recovery:
        job=base/'attempts'/jobs[0]
        if not(job/'call-start.json').exists()or actual_calls_since(job):raise ValueError('Recovery needs existing0-image-call claim')
        if any((job/n).exists()for n in ['raw.png','gui-result.json','error.json']):raise ValueError('Claim has result/error; no recovery')
        stderr=p.APP/'runtime'/round_id/(jobs[0]+'-stderr.txt');stdout=stderr.with_name(jobs[0]+'-stdout.jsonl');error=stderr.read_text(encoding='utf-8')
        if 'already has an active writer'not in error or 'thread/resume failed'not in error or stdout.stat().st_size:raise ValueError('Not proven pre-turn initialization failure')
    else:
        for job_id in jobs:p.validate(base,job_id,proposed_hold=proposed)
    runtime=p.APP/'runtime/production-20261204'/round_id;runtime.mkdir(parents=True,exist_ok=True)
    lease=runtime/('TUI-'+'-'.join(jobs));lease.mkdir(exist_ok=False)
    (lease/'hold-baseline.bin').write_bytes(baseline)
    for job_id in jobs:hold['allowed_trial_jobs'][job_id]={'preflight':'../sprite-pose-lab/'+lab_relative(proof, p.APP).as_posix(),'preflight_sha256':p.sha(proof)}
    hold['pose_tui_lease']=str(lease)
    active_bytes=(json.dumps(hold,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    state={'round':round_id,'jobs':jobs,'baseline_hold_sha256':hashlib.sha256(baseline).hexdigest(),'preflight_sha256':p.sha(proof),'transport':'TUI same original UUID','image_retry':False,'recovery':recovery,'created_at_utc':datetime.now(timezone.utc).isoformat()}
    state['active_hold_sha256']=hashlib.sha256(active_bytes).hexdigest()
    record(lease/'lease.json',state)
    p.HOLD.write_bytes(active_bytes)
    prompts=[]
    try:
        for job_id in jobs:
            job=base/'attempts'/job_id
            record(job/'tui-send-reservation-A03.json',{'lease':str(lease),'job_id':job_id,'wrapper_sha256':p.sha(job/'function-call.js'),'state':'EXCLUSIVE_SEND_INTENT_BEFORE_MESSAGE_NO_RESEND'})
            if job_id==recovery:
                # Never reuse a claim that reached an image call, even without raw.
                if not(job/'call-start.json').exists()or actual_calls_since(job):raise ValueError('Recovery needs existing0-image-call claim')
                if any((job/n).exists()for n in ['raw.png','gui-result.json','error.json']):raise ValueError('Claim has result/error; no recovery')
                stderr=p.APP/'runtime'/round_id/(job_id+'-stderr.txt');stdout=stderr.with_name(job_id+'-stdout.jsonl')
                error=stderr.read_text(encoding='utf-8')
                if 'already has an active writer'not in error or 'thread/resume failed'not in error or stdout.stat().st_size:raise ValueError('Not proven pre-turn initialization failure')
                # Validate the same immutable contract without clearing the claim.
                proof_data=p.read(proof)
                for row in proof_data['bound_files']:
                    f=relocate(p.ROOT/row['path']).resolve()
                    if not lab_contains(f, relocate(base).resolve())or p.sha(f)!=row['sha256']:raise ValueError('Changed bound input')
                if job_id not in proof_data['jobs']:raise ValueError('Unreviewed recovery job')
                record(job/'transport-recovery-A02.json',{'status':'RESUME_EXISTING_CLAIM_ZERO_IMAGE_CALLS','old_claim_sha256':p.sha(job/'call-start.json'),'pre_turn_error':error,'stderr_sha256':p.sha(stderr),'stdout_bytes':0,'actual_image_calls_since_claim':0,'old_claim_retained':True,'transport':'TUI same UUID; exact packet/wrapper unchanged'})
            else:
                job,packet=p.validate(base,job_id)
                record(job/'call-start.json',{'job_id':job_id,'recorded_at_utc':datetime.now(timezone.utc).isoformat(),'state':'ONE_CALL_CLAIMED','automatic_retry':False,'transport':'TUI same original UUID'})
            prompt=f'Original Luna raw-only role. Execute ONLY {job_id}; root verified preflight {p.sha(proof)}, active hold and claim. Read {job/"function-call.js"}; expected SHA256 {p.sha(job/"function-call.js")}, verify bytes first. Inspect ONLY its3 refs. Execute file VERBATIM through built-in image tool ONCE; no retries, extra refs, shell writes or prompt changes. Root collects exact artifact. Return JSON job_id/output_hint/image_calls/model_info(null if unexposed). On failure stop; do not resend a prior image call.'
            if inline:
                code=inline_packet_code(job);record(job/'tui-inline-A04.js',code)
                prompt='Run JS verbatim ONCE in functions.exec; no extra tools/edits/retries:\n'+code
            if len(prompt.encode('utf-8'))>1000:raise ValueError('TUI prompt limit')
            record(job/'tui-dispatch-A02.json',{'thread_id':p.SESSION,'prompt':prompt,'wrapper_sha256':p.sha(job/'function-call.js'),'preflight_sha256':p.sha(proof),'transport_adapter_sha256':p.sha(__file__),'old_packet_unchanged':True})
            prompts.append({'job_id':job_id,'threadId':p.SESSION,'prompt':prompt})
    except Exception:
        if p.sha(p.HOLD)==state['active_hold_sha256']:p.HOLD.write_bytes(baseline)
        raise
    record(base/'checks'/('tui-lease-'+lease.name+'.json'),state)
    return {'lease':str(lease),'prompts':prompts}

def collect(lease_path,job_id,result_path):
    lease=relocate(Path(lease_path));state=p.read(lease/'lease.json')
    if job_id not in state['jobs']:raise ValueError('Outside lease')
    if p.sha(p.HOLD)!=state['active_hold_sha256']:raise ValueError('This lease does not own active hold')
    job=relocate(p.APP/'evidence/experiments'/state['round']/'attempts'/job_id)
    from generation_call_evidence import collect_actual
    result=collect_actual(job,relocate(Path(result_path)))
    record(lease/(job_id+'-collected.json'),{'raw_sha256':result['raw_sha256'],'wrapper_call_id':result['wrapper_call_id']})
    return {'collected':job_id,'dimensions':result['dimensions'],'raw_sha256':result['raw_sha256']}

def close(lease_path):
    lease=relocate(Path(lease_path));state=p.read(lease/'lease.json');baseline=(lease/'hold-baseline.bin').read_bytes()
    receipt=relocate(p.APP/'evidence/experiments'/state['round']/'checks'/('tui-close-'+lease.name+'.json'))
    if receipt.exists():return p.read(receipt)  # Never restore over a subsequent lease.
    if hashlib.sha256(baseline).hexdigest()!=state['baseline_hold_sha256']:raise ValueError('Changed baseline')
    if p.sha(p.HOLD)!=state['active_hold_sha256']:raise ValueError('This lease does not own active hold')
    p.HOLD.write_bytes(baseline)
    result={'status':'LEASE_CLOSED_BASELINE_BYTES_RESTORED','jobs':state['jobs'],'collected':[j for j in state['jobs']if(lease/(j+'-collected.json')).exists()],'hold_sha256':p.sha(p.HOLD),'active':p.read(p.HOLD)['active']}
    record(receipt,result)
    return result

if __name__=='__main__':
    a=argparse.ArgumentParser();s=a.add_subparsers(dest='cmd',required=True)
    b=s.add_parser('begin');b.add_argument('--round',required=True);b.add_argument('--jobs',nargs='+',required=True);b.add_argument('--recovery');b.add_argument('--inline',action='store_true')
    b=s.add_parser('collect');b.add_argument('--lease',required=True);b.add_argument('--job',required=True);b.add_argument('--result',required=True)
    b=s.add_parser('close');b.add_argument('--lease',required=True)
    v=a.parse_args();r=begin(v.round,v.jobs,v.recovery,v.inline)if v.cmd=='begin'else collect(v.lease,v.job,v.result)if v.cmd=='collect'else close(v.lease)
    print(json.dumps(r,ensure_ascii=False))
