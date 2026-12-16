"""R011: reference-image source A/B, original frozen prompt and BOX workflow."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
from datetime import datetime,timezone
from PIL import Image
import reference_trial as old
from collect_reference_artifact import artifact_paths

ROOT=Path(__file__).resolve().parents[2];APP=ROOT/'sprite-pixel-lab';BASE=APP/'research/experiments/R011';HOLD=ROOT/'sprite-layer-lab/runtime/generation-hold.json';JOBS=['PIXEL-R011-ORIGINAL-A01','PIXEL-R011-ACCEPTED-B01','PIXEL-R011-ORIGINAL-A02','PIXEL-R011-ACCEPTED-B02'];SESSION=old.SESSION
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8')as s:s.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def textfile(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8')as s:s.write(v)



def packet_loader(job_id, packet_sha):
    return f'''// @exec: {{"yield_time_ms": 120000, "max_output_tokens": 700}}
const checked = await tools.exec_command({{cmd: "python -B -X utf8 sprite-pixel-lab/tools/reference_context_trial.py packet --job {job_id}", shell: "C:\\\\Windows\\\\System32\\\\cmd.exe", login: false, workdir: "D:\\\\Cloud\\\\sprite-lab", sandbox_permissions: "require_escalated", justification: "Consume the reviewed one-use R011 image-input ticket and read the exact packet.", max_output_tokens: 2500}});
if (checked.exit_code !== 0) throw new Error("Guarded file packet refused: " + checked.output);
const verified = JSON.parse(checked.output);
if (verified.job_id !== "{job_id}" || verified.packet_sha256 !== "{packet_sha}" || !verified.packet || typeof verified.packet.prompt !== "string" || verified.packet.transparent_background !== true || !Array.isArray(verified.packet.referenced_image_paths) || verified.packet.referenced_image_paths.length !== 1 || Object.keys(verified.packet).sort().join(",") !== "prompt,referenced_image_paths,transparent_background") throw new Error("Wrong job/hash/packet structure");
const startedAt = new Date().toISOString(), startedMs = Date.now();
try {{
  const result = await tools.image_gen__imagegen(verified.packet);
  text({{job_id: "{job_id}", packet_sha256: verified.packet_sha256, started_at_utc: startedAt, ended_at_utc: new Date().toISOString(), image_tool_elapsed_ms: Date.now()-startedMs, image_calls: 1, output_hint: result.output_hint, requested_role_model: "gpt-6-luna", backing_image_model: "UNKNOWN"}});
}} catch (error) {{
  text({{job_id: "{job_id}", packet_sha256: verified.packet_sha256, started_at_utc: startedAt, ended_at_utc: new Date().toISOString(), image_tool_elapsed_ms: Date.now()-startedMs, image_calls: 1, error: String(error)}});
}}
'''


def prepare():
    if BASE.exists():raise ValueError('New experiment destination only')
    original_packet_path=APP/'research/experiments/R004/attempts/PIXEL-R004-PIXEL-B01/tool-packet.json'
    original=read(original_packet_path)
    sources={'ORIGINAL':APP/'research/experiments/R004/inputs/identity.png','ACCEPTED':APP/'research/experiments/R004/attempts/PIXEL-R004-PIXEL-B01/raw.png'}
    refs={}
    for arm,source in sources.items():
        target=BASE/'inputs'/(arm.lower()+'.png');target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target);refs[arm]=target
    for job_id in JOBS:
        arm='ORIGINAL'if'-ORIGINAL-'in job_id else'ACCEPTED';job=BASE/'attempts'/job_id
        tool_packet={**original,'referenced_image_paths':[str(refs[arm])]}
        put(job/'tool-packet.json',tool_packet);textfile(job/'prompt.txt',tool_packet['prompt']+'\n')
        put(job/'inputs.json',{'arm':arm,'references':[{'path':str(refs[arm]),'sha256':sha(refs[arm]),'role':'Input image 1 identity-only, same wording in both arms'}],'output_path':str(job/'raw.png')})
        textfile(job/'function-call-v2.js',packet_loader(job_id,sha(job/'tool-packet.json')))
    put(BASE/'contract.json',{'id':'PIXEL-R011','date':'2026-12-16','status':'FROZEN_BEFORE_GENERATION',
        'hypothesis':'Replacing the original pose identity image with the accepted B pixel-front image may reduce visible design drift in front-facing raw and fixed BOX outputs.',
        'primary_factor':'Reference image pixels/content only: original Pose-derived identity versus accepted R004 B raw. Both use the exact original B prompt and its IDENTITY ONLY role.',
        'not_isolated':'The replacement image bundles style, standing pose and shape information. This does not isolate style alone or test an added explicit style-reference instruction.',
        'prompt_source':{'path':original_packet_path.relative_to(ROOT).as_posix(),'sha256':sha(original_packet_path)},
        'source_images':{arm:{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}for arm,p in sources.items()},
        'fixed':['exact original B prompt text and transparency parameter','same original Luna session and built-in tool path','one reference per call','front natural standing / anatomical right sword / empty left','R005 B P1 fixed palette, BOX, alpha>=128, no dither or retouch','same static whole-foreground fit rule; no animation recentering'],
        'order':JOBS,'order_design':'alternating A1/B1/A2/B2, declared in advance; not randomized','jobs':JOBS,
        'budget':{'total_image_calls':4,'per_arm':2,'per_job':1,'automatic_retry':0,'repair_calls':0},
        'session_id':SESSION,'requested_role_model':'gpt-6-luna','backing_image_model':'UNKNOWN','seed':'UNKNOWN','API_or_key_access':False,
        'implementation_provenance':{'base_guard':'sprite-pixel-lab/tools/b_repeat_file_trial.py','base_guard_sha256':'437b3fd7fbb63fc00e81b6951d433590b1da80b59112f4f3e072030ff46200d5'},
        'criteria':['actual packet/prompt/reference hashes and exact wrapper provenance','image-call elapsed milliseconds and exact raw copy','hair, shoes, held/free hands as independent AI observations, not inferred owner verdicts','raw versus BOX on light/dark at native and integer zoom','detect exact byte/pixel copies of accepted B; copying a static reference is not pose generalization','all candidates retained, output and owner review separate'],
        'limits':['n=2 per arm is exploratory, not a long-term success-rate estimate','seed and backing model/version UNKNOWN','existing Luna session has prior history; per-call refs are bounded but no claim of blind review'],
        'stops':['bound hash, destination or full hold mismatch: no call','root exclusive dispatch plus worker one-use file packet, no manual prompt transcription','each previous job must be collected with matching raw/provenance before next dispatch','any tool, moderation or protocol failure stops the whole batch; no retry or fallback','no local repairs, additional directions or animation expansion'],
        'owner_review':{'status':'NOT_REVIEWED','label':'本輪全部新圖作者尚未驗收'}})
    files=sorted(p for p in BASE.rglob('*')if p.is_file())+[Path(__file__),Path(old.__file__),ROOT/'sprite-pixel-lab/tools/collect_reference_artifact.py',APP/'tools/finish_b_repeat.py',APP/'research/experiments/R005/B/P1/palette.json',APP/'research/reviews/OWNER-20261216-01/decision.json',APP/'tests/test_reference_context_guard.py']
    put(BASE/'candidate.json',{'status':'AWAITING_ORIGINAL_ASTRA','jobs':JOBS,'bound_files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}for p in files]})
    print(sha(BASE/'candidate.json'))


def verify(job_id):
    p=read(BASE/'preflight.json')
    if p['status']!='MODEL_TRIAL_ALLOWED'or p['candidate_sha256']!=sha(BASE/'candidate.json')or p['jobs']!=JOBS:raise ValueError('Missing exact preflight')
    for row in read(BASE/'candidate.json')['bound_files']:
        path=(ROOT/row['path']).resolve()
        if not path.is_relative_to(ROOT)or sha(path)!=row['sha256']:raise ValueError('Changed bound input')
    job=BASE/'attempts'/job_id;packet=read(job/'tool-packet.json');inputs=read(job/'inputs.json')
    if packet['transparent_background']is not True or packet['referenced_image_paths']!=[r['path']for r in inputs['references']]:raise ValueError('Changed packet')
    for row in inputs['references']:
        p=Path(row['path']).resolve()
        if not p.is_relative_to(BASE)or sha(p)!=row['sha256']:raise ValueError('Changed reference')
    if inputs['output_path']!=str(job/'raw.png'):raise ValueError('Wrong destination')
    return job,packet


def packet(job_id):
    job, _ = verify(job_id)
    claim = read(job/'dispatch-claim.json')
    for key,path in [('wrapper_sha256',job/'function-call-v2.js'),('preflight_sha256',BASE/'preflight.json')]:
        if claim[key] != sha(path): raise ValueError('Changed dispatch claim binding')
    # The hash comparison and JSON decoding use exactly the same bytes.
    packet_bytes = (job/'tool-packet.json').read_bytes()
    packet_sha = hashlib.sha256(packet_bytes).hexdigest()
    if packet_sha != claim['packet_sha256']: raise ValueError('Changed dispatch claim binding')
    tool_packet = json.loads(packet_bytes)
    if set(tool_packet) != {'prompt','transparent_background','referenced_image_paths'} or not isinstance(tool_packet['prompt'],str) or tool_packet['transparent_background'] is not True or not isinstance(tool_packet['referenced_image_paths'],list) or len(tool_packet['referenced_image_paths']) != 1: raise ValueError('Invalid packet structure')
    if sha(HOLD) != read(BASE/'checks/lease.json')['leased_sha256']: raise ValueError('Leased hold changed at image input')
    if not read(HOLD)['active']: raise ValueError('Expected active hold')
    if any((job/n).exists() for n in ['raw.png','tool-result.json','gui-result.json']): raise ValueError('Output already collected')
    put(job/'image-input-consumed.json',{'job_id':job_id,'packet_sha256':packet_sha,'one_use':True,'claimed_at_utc':datetime.now(timezone.utc).isoformat()})
    print(json.dumps({'job_id':job_id,'packet_sha256':packet_sha,'packet':tool_packet},ensure_ascii=False))


def open_lease():
    for j in JOBS:verify(j)
    original=HOLD.read_bytes();h=json.loads(original)
    if not h['active']:raise ValueError('Expected active hold')
    p=BASE/'checks/hold-original.json';p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as s:s.write(original)
    for j in JOBS:h['allowed_trial_jobs'][j]={'preflight':'../sprite-pixel-lab/research/experiments/R011/preflight.json','preflight_sha256':sha(BASE/'preflight.json')}
    HOLD.write_text(json.dumps(h,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');put(BASE/'checks/lease.json',{'baseline_sha256':hashlib.sha256(original).hexdigest(),'leased_sha256':sha(HOLD),'jobs':JOBS});print('Four-job allowance opened; original hold remains active.')


def consume(job_id):
    job,_=verify(job_id);h=read(HOLD);expected={'preflight':'../sprite-pixel-lab/research/experiments/R011/preflight.json','preflight_sha256':sha(BASE/'preflight.json')}
    if sha(HOLD)!=read(BASE/'checks/lease.json')['leased_sha256']:raise ValueError('Leased hold changed before dispatch')
    if not h['active']or h['allowed_trial_jobs'].get(job_id)!=expected:raise ValueError('No exact active-hold allowance')
    for prior_id in JOBS[:JOBS.index(job_id)]:
        prior=BASE/'attempts'/prior_id
        if (prior/'tool-result.json').exists()and'error'in read(prior/'tool-result.json'):raise ValueError('Prior job failed; stop entire batch')
        if not (prior/'gui-result.json').exists()or not (prior/'raw.png').exists():raise ValueError('Prior job not successfully collected; stop dispatch')
        result=read(prior/'gui-result.json');actual=sha(prior/'raw.png')
        if result.get('job_id')!=prior_id or result.get('image_calls')!=1 or result.get('byte_identical_copy')is not True or result.get('raw_sha256')!=actual or result.get('source_sha256')!=actual:raise ValueError('Prior job raw/receipt mismatch; stop dispatch')
    if any((job/n).exists()for n in ['raw.png','tool-result.json','gui-result.json']):raise ValueError('Already attempted')
    put(job/'dispatch-claim.json',{'job_id':job_id,'claimed_at_utc':datetime.now(timezone.utc).isoformat(),'packet_sha256':sha(job/'tool-packet.json'),'wrapper_sha256':sha(job/'function-call-v2.js'),'preflight_sha256':sha(BASE/'preflight.json'),'one_use':True});print('One-use claim consumed. Execute exact wrapper once; never retry.')


def collect(job_id):
    job,packet=verify(job_id);claim=read(job/'dispatch-claim.json')
    for key,path in [('packet_sha256',job/'tool-packet.json'),('wrapper_sha256',job/'function-call-v2.js'),('preflight_sha256',BASE/'preflight.json')]:
        if claim[key]!=sha(path):raise ValueError('Claim mismatch')
    paths=list((Path.home()/'.codex/sessions').glob('**/*'+SESSION+'*'))
    if len(paths)!=1:raise ValueError('Ambiguous original-role transcript')
    result,call_id,chain=old.parse_chain((json.loads(l)for l in paths[0].open(encoding='utf-8')),(job/'function-call-v2.js').read_text(encoding='utf-8').strip(),job_id);put(job/'tool-result.json',result)
    if result.get('packet_sha256') != sha(job/'tool-packet.json'):raise ValueError('Actual file packet hash missing or mismatched')
    if 'error'in result:raise ValueError('Terminal tool error, stop batch: '+result['error'])
    sources=artifact_paths(result['output_hint'])
    if len(sources)!=1:raise ValueError('Ambiguous exact output artifact')
    source=Path(sources[0]).resolve()
    if not source.is_relative_to(Path.home()/'.codex/generated_images'/SESSION):raise ValueError('Wrong original-role artifact root')
    with (job/'raw.png').open('xb')as target,source.open('rb')as original:shutil.copyfileobj(original,target)
    if sha(source)!=sha(job/'raw.png'):raise ValueError('Raw copy differs')
    with Image.open(source)as im:dim=list(im.size);mode=im.mode;alpha=list(im.getchannel('A').getextrema())if'A'in im.getbands()else None
    put(job/'gui-result.json',{**result,'actual_tool_packet':packet,'original_session_id':SESSION,'wrapper_call_id':call_id,'same_cell_output_call_ids':chain,'source_path':str(source),'raw_path':str(job/'raw.png'),'raw_sha256':sha(job/'raw.png'),'source_sha256':sha(source),'byte_identical_copy':True,'dimensions':dim,'mode':mode,'alpha_extrema':alpha,'backing_image_model':'UNKNOWN','provider_image_call_id':'UNKNOWN'});print(json.dumps({'job':job_id,'elapsed_ms':result['image_tool_elapsed_ms'],'sha256':sha(job/'raw.png'),'dimensions':dim}))


def close():
    lease=read(BASE/'checks/lease.json');original=(BASE/'checks/hold-original.json').read_bytes()
    if sha(HOLD)!=lease['leased_sha256']or hashlib.sha256(original).hexdigest()!=lease['baseline_sha256']:raise ValueError('Hold changed: reconcile before restore')
    HOLD.write_bytes(original)
    if sha(HOLD)!=lease['baseline_sha256']:raise ValueError('Hold restore differs')
    put(BASE/'checks/close.json',{'restored_hold_sha256':sha(HOLD),'active':read(HOLD)['active'],'raw_count':sum((BASE/'attempts'/j/'raw.png').exists()for j in JOBS)});print('Original active hold restored byte-for-byte.')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','open','consume','collect','close','packet']);p.add_argument('--job',choices=JOBS);a=p.parse_args();{'prepare':prepare,'open':open_lease,'consume':lambda:consume(a.job),'collect':lambda:collect(a.job),'close':close,'packet':lambda:packet(a.job)}[a.command]()
