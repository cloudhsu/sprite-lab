"""A05: root owns the export authorization; original Luna needs read-only access."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];LAB=ROOT/'sprite-comfyui-lab';BASE=LAB/'research/experiments/R004'
SESSION='01a1ec7e-b958-7c41-a61c-63f19eba1669'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,x):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    old=BASE/'attempts/COMFY-R004-FACE-A02';claim=json.loads((old/'dispatch-claim.json').read_bytes())
    session=list((Path.home()/'.codex/sessions').glob('**/*'+SESSION+'*'))[0];data=session.read_bytes()
    if hashlib.sha256(data[:claim['transcript_cursor_bytes']]).hexdigest()!=claim['transcript_prefix_sha256']:raise ValueError('Transcript prefix changed')
    rows=[json.loads(x) for x in data[claim['transcript_cursor_bytes']:].splitlines()]
    commands=[r['payload']['item'] for r in rows if r.get('type')=='event_msg' and r['payload'].get('item',{}).get('type')=='CommandExecution' and 'face_source_reader.py' in str(r['payload']['item'].get('command',''))]
    if len(commands)!=1 or commands[0]['exit_code']==0:raise ValueError('Expected one pre-image failed reader')
    put(old/'reader-failure.json',{'status':'PRE_IMAGE_READER_PERMISSION_FAILURE','image_tool_invocations':0,'raw_images':0,'command_event':commands[0],
        'cause':'Original Luna read-only sandbox could read all inputs but not create source-export receipt. No elevation requested.','batch_stopped':True,'hold_close':'checks/close-A04.json'})
    put(BASE/'attempts/COMFY-R004-FACE-B02/cancelled.json',{'status':'NOT_DISPATCHED','image_tool_invocations':0,'reason':'A02 pre-image reader failure'})
    text=(LAB/'tools/face_trial_v4.py').read_text('utf-8')
    for a,b in [('FACE-A02','FACE-A03'),('FACE-B02','FACE-B03'),('candidate-v4.json','candidate-v5.json'),('preflight-v4.json','preflight-v5.json'),
        ('lease-intent-A04.json','lease-intent-A05.json'),('lease-A04.json','lease-A05.json'),('close-A04.json','close-A05.json'),('face_source_reader.py','face_source_reader_v2.py')]:text=text.replace(a,b)
    text=text.replace("LAB/'tools/prepare_face_execution_recovery.py',","LAB/'tools/prepare_face_execution_recovery.py', LAB/'tools/prepare_face_readonly_recovery.py',")
    text=text.replace("    print('Claimed one call',job_id)","    put(job/'source-export.json',{'job_id':job_id,'at_utc':now(),'source_sha256':sha(job/'direct-call.js'),'dispatch_claim_sha256':sha(job/'dispatch-claim.json'),'exclusive_export':True,'writer':'root; Luna reader performs no writes'})\n    print('Claimed one call',job_id)")
    with (LAB/'tools/face_trial_v5.py').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    for group in 'AB':
        old=BASE/'attempts'/('COMFY-R004-FACE-'+group+'02');new=BASE/'attempts'/('COMFY-R004-FACE-'+group+'03');new.mkdir()
        for name in ['prompt.txt','tool-packet.json']:
            with (new/name).open('xb') as f:f.write((old/name).read_bytes())
        inputs=json.loads((old/'inputs.json').read_bytes());inputs['output_path']=str(new/'raw.png');put(new/'inputs.json',inputs)
        direct=(old/'direct-call.js').read_text('utf-8').replace(old.name,new.name)
        with (new/'direct-call.js').open('x',encoding='utf-8',newline='\n') as f:f.write(direct)
        loader=(old/'loader-call.js').read_text('utf-8').replace(old.name,new.name).replace('face_source_reader.py','face_source_reader_v2.py').replace(sha(old/'direct-call.js'),sha(new/'direct-call.js'))
        with (new/'loader-call.js').open('x',encoding='utf-8',newline='\n') as f:f.write(loader)
    put(BASE/'readonly-recovery-A05.json',{'status':'AWAITING_ORIGINAL_ASTRA','new_jobs':['COMFY-R004-FACE-A03','COMFY-R004-FACE-B03'],
        'reason':'A02 reader halted before imagegen while writing receipt in original Luna read-only sandbox; no image call or output',
        'only_change':'Root claim exclusively creates export authorization. Luna reader verifies receipt and returns the same SHA-verified source bytes without any file writes or elevation.',
        'cumulative_budget':{'image_tool_invocation_cap':3,'already_used_image_tool_invocations':1,'pre_image_reader_failures':1,'fresh_invocations':2,'Comfy_graph_cap':10,'automatic_retry':0,'API_calls':0,'local_model_calls':0},
        'stops':'Any new reader/protocol/tool/provenance failure stops remaining new jobs. Original role only, no escalation, no automatic retry.',
        'scope':'Same frozen packets, existing exact RGB calibrations, same two outstanding final compositions, no artistic content or mapping change',
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    print('A05 read-only recovery prepared; no graph/image call')
if __name__=='__main__':main()
