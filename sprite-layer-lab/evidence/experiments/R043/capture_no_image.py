"""Bind exactly one moderated request without inventing a raw artifact receipt."""
from pathlib import Path
import argparse,hashlib,json,re
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
TRACE=Path(r'C:\Users\cloud_hsu\.codex\sessions\2026\11\18\rollout-2026-11-18T10-31-30-01a1ec7e-b958-7c41-a61c-63f19eba1669.jsonl')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('turn');args=parser.parse_args();job=BASE/'attempts/R043-SE-F02-VISIBLE-BLADE-A01';read=lambda p:json.loads(p.read_text('utf-8-sig'));proof=read(BASE/'contracts/preflight-v1.json');packet=read(job/'tool-packet.json');inputs=read(job/'inputs.json')
    for row in proof['bound_files']:assert sha(APP/row['path'])==row['sha256']
    assert packet['prompt']==(job/'prompt.txt').read_text('utf-8') and packet['referenced_image_paths']==[v['path'] for v in inputs['references']]
    current=None;context=None;calls=[];outputs=[]
    for line in TRACE.open(encoding='utf-8'):
        row=json.loads(line);p=row.get('payload',{})
        if row.get('type')=='turn_context':
            current=p.get('turn_id')
            if current==args.turn:context={k:p.get(k) for k in ['turn_id','cwd','model','model_provider_id']}
        if current!=args.turn:continue
        code=p.get('input','');direct='tools.image_gen__imagegen(' in code;loader='new AsyncFunction' in code and 'await run(tools, store, text, generatedImage)' in code
        if p.get('type')=='custom_tool_call' and (direct or loader):
            if loader:
                match=re.search(r'const scriptPath = String.raw`([^`]+)`',code);assert match and Path(match[1]).resolve()==(job/'function-call.js').resolve();assert '"generatedImage", read.output)' in code
            else:assert code.strip()==(job/'function-call.js').read_text('utf-8').strip()
            calls.append({'call_id':p['call_id'],'timestamp':row['timestamp'],'code':code,'route':'REVIEWED_FILE_LOADER' if loader else 'DIRECT_CODE'})
        if p.get('type')=='custom_tool_call_output' and any(c['call_id']==p.get('call_id') for c in calls):outputs.append({'timestamp':row['timestamp'],'call_id':p['call_id'],'output':p.get('output')})
    assert context and context['model']=='gpt-6-luna' and len(calls)==len(outputs)==1
    output=outputs[0]['output'];assert isinstance(output,list) and all(v.get('type') in ['input_text','text'] for v in output);error='\n'.join(v.get('text','') for v in output)
    for value in ['400','moderation_blocked','violence','6326ab38-6c89-48bd-a626-c80c12e38f9e']:assert value in error
    assert not (job/'raw.png').exists() and not (job/'gui-result.json').exists();assert (job/'function-call.js').read_text('utf-8').count('tools.image_gen__imagegen(')==1
    result={'id':'R043-NO-IMAGE-SELECTED-EXECUTION','status':'INPUT_MODERATION_BLOCKED_NO_IMAGE','source_trace':str(TRACE),'turn_context':context,'calls':calls,'selected_error_output':outputs,'error_text':error,'request_id':'6326ab38-6c89-48bd-a626-c80c12e38f9e','http_status':400,'moderation_stage':'input','moderation_categories':['violence'],'attempted_image_tool_calls':1,'returned_images':0,'automatic_retries':0,'no_output_hint_or_artifact_returned':True,'raw_file_absent':True,'actual_packet_evidence':'Boundwrapper hash/packet/ref hashchecks andonecallsite verified; no providerreturnedpacket echo available','authored_tool_packet':packet,'executed_script_sha256':sha(job/'function-call.js'),'packet_sha256':sha(job/'tool-packet.json'),'provider_returned_image_model':None,'quality_outcome':'UNOBSERVED_NO_IMAGE_NOT_GEOMETRY_FAILURE','no_full_session_or_base64_copied':True}
    with (job/'selected-no-image-execution.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps({'status':result['status'],'attempted_image_tool_calls':1,'returned_images':0,'request_id':result['request_id']}))
if __name__=='__main__':main()
