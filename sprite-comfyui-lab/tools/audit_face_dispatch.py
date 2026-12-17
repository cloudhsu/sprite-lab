"""Root-only one-dispatch ticket and all-reader-event audit for A05."""
from pathlib import Path
import argparse,json,hashlib
import face_trial_v5 as guard

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['ticket','audit']);p.add_argument('--job',required=True,choices=guard.JOBS);a=p.parse_args()
    frozen=guard.verify();job=guard.BASE/'attempts'/a.job;claim=guard.read(job/'dispatch-claim.json')
    identity={'job_id':a.job,'original_session':guard.SESSION,'claim_sha256':guard.sha(job/'dispatch-claim.json'),
        'lease_sha256':guard.sha(guard.BASE/'checks/lease-A05.json'),'live_hold_sha256':guard.sha(guard.HOLD),
        'candidate_sha256':guard.sha(guard.BASE/'candidate-v5.json'),'preflight_sha256':guard.sha(guard.BASE/'preflight-v5.json'),
        'loader_sha256':hashlib.sha256(frozen[job/'loader-call.js']).hexdigest(),'direct_sha256':hashlib.sha256(frozen[job/'direct-call.js']).hexdigest()}
    if a.mode=='ticket':
        if identity['live_hold_sha256']!=guard.read(guard.BASE/'checks/lease-A05.json')['leased_sha256']:raise ValueError('Wrong lease')
        guard.put(job/'dispatch-intent.json',{**identity,'at_utc':guard.now(),'max_dispatches':1,'reader_receipt_scope':'Root-created read authorization; not an atomic consume gate. Root must send once and stop on uncertain transport.'})
        print('One dispatch registered');return
    ticket=guard.read(job/'dispatch-intent.json')
    if any(ticket[k]!=v for k,v in identity.items()):raise ValueError('Dispatch identity changed')
    sessions=list((Path.home()/'.codex/sessions').glob('**/*'+guard.SESSION+'*'))
    if len(sessions)!=1:raise ValueError('Ambiguous original transcript')
    data=sessions[0].read_bytes();cursor=claim['transcript_cursor_bytes']
    if hashlib.sha256(data[:cursor]).hexdigest()!=claim['transcript_prefix_sha256']:raise ValueError('Prefix changed')
    rows=[json.loads(x) for x in data[cursor:].splitlines()]
    turns={r['payload']['turn_id'] for r in rows if r.get('type')=='turn_context'}
    command='python -X utf8 sprite-comfyui-lab/tools/face_source_reader_v2.py --job '+a.job
    readers=[r['payload']['item'] for r in rows if r.get('type')=='event_msg' and r['payload'].get('item',{}).get('type')=='CommandExecution' and r['payload']['item'].get('command',[])[-1:]==[command]]
    events=[r['payload']['item'] for r in rows if r.get('type')=='event_msg' and r['payload'].get('item',{}).get('kind')=='image_gen.generation']
    completed=[r for r in rows if r.get('type')=='event_msg' and r['payload'].get('type')=='task_complete']
    ok=len(turns)==len(readers)==len(events)==len(completed)==1 and readers[0].get('exit_code')==0 and events[0].get('status')=='completed'
    guard.put(job/'dispatch-audit.json',{'status':'PASS' if ok else 'FAIL','identity':identity,'turns':sorted(turns),
        'all_matching_reader_executions':len(readers),'reader_exit_codes':[r.get('exit_code') for r in readers],
        'all_host_image_events':len(events),'complete_turn_events':len(completed),'image_event_statuses':[e.get('status') for e in events]})
    print('Dispatch audit', 'PASS' if ok else 'FAIL')
    if not ok:raise SystemExit(1)
if __name__=='__main__':main()
