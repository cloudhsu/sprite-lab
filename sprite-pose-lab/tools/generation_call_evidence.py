"""Only explicitly reviewed, hash-bound preimage failures may be excluded."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import hashlib
import json
import re
import shutil
from PIL import Image
import motion_production as p

digest=lambda value:hashlib.sha256(value.encode('utf-8')).hexdigest()

def excluded_wrapper(call_id,code,output,app=None):
    app=relocate(Path(app))if app is not None else p.APP
    registry=relocate(app/'evidence/measurements/WRAPPER-CALL-EXCLUSIONS.json')
    if not registry.exists():return False
    row=p.read(registry).get('entries',{}).get(call_id)
    if not row:return False
    if row.get('status')!='ASTRA_REVIEWED_PREIMAGE_ONLY'or row.get('image_calls')!=0:raise ValueError('Unreviewed wrapper exclusion')
    if digest(code)!=row['input_sha256']or digest(json.dumps(output,ensure_ascii=False,sort_keys=True))!=row['output_sha256']:raise ValueError('Wrapper exclusion evidence changed')
    return True

def emitted_packets(value):
    if isinstance(value,dict):
        if value.get('type')in ['image','input_image']:return
        if 'actual_tool_packet'in value:yield value['actual_tool_packet']
        for k,v in value.items():
            if k not in ['data','image_url','actual_tool_packet']:yield from emitted_packets(v)
    elif isinstance(value,list):
        for v in value:yield from emitted_packets(v)
    elif isinstance(value,str):
        try:v=json.loads(value)
        except ValueError:return
        if isinstance(v,(dict,list)):yield from emitted_packets(v)

def collect_actual(job,result_file):
    job=relocate(Path(job));packet=p.read(job/'tool-packet.json');started=p.read(job/'call-start.json')['recorded_at_utc'];result=p.read(result_file)
    log=next((Path.home()/'.codex/sessions').glob('**/*'+p.SESSION+'*'));calls={};outputs={}
    with log.open(encoding='utf-8')as f:
        for line in f:
            if not line.endswith('\n'):break
            r=json.loads(line)
            if r.get('timestamp','')<started:continue
            v=r.get('payload',{})
            if v.get('type')=='custom_tool_call'and'tools.image_gen__imagegen('in v.get('input',''):calls[v['call_id']]=v
            if v.get('type')=='custom_tool_call_output':outputs[v.get('call_id')]=v
    excluded=[cid for cid,c in calls.items()if excluded_wrapper(cid,c['input'],outputs.get(cid,{}))]
    actual=[c for cid,c in calls.items()if cid not in excluded]
    if len(actual)!=1:raise ValueError('Expected exactly one actual image wrapper after reviewed exclusions')
    call=actual[0];code=call['input'];match=re.search(r'const\s+packet\s*=\s*',code)
    inline=job/'tui-inline-A04.js'
    if inline.exists():
        if code.strip()!=inline.read_text(encoding='utf-8').strip():raise ValueError('Actual inline loader program differs from reviewed authored code')
        packets=list(emitted_packets(outputs.get(call['call_id'],{})))
        if len(packets)!=1:raise ValueError('Exact actual packet attestation missing')
        submitted=packets[0]
    else:
        if not match:raise ValueError('No literal actual packet')
        literal=re.sub(r'(?m)^(\s*)(prompt|transparent_background|referenced_image_paths)\s*:',r'\1"\2":',code[match.end():]);submitted,_=json.JSONDecoder().raw_decode(literal)
    if submitted!=packet or code.count('tools.image_gen__imagegen(')!=1:raise ValueError('Actual image packet differs')
    hints=list(p.hints(outputs.get(call['call_id'],{})));paths=[]
    for hint in hints:paths.extend(relocate(Path(s)).resolve()for s in re.findall(r'([A-Za-z]:\\[^:\r\n]*?\\exec-[0-9a-f-]{36}\.png)',hint))
    paths=list(dict.fromkeys(paths))
    if len(paths)!=1:raise ValueError('No unique exact-call fullpath artifact')
    source=paths[0]
    if not lab_contains(source, Path.home()/'.codex/generated_images'/p.SESSION)or not source.is_file():raise ValueError('Unexpected source')
    raw=job/'raw.png'
    if raw.exists():raise ValueError('Never overwrite raw')
    shutil.copyfile(source,raw)
    if source.read_bytes()!=raw.read_bytes():raise ValueError('Copy differs')
    with Image.open(source)as im:dim=list(im.size);mode=im.mode;alpha=list(im.getchannel('A').getextrema())if'A'in im.getbands()else None
    p.put(job/'actual-function-call.js',code);p.put(job/'worker-result.json',result)
    meta={'job_id':job.name,'actual_tool_packet':packet,'actual_submitted_prompt':packet['prompt'],'original_session_id':p.SESSION,'wrapper_call_id':call['call_id'],'actual_image_calls':1,'excluded_nonimage_wrappers':excluded,'raw_source':str(source),'raw_destination':str(raw),'source_sha256':p.sha(source),'raw_sha256':p.sha(raw),'full_source_path_verified_in_exact_call_output':True,'output_hints':hints,'byte_identical_copy':True,'dimensions':dim,'mode':mode,'alpha_extrema':alpha,'requested_role_model':'gpt-6-luna','backing_image_model':'UNKNOWN','provider_image_call_id':'UNKNOWN','collector_sha256':p.sha(__file__),'source_artifact_identity':'Full path only from matching actualimagecalloutput; explicit reviewed0image wrapperexcluded, originalclaim/failedwrapper retained'}
    p.put(job/'gui-result.json',meta)
    return meta
