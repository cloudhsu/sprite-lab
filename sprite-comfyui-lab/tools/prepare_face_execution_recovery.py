"""Preserve failed inline transcription and prepare byte-bound A04 execution."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];LAB=ROOT/'sprite-comfyui-lab';BASE=LAB/'research/experiments/R004'
SESSION='01a1ec7e-b958-7c41-a61c-63f19eba1669'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,x):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    a=BASE/'attempts/COMFY-R004-FACE-A01';claim=json.loads((a/'dispatch-claim.json').read_bytes())
    sessions=list((Path.home()/'.codex/sessions').glob('**/*'+SESSION+'*'))
    if len(sessions)!=1:raise ValueError('Ambiguous session')
    data=sessions[0].read_bytes()
    if hashlib.sha256(data[:claim['transcript_cursor_bytes']]).hexdigest()!=claim['transcript_prefix_sha256']:raise ValueError('Transcript prefix changed')
    rows=[json.loads(x) for x in data[claim['transcript_cursor_bytes']:].splitlines()]
    calls=[r['payload'] for r in rows if r.get('type')=='response_item' and r['payload'].get('type')=='custom_tool_call' and 'tools.image_gen__imagegen(packet)' in r['payload'].get('input','')]
    if len(calls)!=1:raise ValueError('One failed call required')
    call=calls[0]
    outputs=[r for r in rows if r.get('type')=='response_item' and r['payload'].get('type')=='custom_tool_call_output' and r['payload'].get('call_id')==call['call_id']]
    with (a/'failed-actual-call.js.snapshot').open('x',encoding='utf-8') as f:f.write(call['input'])
    put(a/'failed-tool-outputs.json',outputs)
    put(a/'failure.json',{'status':'FAILED_INPUT_PATH_AND_PROTOCOL','image_tool_invocations':1,'raw_images':0,'automatic_retry':0,
        'expected_script_sha256':sha(a/'direct-call.js'),'actual_script_sha256':sha(a/'failed-actual-call.js.snapshot'),
        'error':'Original Luna inline transcription omitted sprite-lab path component; tool unable to read reference before generating image.',
        'call_id':call['call_id'],'image_tool_elapsed_ms':'UNKNOWN: wrapper threw before timing result; functions output wall2.3s is not model inference',
        'host_image_events':sum(r.get('type')=='event_msg' and r['payload'].get('item',{}).get('kind')=='image_gen.generation' for r in rows),
        'batch_stopped':True,'hold_close_receipt':'checks/close.json'})
    put(BASE/'attempts/COMFY-R004-FACE-B01/cancelled.json',{'status':'NOT_DISPATCHED','reason':'A01 tool/protocol failure stopped original batch','image_tool_invocations':0})
    text=(LAB/'tools/face_trial_v3.py').read_text('utf-8')
    for old,new in [('FACE-A01','FACE-A02'),('FACE-B01','FACE-B02'),('candidate-v3.json','candidate-v4.json'),('preflight-v3.json','preflight-v4.json'),
        ('lease-intent.json','lease-intent-A04.json'),('lease.json','lease-A04.json'),('close.json','close-A04.json')]:text=text.replace(old,new)
    text=text.replace("LAB/'tools/prepare_face_recovery.py',","LAB/'tools/prepare_face_recovery.py', LAB/'tools/face_source_reader.py', LAB/'tools/prepare_face_execution_recovery.py',")
    text=text.replace("call,result,cid,chain=matches[0];expected=frozen[job/'direct-call.js'].decode('utf-8').strip()", "call,result,cid,chain=matches[0];expected=frozen[job/'loader-call.js'].decode('utf-8').strip()")
    text=text.replace("if not same_inline:raise ValueError('Only exact inline frozen source accepted; no AsyncFunction loader')", "if not same_inline:raise ValueError('Only exact frozen loader source accepted')\n    expected_command='python -X utf8 sprite-comfyui-lab/tools/face_source_reader.py --job '+job_id\n    exports=[]\n    for row in rows:\n        item=row.get('payload',{}).get('item',{})\n        if row.get('type')!='event_msg' or row['payload'].get('turn_id')!=turn or item.get('type')!='CommandExecution' or item.get('exit_code')!=0:continue\n        command=item.get('command',[])\n        if not isinstance(command,list) or command[-1]!=expected_command:continue\n        try:bundle=json.loads(item.get('aggregated_output',''))\n        except ValueError:continue\n        if bundle.get('job_id')==job_id and bundle.get('sha256')==hashlib.sha256(frozen[job/'direct-call.js']).hexdigest() and bundle.get('source')==frozen[job/'direct-call.js'].decode('utf-8'):exports.append(bundle)\n    if len(exports)!=1:raise ValueError('No unique exact source-reader dataflow')")
    text=text.replace("'source_execution_form':'inline exact source' if same_inline else 'byte-identical source via AsyncFunction'", "'source_execution_form':'exact frozen loader + exact single reader command and hash-bound source bytes'")
    with (LAB/'tools/face_trial_v4.py').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    for group in 'AB':
        old=BASE/'attempts'/('COMFY-R004-FACE-'+group+'01');job=BASE/'attempts'/('COMFY-R004-FACE-'+group+'02');job.mkdir()
        for name in ['tool-packet.json','prompt.txt']:
            with (job/name).open('xb') as f:f.write((old/name).read_bytes())
        inputs=json.loads((old/'inputs.json').read_bytes());inputs['output_path']=str(job/'raw.png');put(job/'inputs.json',inputs)
        direct=(old/'direct-call.js').read_text('utf-8').replace(old.name,job.name)
        with (job/'direct-call.js').open('x',encoding='utf-8',newline='\n') as f:f.write(direct)
        command='python -X utf8 sprite-comfyui-lab/tools/face_source_reader.py --job '+job.name
        loader='// @exec: {"yield_time_ms":120000,"max_output_tokens":700}\n'
        loader+='const loaded = await tools.exec_command('+json.dumps({'cmd':command,'workdir':'D:/Cloud/sprite-lab','shell':'C:/Windows/System32/cmd.exe','login':False,'max_output_tokens':6000})+');\n'
        loader+='if (loaded.exit_code !== 0) throw new Error("Frozen source read failed; stop");\nconst bundle = JSON.parse(loaded.output);\n'
        loader+='if (bundle.job_id !== '+json.dumps(job.name)+' || bundle.sha256 !== '+json.dumps(sha(job/'direct-call.js'))+') throw new Error("Source identity mismatch; stop");\n'
        loader+='const AsyncFunction = Object.getPrototypeOf(async function(){}).constructor;\nawait new AsyncFunction("tools", "text", bundle.source)(tools, text);\n'
        with (job/'loader-call.js').open('x',encoding='utf-8',newline='\n') as f:f.write(loader)
    put(BASE/'execution-recovery-A04.json',{'status':'AWAITING_ORIGINAL_ASTRA','reason':'Failed inline manual transcription changed reference path; no image returned',
        'old_jobs':['A01 failed once','B01 cancelled before dispatch'],'new_jobs':['COMFY-R004-FACE-A02','COMFY-R004-FACE-B02'],
        'changed_factor':'Byte-bound source-reader/loader execution, image request/prompt/ref bytes unchanged',
        'cumulative_budget':{'image_tool_invocation_cap':3,'failed_input_invocations_already_used':1,'fresh_invocations':2,'automatic_retry':0,'Comfy_graph_cap':10,'API_calls':0,'local_model_calls':0},
        'reuse':'8 calibration graphs already completed, RGB4 exact PASS plus direct RGB comparisonPASS; no graph repeats',
        'stop':'Any new protocol/tool/provenance failure stops both new jobs; never retry same named job. Restore A04 lease baseline.',
        'source_loader':'Exact outer source, one exclusive export receipt, verify and parse same bound bytes, exact host prompt/ref/false, complete one turn, unique savedPath/hint artifact',
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    print('Failed A01 retained; B01 cancelled; fresh reviewed execution packet required')
if __name__=='__main__':main()
