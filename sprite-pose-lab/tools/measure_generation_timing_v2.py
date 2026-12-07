"""Append timing evidence from the original-role transcript, never infer backend time."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime, timezone
import argparse
import hashlib
import json
import statistics
from generation_call_evidence import excluded_wrapper

APP=relocate(Path(__file__)).resolve().parents[1]
SESSION='01a1ec7e-b958-7c41-a61c-63f19eba1669'
sha=lambda p:hashlib.sha256(relocate(Path(p)).read_bytes()).hexdigest()
read=lambda p:json.loads(relocate(Path(p)).read_text(encoding='utf-8'))
parse=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'))


def summarize(values):
    return {'samples':len(values),'total_s':sum(values),'min_s':min(values),'median_s':statistics.median(values),'max_s':max(values),'mean_s':statistics.mean(values)}if values else{'samples':0}

def recovered_preimage_jobs(jobs):
    """A new named raw may consume the budget while the old claim stays at zero."""
    recovered={}
    for job_id,data in jobs.items():
        original=data['inputs'].get('source_preimage_job')
        if original and data['meta']:
            recovered.setdefault(original,[]).append(job_id)
    return recovered


def measure(snapshot):
    jobs={}
    for base in (relocate(APP/'evidence/experiments')).iterdir():
        if not(base.name.startswith('R')and base.name[1:].isdigit()and int(base.name[1:])>=12):continue
        for job in (base/'attempts').glob('*'):
            if not(job/'call-start.json').exists():continue
            start=read(job/'call-start.json');meta=read(job/'gui-result.json')if(job/'gui-result.json').exists()else None
            inputs=read(job/'inputs.json');jobs[job.name]={'job':job,'dispatch':start['recorded_at_utc'],'meta':meta,'inputs':inputs}
    transcript=next((Path.home()/'.codex/sessions').glob('**/*'+SESSION+'*'))
    calls={};outputs={};raw_outputs={};excluded=[]
    with transcript.open(encoding='utf-8')as stream:
        for line in stream:
            if not line.endswith('\n'):break  # Another live job may be appending.
            row=json.loads(line);p=row.get('payload',{})
            if row.get('type')!='response_item':continue
            if p.get('type')=='custom_tool_call'and'tools.image_gen__imagegen('in p.get('input',''):
                code=p['input'];job_id=next((j for j in jobs if j in code),None)
                if job_id:calls[p['call_id']]={'job_id':job_id,'started_at':row['timestamp'],'input':code}
            if p.get('type')=='custom_tool_call_output'and p.get('call_id')in calls:
                raw_outputs[p['call_id']]=p
                outputs[p['call_id']]={'returned_at':row['timestamp'],'output_record_type':'Matching original wrapper call output'}
    for cid,c in list(calls.items()):
        if excluded_wrapper(cid,c['input'],raw_outputs.get(cid,{}),APP):
            excluded.append({'call_id':cid,'job_id':c['job_id'],'started_at':c['started_at'],'returned_at':outputs.get(cid,{}).get('returned_at'),'image_calls':0,'classification':'ASTRA_REVIEWED_HASH_BOUND_PREIMAGE_FAILURE'})
            del calls[cid]
    rows=[];recoveries=recovered_preimage_jobs(jobs)
    for job_id,data in jobs.items():
        observed=[(cid,c)for cid,c in calls.items()if c['job_id']==job_id]
        meta=data['meta'];match=next(((cid,c)for cid,c in observed if meta and cid==meta.get('wrapper_call_id')),None)
        if meta:
            if len(observed)!=1 or not match:raise ValueError('Collected raw does not match exactly one recorded wrapper_call_id: '+job_id)
            if match[0]not in outputs:raise ValueError('Collected raw has no matching tool return event: '+job_id)
        elif len(observed)==1:match=observed[0]
        row={'job_id':job_id,'action':data['inputs']['action'],'direction':data['inputs']['direction'],
             'dispatch_claim_at_utc':data['dispatch'],'observed_builtin_wrapper_calls':len(observed),
             'raw_returned':meta is not None,'raw_candidate_cells':data['inputs']['source_cells']if meta else 0,
             'selected_exposures':len(data['inputs']['selected_sources'])if meta else 0,
             'state':'RAW_COLLECTED'if meta else'TOOL_RUNNING_OR_CLAIMED_NO_RAW_YET',
             'provider_inference_seconds':'UNKNOWN_NOT_EXPOSED','backing_image_model':'UNKNOWN_NOT_EXPOSED',
             'provider_price':'UNKNOWN_NOT_EXPOSED','requested_role_model':'gpt-6-luna'}
        row['candidate_count_basis']='Declared occupied slots in returned sheet; not confirmed anatomy, valid extraction or accepted art.'
        preimage_only=[e for e in excluded if e['job_id']==job_id]
        if not meta and not observed and preimage_only:
            row['state']='PREIMAGE_FAILED_NO_IMAGE_CALL'
            row['preimage_failure_call_ids']=[e['call_id']for e in preimage_only]
            row['recovery_status']='NOT_DISPATCHED_UNCONSUMED_IMAGE_BUDGET'
            if job_id in recoveries:
                row['recovery_status']='RECOVERED_BY_NEW_NAMED_JOB'
                row['recovery_jobs']=recoveries[job_id]
        exported=data['job'].parents[1]/'exports'/data['inputs']['action']/data['inputs']['direction']/'receipt.json'
        row['export_receipt_present']=exported.is_file()
        row['exported_native_cells']=data['inputs']['source_cells']if exported.is_file()else 0
        if match:
            cid,call=match;row['wrapper_call_id']=cid;row['builtin_wrapper_start_at_utc']=call['started_at']
            row['dispatch_to_wrapper_start_s']=(parse(call['started_at'])-parse(data['dispatch'])).total_seconds()
            if cid in outputs:
                end=outputs[cid]['returned_at'];row['builtin_wrapper_return_at_utc']=end
                row['builtin_wrapper_elapsed_s']=(parse(end)-parse(call['started_at'])).total_seconds()
                row['dispatch_to_tool_result_s']=(parse(end)-parse(data['dispatch'])).total_seconds()
                if not meta:row['state']='TOOL_RETURNED_NO_RAW_COLLECTED'
        if meta:
            if len(observed)!=1 or not match:raise ValueError('Recorded raw does not match exactly one actual observed tool call: '+job_id)
            raw=data['job']/'raw.png'
            if sha(raw)!=meta['raw_sha256']:raise ValueError('Raw changed: '+job_id)
            row['raw_sha256']=meta['raw_sha256'];row['raw_metadata_sha256']=sha(data['job']/'gui-result.json')
            copied=datetime.fromtimestamp(raw.stat().st_mtime,timezone.utc)
            row['raw_copy_filesystem_timestamp_utc']=copied.isoformat()
            row['dispatch_to_raw_copy_proxy_s']=(copied-parse(data['dispatch'])).total_seconds()
            row['copy_time_limit']='Filesystem timestamp after exact byte copy; not provider inference or authoritative API billing time.'
        rows.append(row)
    rows.sort(key=lambda r:r['dispatch_claim_at_utc'])
    complete=[r for r in rows if r['raw_returned']]
    returned=[r for r in rows if 'builtin_wrapper_elapsed_s'in r]
    span=(max(parse(r['raw_copy_filesystem_timestamp_utc'])for r in complete)-min(parse(r['dispatch_claim_at_utc'])for r in rows)).total_seconds()if complete else None
    payload={'id':snapshot,'recorded_at_utc':datetime.now(timezone.utc).isoformat(),'measurement_script_sha256':sha(__file__),'scope':'Pose production R012onwards, extended20261204; health checks, prior rounds, unused preparations and derived calibration are excluded from image-call denominator.',
        'source':{'original_session':SESSION,'transcript':str(transcript),'mechanism':'Match actual tools.image_gen__imagegen wrapper call_id and original tool-output timestamps; verify each raw metadata/SHA'},
        'excluded_nonimage_wrappers':excluded,'counts':{'preimage_wrapper_failures':len(excluded),'claimed_jobs':len(rows),'observed_builtin_image_calls':sum(r['observed_builtin_wrapper_calls']for r in rows),'raw_atlases':len(complete),
                  'claims_without_raw':len(rows)-len(complete),
                  'pending_claims_without_raw':sum(not r['raw_returned']and 'builtin_wrapper_elapsed_s'not in r and r['state']!='PREIMAGE_FAILED_NO_IMAGE_CALL'for r in rows),
                  'preimage_only_jobs_without_image_call':sum(r['state']=='PREIMAGE_FAILED_NO_IMAGE_CALL'for r in rows),
                  'raw_candidate_cells':sum(r['raw_candidate_cells']for r in complete),
                  'tool_returned_calls':len(returned),'tool_returned_without_raw':sum(not r['raw_returned']for r in returned),
                  'declared_candidate_slots_in_returned_sheets':sum(r['raw_candidate_cells']for r in complete),
                  'exported_native_cells':sum(r['exported_native_cells']for r in rows),
                  'selected_exposures':sum(r['selected_exposures']for r in complete),'derived_transform_model_calls':0,'health_check_model_image_calls':0},
        'timing_seconds':{'builtin_wrapper':summarize([r['builtin_wrapper_elapsed_s']for r in returned]),
                          'dispatch_to_tool_result':summarize([r['dispatch_to_tool_result_s']for r in returned]),
                          'dispatch_to_raw_copy_proxy':summarize([r['dispatch_to_raw_copy_proxy_s']for r in complete if'dispatch_to_raw_copy_proxy_s'in r])},
        'production_wall_clock_span_s':span,'wall_clock_span_limit':'First dispatch to latest copied raw, including gaps for coding, review, diagnosis and scheduling; different from summed call durations.',
        'rows':rows,'limits':['Wrapper time includes built-in image tool wait/runtime overhead; it is not exposed pure backend inference.',
            'Dispatch time also includes existing-role resume, context and reference inspection.',
            'Atlas return, candidate cells, exposures, mechanical flags, AI verdict and user acceptance are different metrics.',
            'No price inferred from role token logs; backing model, provider request count/retries and per-image billing unexposed remainUNKNOWN.',
            'Running jobs have no final duration; unused budget is not a failed call.']}
    out=relocate(APP/'evidence/measurements/GENERATION-TIMING-20261203'/f'{snapshot}.json');out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x',encoding='utf-8')as stream:json.dump(payload,stream,ensure_ascii=False,indent=2);stream.write('\n')
    projection={'snapshot':lab_relative(out, APP).as_posix(),'snapshot_sha256':sha(out),**payload}
    (APP/'viewer').mkdir(parents=True,exist_ok=True)
    (APP/'viewer/generation-metrics.json').write_text(json.dumps(projection,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'snapshot':snapshot,'counts':payload['counts'],'timing_seconds':payload['timing_seconds']},ensure_ascii=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--snapshot',required=True);args=parser.parse_args()
    if not args.snapshot.isascii()or not args.snapshot.replace('-','').isalnum():raise ValueError('Safe snapshot ID required')
    measure(args.snapshot)
