"""Root audit of complete output_hint paths at the exact original tool call ID."""
from pathlib import Path
import argparse
import hashlib
import json
import re

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def hints(value):
    if isinstance(value,dict):
        if value.get('type')in ['input_image','image']:
            return
        if isinstance(value.get('output_hint'),str):yield value['output_hint']
        for key,item in value.items():
            if key not in ['output_hint','image_url','data']:yield from hints(item)
    elif isinstance(value,list):
        for item in value:yield from hints(item)
    elif isinstance(value,str):
        try:decoded=json.loads(value)
        except (json.JSONDecodeError,ValueError):return
        if isinstance(decoded,(dict,list)):yield from hints(decoded)


def audit(round_id,arm,output):
    assert round_id in ['R009','R010','R011']and arm in ['A','B']
    job=APP/f'evidence/experiments/{round_id}/attempts/POSE-{round_id}-W-ATLAS-{arm}-A01'
    meta=json.loads((job/'gui-result.json').read_text(encoding='utf-8'))
    cid=meta['tool_call_identity']['wrapper_call_id']
    transcript=next((Path.home()/'.codex/sessions').glob('**/*01a1ec7e-b958-7c41-a61c-63f19eba1669*'))
    matches=[]
    for line in transcript.open(encoding='utf-8'):
        row=json.loads(line);payload=row.get('payload',{})
        if row.get('type')=='response_item'and payload.get('type')=='custom_tool_call_output'and payload.get('call_id')==cid:
            matches.append(payload)
    assert len(matches)==1,'Ambiguous exact-call output'
    actual_hints=list(hints(matches[0]['output']));assert actual_hints
    paths=[]
    for hint in actual_hints:
        for path in re.findall(r'([A-Za-z]:\\[^:\r\n]*?\\exec-[0-9a-f-]{36}\.png)',hint):paths.append(Path(path).resolve())
    paths=list(dict.fromkeys(paths));assert len(paths)==1,'Ambiguous full artifact path'
    source=Path(meta['raw_source']).resolve()
    assert paths[0]==source and source.is_file()
    assert sha(source)==meta['source_sha256']==meta['raw_sha256']==sha(job/'raw.png')
    output=Path(output).resolve();assert output.is_relative_to(APP/'evidence')and not output.exists()
    output.parent.mkdir(parents=True,exist_ok=True)
    result={'status':'PASS_FULL_PATH_AND_SOURCE_SHA','job_id':job.name,'exact_wrapper_call_id':cid,
            'actual_output_hints':actual_hints,'normalized_source_path':str(source),'source_sha256':sha(source),
            'raw_sha256':sha(job/'raw.png'),'full_path_verified_not_just_basename':True,
            'gui_metadata_sha256':sha(job/'gui-result.json'),'transcript_source':str(transcript),
            'mechanism':'Parse output_hint JSON from the matching call_id tool output; images/base64 excluded',
            'model_calls':0,'raw_changes':0}
    with output.open('x',encoding='utf-8')as stream:json.dump(result,stream,ensure_ascii=False,indent=2);stream.write('\n')
    print(json.dumps({'job':job.name,'status':result['status'],'model_calls':0}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--round',required=True,choices=['R009','R010','R011']);parser.add_argument('--arm',required=True,choices=['A','B']);parser.add_argument('--output',required=True)
    args=parser.parse_args();audit(args.round,args.arm,args.output)
