"""R012 root bookkeeping for direct Luna imagegen skill calls; no worker Python loader."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
from datetime import datetime,timezone
from PIL import Image
import reference_trial as transcript
from collect_reference_artifact import artifact_paths

ROOT=Path(__file__).resolve().parents[2];APP=ROOT/'sprite-pixel-lab';BASE=APP/'research/experiments/R012'
HOLD=ROOT/'sprite-layer-lab/runtime/generation-hold.json';SESSION=transcript.SESSION
JOBS=['PIXEL-R012-ORIGINAL-A01','PIXEL-R012-ACCEPTED-B01','PIXEL-R012-ORIGINAL-A02','PIXEL-R012-ACCEPTED-B02']
PROOF='../sprite-pixel-lab/research/experiments/R012/preflight.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def put(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8')as f:f.write(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')

def direct_packet(script):
    if len(re.findall(r'tools\.image_gen__imagegen\s*\(\s*packet\s*\)',script))!=1:raise ValueError('Expected one direct imagegen(packet) call')
    matches=list(re.finditer(r'const\s+packet\s*=\s*',script))
    if len(matches)!=1:raise ValueError('Expected one literal packet binding')
    packet,end=json.JSONDecoder().raw_decode(script[matches[0].end():])
    tail=script[matches[0].end()+end:]
    if re.search(r'packet\s*(?:\.[\w]+|\[).*?=',tail):raise ValueError('Packet mutation after literal')
    return packet

def generation_evidence(rows,expected_script):
    turns={r['payload']['turn_id']for r in rows if r.get('type')=='turn_context'and r['payload'].get('turn_id')}
    if len(turns)!=1:raise ValueError('Expected exactly one dispatched Luna turn')
    turn_id=next(iter(turns))
    calls=[r['payload']for r in rows if r.get('type')=='response_item'and r['payload'].get('type')=='custom_tool_call'and r['payload'].get('input','').strip()==expected_script]
    if len(calls)!=1:raise ValueError('Expected exactly one frozen direct script call')
    images=[r['payload']for r in rows if r.get('type')=='event_msg'and r['payload'].get('type')=='item_completed'and r['payload'].get('item',{}).get('type')=='Extension'and r['payload']['item'].get('kind')=='image_gen.generation']
    if len(images)!=1 or images[0].get('turn_id')!=turn_id:raise ValueError('Extra or missing actual image generation, including calls without job ID')
    image=images[0]['item']
    if image.get('status')!='completed':raise ValueError('Image generation did not complete')
    return turn_id,calls[0]['call_id'],image

def prepare():
    if BASE.exists():raise ValueError('Fresh round only')
    old=APP/'research/experiments/R011';original=read(old/'contract.json')
    for arm,name in [('ORIGINAL','original.png'),('ACCEPTED','accepted.png')]:
        p=BASE/'inputs'/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(old/'inputs'/name,p)
    for job_id in JOBS:
        arm='ORIGINAL'if'-ORIGINAL-'in job_id else'ACCEPTED';reference=BASE/'inputs'/(arm.lower()+'.png')
        old_job=job_id.replace('R012','R011');packet=read(old/'attempts'/old_job/'tool-packet.json');packet['referenced_image_paths']=[str(reference)]
        dest=BASE/'attempts'/job_id;put(dest/'tool-packet.json',packet)
        (dest/'prompt.txt').write_text(packet['prompt']+'\n',encoding='utf-8',newline='\n')
        put(dest/'inputs.json',{'arm':arm,'references':[{'path':str(reference),'sha256':sha(reference),'role':'Input image 1 identity-only, same prompt in both arms'}],'output_path':str(dest/'raw.png')})
    contract={**original,'id':'PIXEL-R012','date':'2026-12-16','jobs':JOBS,'order':JOBS,
        'execution':'Existing Luna directly uses the imagegen skill built-in tool. Root handles preflight, bound packet check, raw collection and composition. No worker Python input loader or image-input ticket.',
        'routing':{'source':'User instruction 2026-12-16','API_quota':'USER_REPORTED_UNAVAILABLE','quota_probed':False,'API_or_key_access':False,'route':'original Luna imagegen skill / built-in imagegen','backing_image_model':'UNKNOWN'},
        'previous_attempt':'R011 stopped on pre-image shell launch failure: 0 image calls. Original role cmd.exe type read path subsequently verified successfully.',
        'infrastructure_recovery':{'allowed':'Before any image call, one retry of read-only packet loading via verified cmd.exe normal-permission path in same role, if initial CreateProcess/access-denied occurs. Record exact error, transcript and no-image state. No prompt/ref/model/path changes.','max_read_only_recovery_per_job':1,'after_image_call':'Any image tool/moderation/packet mismatch/collection failure stops batch; no retry.'},
        'stops':['any bound hash, hold or destination mismatch: no image call','one root claim per job, previous successful collection required','image/moderation/protocol/collection failure: stop entire batch, 0 retries','keep every raw/failure; no local repairs, no direction expansion'],
        'source_execution_guard':'sprite-pixel-lab/tools/luna_reference_trial.py'}
    put(BASE/'contract.json',contract)
    files=sorted(p for p in BASE.rglob('*')if p.is_file())+[Path(__file__),Path(transcript.__file__),ROOT/'sprite-pixel-lab/tools/collect_reference_artifact.py',APP/'tools/finish_b_repeat.py',APP/'research/experiments/R005/B/P1/palette.json',APP/'research/reviews/OWNER-20261216-01/decision.json',APP/'tests/test_luna_direct_packet.py']
    put(BASE/'candidate.json',{'status':'AWAITING_ORIGINAL_ASTRA','jobs':JOBS,'bound_files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}for p in files]});print(sha(BASE/'candidate.json'))

def verify(job_id):
    proof=read(BASE/'preflight.json')
    if proof['status']!='MODEL_TRIAL_ALLOWED'or proof['candidate_sha256']!=sha(BASE/'candidate-v2.json')or proof['jobs']!=JOBS:raise ValueError('Preflight mismatch')
    for row in read(BASE/'candidate-v2.json')['bound_files']:
        p=(ROOT/row['path']).resolve()
        if not p.is_relative_to(ROOT)or sha(p)!=row['sha256']:raise ValueError('Bound input changed')
    job=BASE/'attempts'/job_id;packet=read(job/'tool-packet.json');inputs=read(job/'inputs.json')
    if packet['referenced_image_paths']!=[r['path']for r in inputs['references']]or packet['transparent_background']is not True:raise ValueError('Packet refs or alpha changed')
    for row in inputs['references']:
        p=Path(row['path']).resolve()
        if not p.is_relative_to(BASE)or sha(p)!=row['sha256']:raise ValueError('Wrong physical reference')
    if inputs['output_path']!=str(job/'raw.png'):raise ValueError('Wrong destination')
    return job,packet

def open_lease():
    for j in JOBS:verify(j)
    raw=HOLD.read_bytes();hold=json.loads(raw)
    if not hold['active']:raise ValueError('Expected active original hold')
    p=BASE/'checks/hold-original.json';p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(raw)
    for j in JOBS:hold['allowed_trial_jobs'][j]={'preflight':PROOF,'preflight_sha256':sha(BASE/'preflight.json')}
    HOLD.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    put(BASE/'checks/lease.json',{'baseline_sha256':hashlib.sha256(raw).hexdigest(),'leased_sha256':sha(HOLD),'jobs':JOBS});print('Four direct Luna skill calls allowed; hold remains active.')

def claim(job_id):
    job,_=verify(job_id);hold=read(HOLD)
    if sha(HOLD)!=read(BASE/'checks/lease.json')['leased_sha256']or not hold['active']or hold['allowed_trial_jobs'].get(job_id)!={'preflight':PROOF,'preflight_sha256':sha(BASE/'preflight.json')}:raise ValueError('Leased hold mismatch')
    for prev in JOBS[:JOBS.index(job_id)]:
        p=BASE/'attempts'/prev;r=read(p/'gui-result.json')
        if 'error'in r or r['image_calls']!=1 or not r['byte_identical_copy']or r['raw_sha256']!=sha(p/'raw.png')or r['source_sha256']!=sha(p/'raw.png'):raise ValueError('Prior collection not successful')
    if any((job/n).exists()for n in ['raw.png','tool-result.json','gui-result.json']):raise ValueError('Already attempted')
    sessions=list((Path.home()/'.codex/sessions').glob('**/*'+SESSION+'*'))
    if len(sessions)!=1:raise ValueError('Ambiguous original Luna transcript')
    transcript_bytes=sessions[0].read_bytes()
    if not transcript_bytes.endswith(b'\n'):raise ValueError('Transcript cursor not at a complete event')
    put(job/'dispatch-claim.json',{'job_id':job_id,'packet_sha256':sha(job/'tool-packet.json'),'direct_script_sha256':sha(job/'direct-call.js'),'preflight_sha256':sha(BASE/'preflight.json'),'one_image_call':True,'transcript_cursor_bytes':len(transcript_bytes),'transcript_prefix_sha256':hashlib.sha256(transcript_bytes).hexdigest(),'at_utc':datetime.now(timezone.utc).isoformat()});print('One direct call claimed.')

def collect(job_id):
    job,expected=verify(job_id);claim_data=read(job/'dispatch-claim.json')
    if claim_data['packet_sha256']!=sha(job/'tool-packet.json')or claim_data['preflight_sha256']!=sha(BASE/'preflight.json')or claim_data['direct_script_sha256']!=sha(job/'direct-call.js'):raise ValueError('Changed dispatch claim')
    sessions=list((Path.home()/'.codex/sessions').glob('**/*'+SESSION+'*'))
    if len(sessions)!=1:raise ValueError('Ambiguous original Luna transcript')
    transcript_bytes=sessions[0].read_bytes();cursor=claim_data['transcript_cursor_bytes']
    if hashlib.sha256(transcript_bytes[:cursor]).hexdigest()!=claim_data['transcript_prefix_sha256']:raise ValueError('Dispatch transcript prefix changed')
    rows=[json.loads(line)for line in transcript_bytes[cursor:].decode('utf-8').splitlines()]
    script=(job/'direct-call.js').read_text(encoding='utf-8').strip()
    turn_id,actual_call_id,event=generation_evidence(rows,script);actual=direct_packet(script)
    if actual!=expected:raise ValueError('Direct actual packet differs from reviewed packet')
    refs=read(job/'inputs.json')['references']
    if event.get('revisedPrompt')!=expected['prompt']or event.get('transparentBackground')is not True or [(Path(v['path']).resolve(),v['sha256'])for v in event.get('inputImages',[])]!=[(Path(v['path']).resolve(),v['sha256'])for v in refs]:raise ValueError('Actual host image event differs from reviewed prompt/refs')
    result,call_id,chain=transcript.parse_chain(rows,script,job_id);put(job/'tool-result.json',result)
    if 'error'in result or result.get('image_calls')!=1 or call_id!=actual_call_id:raise ValueError('Image tool failed or call count differs; stop batch')
    sources=artifact_paths(result['output_hint'])
    if len(sources)!=1:raise ValueError('Ambiguous exact artifact')
    source=Path(sources[0]).resolve()
    if not source.is_relative_to(Path.home()/'.codex/generated_images'/SESSION):raise ValueError('Wrong role artifact')
    if source!=Path(event['savedPath']).resolve():raise ValueError('Output hint and actual host image artifact differ')
    with (job/'actual-call.js.snapshot').open('x',encoding='utf-8')as f:f.write(script+'\n')
    with (job/'raw.png').open('xb')as f,source.open('rb')as original:shutil.copyfileobj(original,f)
    if sha(source)!=sha(job/'raw.png'):raise ValueError('Raw copy mismatch')
    with Image.open(source)as im:dimensions=list(im.size);mode=im.mode;alpha=list(im.getchannel('A').getextrema())if'A'in im.getbands()else None
    put(job/'gui-result.json',{**result,'actual_tool_packet':actual,'source_path':str(source),'raw_sha256':sha(job/'raw.png'),'source_sha256':sha(source),'byte_identical_copy':True,'dimensions':dimensions,'mode':mode,'alpha_extrema':alpha,'original_session_id':SESSION,'actual_Luna_turn_id':turn_id,'host_generation_event_id':event.get('id'),'host_generation_id':event.get('generationId'),'actual_image_events_in_dispatched_turn':1,'wrapper_call_id':call_id,'same_cell_output_call_ids':chain,'backing_image_model':'UNKNOWN','provider_image_call_id':'UNKNOWN'})
    print(json.dumps({'job':job_id,'elapsed_ms':result['image_tool_elapsed_ms'],'raw_sha256':sha(job/'raw.png')}))

def close():
    lease=read(BASE/'checks/lease.json');raw=(BASE/'checks/hold-original.json').read_bytes()
    if sha(HOLD)!=lease['leased_sha256']or hashlib.sha256(raw).hexdigest()!=lease['baseline_sha256']:raise ValueError('Hold changed; cannot restore blindly')
    HOLD.write_bytes(raw);put(BASE/'checks/close.json',{'restored_hold_sha256':sha(HOLD),'active':read(HOLD)['active'],'raw_count':sum((BASE/'attempts'/j/'raw.png').exists()for j in JOBS)});print('Original active hold restored byte-for-byte.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','open','claim','collect','close']);p.add_argument('--job',choices=JOBS);a=p.parse_args();{'prepare':prepare,'open':open_lease,'claim':lambda:claim(a.job),'collect':lambda:collect(a.job),'close':close}[a.command]()
