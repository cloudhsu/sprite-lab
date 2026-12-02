"""Root-only custody for the exact original-Luna tool result; never generates art."""
from pathlib import Path
from datetime import datetime
import argparse
import hashlib
import json
import re
import shutil
from PIL import Image

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def collect(arm):
    assert arm == 'A'
    job=f'POSE-R011-W-ATLAS-{arm}-A01';folder=BASE/'attempts'/job
    last=ROOT/'sprite-pose-lab/runtime/R011'/(job+'-last.txt')
    result=json.loads(last.read_text(encoding='utf-8'))
    assert result['job_id']==job and result['image_calls']==1
    hint=result['output_hint']
    paths=re.findall(r'([A-Za-z]:\\[^:\r\n]*?\\exec-[0-9a-f-]{36}\.png)',hint)
    assert len(paths)==1
    source=Path(paths[0]).resolve()
    assert source.is_relative_to(Path.home()/'.codex/generated_images/01a1ec7e-b958-7c41-a61c-63f19eba1669') and source.is_file()
    packet=json.loads((folder/'tool-packet.json').read_text(encoding='utf-8'))
    started=datetime.fromisoformat(json.loads((folder/'call-start.json').read_text())['recorded_at_utc'])
    transcript=next((Path.home()/'.codex/sessions').glob('**/*01a1ec7e-b958-7c41-a61c-63f19eba1669*'))
    calls=[];outputs={}
    for line in transcript.open(encoding='utf-8'):
        r=json.loads(line)
        if not r.get('timestamp') or datetime.fromisoformat(r['timestamp'].replace('Z','+00:00'))<started:continue
        p=r.get('payload',{})
        if r.get('type')=='response_item' and p.get('type')=='custom_tool_call' and 'tools.image_gen__imagegen(' in p.get('input',''):
            text=p['input'];m=re.search(r'const\s+packet\s*=\s*',text);assert m
            literal=re.sub(r'(?m)^(\s*)(prompt|transparent_background|referenced_image_paths)\s*:',r'\1"\2":',text[m.end():])
            actual,_=json.JSONDecoder().raw_decode(literal);assert actual==packet
            assert text.count('tools.image_gen__imagegen(')==1
            calls.append({'call_id':p['call_id'],'tool':p['name'],'timestamp':r['timestamp'],'input':text})
        if r.get('type')=='response_item' and p.get('type') in ['custom_tool_call_output','function_call_output']:
            outputs[p.get('call_id')]=json.dumps(p,ensure_ascii=False)
    assert len(calls)==1 and source.name in outputs.get(calls[0]['call_id'],''), 'Exact call/artifact evidence absent'
    assert not (folder/'raw.png').exists() and not (folder/'gui-result.json').exists()
    shutil.copyfile(source,folder/'raw.png')
    assert source.read_bytes()==(folder/'raw.png').read_bytes()
    with Image.open(folder/'raw.png')as im:
        dimensions=list(im.size);mode=im.mode;alpha=list(im.getchannel('A').getextrema()) if 'A'in im.getbands()else None
    (folder/'actual-function-call.js').write_text(calls[0]['input'],encoding='utf-8')
    shutil.copyfile(last,folder/'worker-result.json')
    metadata={'job_id':job,'actual_tool_packet':packet,'actual_submitted_prompt':packet['prompt'],
              'ordered_reference_paths':packet['referenced_image_paths'],
              'tool_call_identity':{'original_session_id':'01a1ec7e-b958-7c41-a61c-63f19eba1669',
                 'wrapper_call_id':calls[0]['call_id'],'wrapper_tool':calls[0]['tool'],
                 'image_tool':'tools.image_gen__imagegen','separate_provider_image_call_id':None,
                 'per_job_call_count':1,'actual_packet_verified_against_recorded_function_call':True,
                 'artifact_path_present_in_matching_tool_output':True},
              'output_hint':hint,'raw_source':str(source),'raw_destination':str(folder/'raw.png'),
              'source_sha256':sha(source),'raw_sha256':sha(folder/'raw.png'),'byte_identical_copy':True,
              'dimensions':dimensions,'png_mode':mode,'alpha':{'extrema':alpha},
              'requested_role_model':'gpt-6-luna','exact_backing_image_model_if_exposed':None,
              'transport':'same-UUID codex exec resume, built-in tool; root guarded claim/custody',
              'actual_function_call_sha256':sha(folder/'actual-function-call.js'),
              'worker_request_sha256':sha(folder/'worker-request.txt'),
              'collector_sha256':sha(Path(__file__)),
              'limits':'Wrapper call ID is not the unexposed provider image call ID. Role model is not backing image model.'}
    with (folder/'gui-result.json').open('x',encoding='utf-8')as f:
        json.dump(metadata,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({'job_id':job,'raw_sha256':metadata['raw_sha256'],'dimensions':dimensions,
                      'mode':mode,'alpha':alpha,'actual_packet_verified':True,'image_calls':1}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--arm',required=True,choices=['A','B'])
    collect(parser.parse_args().arm)
