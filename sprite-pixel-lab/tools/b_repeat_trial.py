"""R008: two one-use built-in Luna repetitions, preserving active generation hold."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
from datetime import datetime,timezone
from PIL import Image
import reference_trial as old
from collect_reference_artifact import artifact_paths

ROOT=Path(__file__).resolve().parents[2];APP=ROOT/'sprite-pixel-lab';BASE=APP/'research/experiments/R008';HOLD=ROOT/'sprite-layer-lab/runtime/generation-hold.json';JOBS=['PIXEL-R008-B-REPEAT-01','PIXEL-R008-B-REPEAT-02'];SESSION=old.SESSION
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8')as s:s.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def textfile(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8')as s:s.write(v)


def prepare():
    if BASE.exists():raise ValueError('New trial destination only')
    source=APP/'research/experiments/R004/attempts/PIXEL-R004-PIXEL-B01';original=read(source/'tool-packet.json');reference=BASE/'inputs/identity.png';reference.parent.mkdir(parents=True);shutil.copyfile(original['referenced_image_paths'][0],reference)
    packet={**original,'referenced_image_paths':[str(reference)]}
    for job_id in JOBS:
        job=BASE/'attempts'/job_id;put(job/'tool-packet.json',packet);textfile(job/'prompt.txt',packet['prompt']+'\n');put(job/'inputs.json',{'references':[{'path':str(reference),'sha256':sha(reference),'role':'identity only, same bytes as original R004 B input'}],'output_path':str(job/'raw.png')})
        wrapper=(source/'function-call-v2.js').read_text(encoding='utf-8');literal=json.dumps(original,ensure_ascii=False)
        if literal not in wrapper:raise ValueError('Original wrapper packet literal changed')
        wrapper=wrapper.replace(literal,json.dumps(packet,ensure_ascii=False)).replace('PIXEL-R004-PIXEL-B01',job_id);textfile(job/'function-call.js',wrapper)
    put(BASE/'contract.json',{'id':'PIXEL-R008','date':'2026-12-15','status':'FROZEN_BEFORE_GENERATION','hypothesis':'Measure visible variation when repeating the accepted B request/tool path, then separate raw-art variation from fixed BOX processing.',
        'original_prompt_path':str(source/'prompt.txt'),'original_prompt_sha256':sha(source/'prompt.txt'),'original_B_raw_sha256':sha(source/'raw.png'),'accepted_baseline_decision':'sprite-pixel-lab/research/reviews/OWNER-20261215-02/decision.json',
        'fixed':['same original B prompt text','same identity ref bytes','same original Luna session and built-in tool path','front standing / right sword / empty left','accepted B P1 fixed palette / BOX / alpha>=128 / no dither / static whole fit to 128x128'],
        'variation':'Independent tool calls; seed is not exposed. Backing model/version UNKNOWN, so this is request-path repeatability, not proof of a frozen model.',
        'budget':{'total_image_calls':2,'per_job':1,'automatic_retry':0,'repair_calls':0},'jobs':JOBS,'session_id':SESSION,'requested_role_model':'gpt-6-luna','backing_image_model':'UNKNOWN','API_or_key_access':False,
        'checks':['exact prompt/ref hashes and per-call timing/provenance','raw full-body/front/handedness and identity','BOX derived transparency/edge/canvas/palette check','AI review separate from owner acceptance'],
        'stops':['hash/destination/hold mismatch: no call','one exclusive consume claim before each call; consumed never resent','tool/moderation error: stop batch, no prompt change or fallback','preserve failures, no local redraw repair','no direction/motion expansion until owner decides generation and workflow'],
        'owner_review':{'status':'NOT_REVIEWED','label':'新重產候選作者尚未驗收'}})
    files=sorted(p for p in BASE.rglob('*')if p.is_file())+[Path(__file__),Path(old.__file__),ROOT/'sprite-pixel-lab/tools/collect_reference_artifact.py',ROOT/'sprite-pixel-lab/research/reviews/OWNER-20261215-02/decision.json',APP/'research/experiments/R005/B/P1/palette.json']
    put(BASE/'candidate.json',{'status':'AWAITING_ORIGINAL_ASTRA','jobs':JOBS,'bound_files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}for p in files]});print(sha(BASE/'candidate.json'))


def verify(job_id):
    p=read(BASE/'preflight.json')
    if p['status']!='MODEL_TRIAL_ALLOWED'or p['candidate_sha256']!=sha(BASE/'candidate-v2.json')or p['jobs']!=JOBS:raise ValueError('Missing exact preflight')
    for row in read(BASE/'candidate-v2.json')['bound_files']:
        path=(ROOT/row['path']).resolve()
        if not path.is_relative_to(ROOT)or sha(path)!=row['sha256']:raise ValueError('Changed bound input')
    job=BASE/'attempts'/job_id;packet=read(job/'tool-packet.json');inputs=read(job/'inputs.json')
    if packet['transparent_background']is not True or packet['referenced_image_paths']!=[r['path']for r in inputs['references']]:raise ValueError('Changed packet')
    for row in inputs['references']:
        p=Path(row['path']).resolve()
        if not p.is_relative_to(BASE)or sha(p)!=row['sha256']:raise ValueError('Changed reference')
    if inputs['output_path']!=str(job/'raw.png'):raise ValueError('Wrong destination')
    return job,packet


def open_lease():
    for j in JOBS:verify(j)
    original=HOLD.read_bytes();h=json.loads(original)
    if not h['active']:raise ValueError('Expected active hold')
    p=BASE/'checks/hold-original.json';p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as s:s.write(original)
    for j in JOBS:h['allowed_trial_jobs'][j]={'preflight':'../sprite-pixel-lab/research/experiments/R008/preflight.json','preflight_sha256':sha(BASE/'preflight.json')}
    HOLD.write_text(json.dumps(h,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');put(BASE/'checks/lease.json',{'baseline_sha256':hashlib.sha256(original).hexdigest(),'leased_sha256':sha(HOLD),'jobs':JOBS});print('Two-job allowance opened; original hold remains active.')


def consume(job_id):
    job,_=verify(job_id);h=read(HOLD);expected={'preflight':'../sprite-pixel-lab/research/experiments/R008/preflight.json','preflight_sha256':sha(BASE/'preflight.json')}
    if sha(HOLD)!=read(BASE/'checks/lease.json')['leased_sha256']:raise ValueError('Leased hold changed before dispatch')
    if not h['active']or h['allowed_trial_jobs'].get(job_id)!=expected:raise ValueError('No exact active-hold allowance')
    for prior_id in JOBS[:JOBS.index(job_id)]:
        prior=BASE/'attempts'/prior_id
        if (prior/'tool-result.json').exists()and'error'in read(prior/'tool-result.json'):raise ValueError('Prior job failed; stop entire batch')
        if not (prior/'gui-result.json').exists()or not (prior/'raw.png').exists():raise ValueError('Prior job not successfully collected; stop dispatch')
        result=read(prior/'gui-result.json');actual=sha(prior/'raw.png')
        if result.get('job_id')!=prior_id or result.get('image_calls')!=1 or result.get('byte_identical_copy')is not True or result.get('raw_sha256')!=actual or result.get('source_sha256')!=actual:raise ValueError('Prior job raw/receipt mismatch; stop dispatch')
    if any((job/n).exists()for n in ['raw.png','tool-result.json','gui-result.json']):raise ValueError('Already attempted')
    put(job/'dispatch-claim.json',{'job_id':job_id,'claimed_at_utc':datetime.now(timezone.utc).isoformat(),'packet_sha256':sha(job/'tool-packet.json'),'wrapper_sha256':sha(job/'function-call.js'),'preflight_sha256':sha(BASE/'preflight.json'),'one_use':True});print('One-use claim consumed. Execute exact wrapper once; never retry.')


def collect(job_id):
    job,packet=verify(job_id);claim=read(job/'dispatch-claim.json')
    for key,path in [('packet_sha256',job/'tool-packet.json'),('wrapper_sha256',job/'function-call.js'),('preflight_sha256',BASE/'preflight.json')]:
        if claim[key]!=sha(path):raise ValueError('Claim mismatch')
    paths=list((Path.home()/'.codex/sessions').glob('**/*'+SESSION+'*'))
    if len(paths)!=1:raise ValueError('Ambiguous original-role transcript')
    result,call_id,chain=old.parse_chain((json.loads(l)for l in paths[0].open(encoding='utf-8')),(job/'function-call.js').read_text(encoding='utf-8').strip(),job_id);put(job/'tool-result.json',result)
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
    p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','open','consume','collect','close']);p.add_argument('--job',choices=JOBS);a=p.parse_args();{'prepare':prepare,'open':open_lease,'consume':lambda:consume(a.job),'collect':lambda:collect(a.job),'close':close}[a.command]()
