"""R004 bounded Luna edit and no-model Comfy composition; append-only receipts."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import shutil
import sys
import time
import urllib.request
from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / 'sprite-comfyui-lab'
BASE = LAB / 'research/experiments/R004'
HOLD = ROOT / 'sprite-layer-lab/runtime/generation-hold.json'
SESSION = '01a1ec7e-b958-7c41-a61c-63f19eba1669'
JOBS = ['COMFY-R004-FACE-A03', 'COMFY-R004-FACE-B03']
SERVER = 'http://127.0.0.1:8188'
sys.path.insert(0, str(ROOT / 'sprite-pixel-lab/tools'))
import reference_trial as transcript
from collect_reference_artifact import artifact_paths
from luna_reference_continue import direct_packet

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_bytes())
def put(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2); f.write('\n')
def copy_new(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    with src.open('rb') as a, dst.open('xb') as b: shutil.copyfileobj(a, b)
    if sha(src) != sha(dst): raise ValueError('Copy mismatch')
def now(): return datetime.now(timezone.utc).isoformat()
def api(route, body=None):
    data = None if body is None else json.dumps(body, ensure_ascii=False, separators=(',', ':')).encode()
    request = urllib.request.Request(SERVER+route, data=data, headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(request, timeout=5) as r: return json.loads(r.read())

def freeze():
    paths = sorted(p for p in BASE.rglob('*') if p.is_file())
    paths += [Path(__file__), LAB/'tools/prepare_face_trial.py', LAB/'tests/test_face_trial.py', LAB/'tests/test_face_trial_guards.py', LAB/'tests/test_face_trial_v3.py', LAB/'tools/prepare_face_recovery.py', LAB/'tools/face_source_reader_v2.py', LAB/'tools/prepare_face_execution_recovery.py', LAB/'tools/prepare_face_readonly_recovery.py',
              ROOT/'sprite-pixel-lab/tools/reference_trial.py',
              ROOT/'sprite-pixel-lab/tools/collect_reference_artifact.py',
              ROOT/'sprite-pixel-lab/tools/luna_reference_continue.py']
    put(BASE/'candidate-v5.json', {'status':'AWAITING_ORIGINAL_ASTRA', 'jobs':JOBS,
        'bound_files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in paths]})
    print(sha(BASE/'candidate-v5.json'))

def verify():
    proof = read(BASE/'preflight-v5.json')
    candidate_bytes=(BASE/'candidate-v5.json').read_bytes()
    if proof['status'] != 'APPROVED_BOUNDED_TRIAL' or proof['jobs'] != JOBS or proof['candidate_sha256'] != hashlib.sha256(candidate_bytes).hexdigest():
        raise ValueError('Original Astra preflight missing/mismatch')
    frozen={}
    for row in json.loads(candidate_bytes)['bound_files']:
        p = (ROOT/row['path']).resolve()
        if not p.is_relative_to(ROOT):raise ValueError('Bound path outside root')
        raw=p.read_bytes()
        if hashlib.sha256(raw).hexdigest() != row['sha256']: raise ValueError('Bound file changed '+str(p))
        frozen[p]=raw
    for name, row in json.loads(frozen[BASE/'runtime-inputs-v3.json']).items():
        if sha(LAB/'runtime/ComfyUI/input'/name) != row['sha256']: raise ValueError('Runtime fixture changed')
    for job_id in JOBS:
        job=BASE/'attempts'/job_id; packet=json.loads(frozen[job/'tool-packet.json']); inputs=json.loads(frozen[job/'inputs.json'])
        if packet.get('transparent_background') is not False or direct_packet(frozen[job/'direct-call.js'].decode('utf-8')) != packet:
            raise ValueError('Direct packet/opaque mismatch')
        if packet['referenced_image_paths'] != [r['path'] for r in inputs['references']] or inputs['output_path'] != str(job/'raw.png'):
            raise ValueError('Reference/output destination mismatch')
        for row in inputs['references']:
            p=Path(row['path']).resolve()
            if not p.is_relative_to(BASE/'inputs') or sha(p) != row['sha256']: raise ValueError('Reference hash mismatch')
    return frozen

def graph(name):
    frozen=verify()
    dest=BASE/'comfy-v3'/name
    if (dest/'started.json').exists(): raise ValueError('No graph retry')
    graph=json.loads(frozen[dest/'api.json']); ui=json.loads(frozen[dest/'ui.json'])
    allowed=set(json.loads(frozen[BASE/'contract.json'])['local_graph_allowlist'])
    if any(n['class_type'] not in allowed for n in graph.values()): raise ValueError('Model/custom node forbidden')
    source=LAB/'runtime/ComfyUI/input'/graph['2']['inputs']['image']
    mask=LAB/'runtime/ComfyUI/input'/graph['3']['inputs']['image']
    with Image.open(source) as s, Image.open(mask) as m:
        if s.size != m.size: raise ValueError('Source/mask dimensions differ')
    if graph['5']['inputs']['resize_source'] is not False: raise ValueError('Unexpected source resizing')
    if name.startswith('COMPOSITE'):
        group=name[-1]; mapping=read(BASE/'mapped'/group/'mapping.json')
        if mapping['status']!='MAPPED_OPAQUE_SUPPORT' or sha(source)!=mapping['mapped_sha256']:
            raise ValueError('Mapped runtime candidate mismatch')
    queue=api('/queue'); stats=api('/system_stats')
    if queue['queue_running'] or queue['queue_pending']: raise ValueError('Existing queue work')
    if stats['system']['comfyui_version']!='0.49.0' or [d['type'] for d in stats['devices']]!=['cpu']:
        raise ValueError('Live version/backend changed')
    prompt_id=json.loads(frozen[BASE/'comfy-v3/planned-ids.json'])[name]
    payload={'prompt':graph,'prompt_id':prompt_id,'client_id':prompt_id,'extra_data':{'extra_pnginfo':{'workflow':ui}}}
    raw=json.dumps(payload,ensure_ascii=False,separators=(',',':')).encode()
    with (dest/'request.json').open('xb') as f:f.write(raw)
    put(dest/'started.json', {'at_utc':now(),'prompt_id':prompt_id,'request_sha256':hashlib.sha256(raw).hexdigest(),'retry':False})
    start=time.perf_counter(); attempted=False; saved=False
    try:
        attempted=True
        req=urllib.request.Request(SERVER+'/prompt',data=raw,headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=5) as response: accepted=json.loads(response.read())
        put(dest/'submission.json',accepted)
        if accepted.get('prompt_id')!=prompt_id: raise ValueError('Submission ID mismatch')
        while time.perf_counter()-start < 30:
            history=api('/history/'+prompt_id)
            if prompt_id in history: break
            time.sleep(.1)
        else: raise TimeoutError('Composition graph wall budget30s')
        put(dest/'history.json',history)
        entry=history[prompt_id]
        if entry['status']['status_str']!='success': raise ValueError('Graph execution failure')
        images=entry['outputs']['6']['images']
        if len(images)!=1 or images[0]['type']!='output':raise ValueError('Expected one saved output')
        row=images[0]; directory=(LAB/'runtime/ComfyUI/output').resolve()
        artifact=(directory/row.get('subfolder','')/row['filename']).resolve()
        prefix=graph['6']['inputs']['filename_prefix']
        if not artifact.is_relative_to(directory) or not artifact.name.startswith(prefix):raise ValueError('Artifact escaped namespace')
        copy_new(artifact,dest/'result.png'); saved=True
        with Image.open(dest/'result.png') as im:
            im.load()
            if im.format!='PNG' or im.size!=(512,512) or im.mode not in ('RGB','RGBA'):
                raise ValueError('Unexpected composition image')
            if im.mode=='RGBA' and im.getchannel('A').getextrema()!=(255,255):raise ValueError('Unexpected output alpha')
        messages={kind:data.get('timestamp') for kind,data in entry['status'].get('messages',[]) if isinstance(data,dict)}
        duration=(messages['execution_success']-messages['execution_start'])/1000 if all(isinstance(messages.get(k),(int,float)) for k in ('execution_start','execution_success')) else 'UNKNOWN'
        result={'status':'COMPLETED','prompt_id':prompt_id,'artifact_path':str(artifact),'sha256':sha(dest/'result.png'),
            'model_calls':0,'graph_submission_attempts':1,'history_execution_seconds':duration,
            'submit_to_saved_readback_seconds':time.perf_counter()-start,'request_sha256':sha(dest/'request.json')}
    except Exception as error:
        cleanup=[]
        if attempted:
            for route,body in [('/interrupt',{'prompt_id':prompt_id}),('/queue',{'delete':[prompt_id]})]:
                try:api(route,body)
                except Exception as extra:cleanup.append(repr(extra))
        put(dest/'failure.json',{'error':repr(error),'cleanup_errors':cleanup,'attempted':attempted,'image_saved':saved})
        raise
    put(dest/'result.json',result);print(name,result['status'])

def pixels(p):
    with Image.open(p) as im:return np.array(im.convert('RGB'))
def calibration():
    for name in ['CAL-IDENTITY-A','CAL-IDENTITY-B','CAL-COLOR-A','CAL-COLOR-B']:graph(name)
    original=pixels(BASE/'inputs/full.png'); expected=pixels(BASE/'inputs/expected-color.png')
    checks={}
    for kind,target in [('IDENTITY',original),('COLOR',expected)]:
        for group in 'AB':checks[kind+'-'+group]=bool(np.array_equal(pixels(BASE/'comfy-v3'/('CAL-'+kind+'-'+group)/'result.png'),target))
    support=int(np.any(expected!=original,axis=2).sum())
    checks['nonzero_expected_support']=support>0
    checks['A_B_diagnostic_equal']=bool(np.array_equal(pixels(BASE/'comfy/CAL-COLOR-A/result.png'),pixels(BASE/'comfy/CAL-COLOR-B/result.png')))
    put(BASE/'checks/calibration-v3.json',{'status':'PASS' if all(checks.values()) else 'FAIL','checks':checks,'diagnostic_changed_pixels':support,'model_calls':0})
    if not all(checks.values()):raise ValueError('Calibration failed; no Luna release')

def open_lease():
    verify()
    if any((BASE/'checks'/n).exists() for n in ['lease-intent-A05.json','lease-A05.json','close-A05.json']):
        raise ValueError('One-shot lease already initialized or closed; cannot reopen')
    if read(BASE/'checks/calibration-v3.json')['status']!='PASS':raise ValueError('Calibration required')
    raw=HOLD.read_bytes()
    if raw!=(BASE/'inputs/generation-hold-original.json.snapshot').read_bytes():raise ValueError('Original hold changed')
    hold=json.loads(raw)
    if not hold['active']:raise ValueError('Expected active hold')
    for job in JOBS:hold['allowed_trial_jobs'][job]={'preflight':'../sprite-comfyui-lab/research/experiments/R004/preflight-v5.json','preflight_sha256':sha(BASE/'preflight-v5.json')}
    leased=(json.dumps(hold,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    intent={'baseline_sha256':hashlib.sha256(raw).hexdigest(),'leased_sha256':hashlib.sha256(leased).hexdigest(),'jobs':JOBS,'at_utc':now()}
    put(BASE/'checks/lease-intent-A05.json',intent)
    put(BASE/'checks/lease-A05.json',intent)
    if HOLD.read_bytes()!=raw:raise ValueError('Hold changed after intent; no write')
    HOLD.write_bytes(leased)
    print('Bounded two-job allowance; original hold remains active')

def claim(job_id):
    verify();job=BASE/'attempts'/job_id
    if sha(HOLD)!=read(BASE/'checks/lease-A05.json')['leased_sha256']:raise ValueError('Lease changed')
    if any((job/n).exists() for n in ['dispatch-claim.json','raw.png','gui-result.json']):raise ValueError('Already claimed')
    for prev in JOBS[:JOBS.index(job_id)]:
        r=read(BASE/'attempts'/prev/'gui-result.json')
        if r['image_calls']!=1 or not r['byte_identical_copy'] or sha(BASE/'attempts'/prev/'raw.png')!=r['raw_sha256']:raise ValueError('Prior collection required')
    sessions=list((Path.home()/'.codex/sessions').glob('**/*'+SESSION+'*'))
    if len(sessions)!=1:raise ValueError('Original Luna session ambiguous')
    data=sessions[0].read_bytes()
    if not data.endswith(b'\n'):raise ValueError('Incomplete transcript event')
    put(job/'dispatch-claim.json',{'job_id':job_id,'at_utc':now(),'packet_sha256':sha(job/'tool-packet.json'),
        'direct_script_sha256':sha(job/'direct-call.js'),'preflight_sha256':sha(BASE/'preflight-v5.json'),
        'transcript_cursor_bytes':len(data),'transcript_prefix_sha256':hashlib.sha256(data).hexdigest()})
    put(job/'source-export.json',{'job_id':job_id,'at_utc':now(),'source_sha256':sha(job/'direct-call.js'),'dispatch_claim_sha256':sha(job/'dispatch-claim.json'),'exclusive_export':True,'writer':'root; Luna reader performs no writes'})
    print('Claimed one call',job_id)

def collect(job_id):
    frozen=verify(); job=BASE/'attempts'/job_id; claim=read(job/'dispatch-claim.json'); packet=json.loads(frozen[job/'tool-packet.json'])
    if claim['packet_sha256']!=sha(job/'tool-packet.json') or claim['direct_script_sha256']!=sha(job/'direct-call.js'):raise ValueError('Dispatch changed')
    sessions=list((Path.home()/'.codex/sessions').glob('**/*'+SESSION+'*'))
    if len(sessions)!=1:raise ValueError('Ambiguous Luna transcript')
    data=sessions[0].read_bytes();cursor=claim['transcript_cursor_bytes']
    if hashlib.sha256(data[:cursor]).hexdigest()!=claim['transcript_prefix_sha256']:raise ValueError('Transcript prefix changed')
    rows=[json.loads(x) for x in data[cursor:].decode('utf-8').splitlines()]
    turns={r['payload']['turn_id'] for r in rows if r.get('type')=='turn_context' and r['payload'].get('turn_id')}
    if len(turns)!=1:raise ValueError('Extra or concurrent original Luna turn')
    turn=next(iter(turns))
    completions=[r for r in rows if r.get('type')=='event_msg' and r['payload'].get('type')=='task_complete' and r['payload'].get('turn_id')==turn]
    if len(completions)!=1:raise ValueError('Dispatched original Luna turn not fully completed')
    events=[r['payload']['item'] for r in rows if r.get('type')=='event_msg' and r['payload'].get('type')=='item_completed' and r['payload'].get('turn_id')==turn and r['payload'].get('item',{}).get('kind')=='image_gen.generation']
    if len(events)!=1 or events[0].get('status')!='completed':raise ValueError('Expected exactly one completed actual image event')
    event=events[0]; refs=json.loads(frozen[job/'inputs.json'])['references']
    if event['revisedPrompt']!=packet['prompt'] or event.get('transparentBackground','UNKNOWN') is not False:
        raise ValueError('Host prompt/alpha mismatch')
    if [(Path(x['path']).resolve(),x['sha256']) for x in event['inputImages']]!=[(Path(x['path']).resolve(),x['sha256']) for x in refs]:raise ValueError('Host inputs changed')
    matches=[]
    for r in rows:
        call=r.get('payload',{})
        if r.get('type')!='response_item' or call.get('type')!='custom_tool_call':continue
        try:result,cid,chain=transcript.parse_chain(rows,call['input'].strip(),job_id)
        except ValueError:continue
        if result.get('image_calls')==1 and 'output_hint' in result:matches.append((call,result,cid,chain))
    if len(matches)!=1:raise ValueError('No unique same-cell terminal image result')
    call,result,cid,chain=matches[0];expected=frozen[job/'loader-call.js'].decode('utf-8').strip()
    same_inline=call['input'].strip()==expected
    if not same_inline:raise ValueError('Only exact frozen loader source accepted')
    expected_command='python -X utf8 sprite-comfyui-lab/tools/face_source_reader_v2.py --job '+job_id
    exports=[]
    for row in rows:
        item=row.get('payload',{}).get('item',{})
        if row.get('type')!='event_msg' or row['payload'].get('turn_id')!=turn or item.get('type')!='CommandExecution' or item.get('exit_code')!=0:continue
        command=item.get('command',[])
        if not isinstance(command,list) or command[-1]!=expected_command:continue
        try:bundle=json.loads(item.get('aggregated_output',''))
        except ValueError:continue
        if bundle.get('job_id')==job_id and bundle.get('sha256')==hashlib.sha256(frozen[job/'direct-call.js']).hexdigest() and bundle.get('source')==frozen[job/'direct-call.js'].decode('utf-8'):exports.append(bundle)
    if len(exports)!=1:raise ValueError('No unique exact source-reader dataflow')
    sources=artifact_paths(result['output_hint'])
    if len(sources)!=1:raise ValueError('Ambiguous artifact hint')
    source=Path(sources[0]).resolve()
    if not source.is_relative_to(Path.home()/'.codex/generated_images'/SESSION) or source!=Path(event['savedPath']).resolve():raise ValueError('Artifact provenance mismatch')
    put(job/'tool-result.json',result)
    (job/'actual-call.js.snapshot').write_text(call['input']+'\n',encoding='utf-8')
    put(job/'host-generation-event.json',{k:v for k,v in event.items() if k!='result'})
    copy_new(source,job/'raw.png')
    with Image.open(source) as im:
        im.load();size=list(im.size);mode=im.mode;alpha=list(im.getchannel('A').getextrema()) if 'A' in im.getbands() else None
        if im.format!='PNG':raise ValueError('Non-PNG raw retained; stop')
    put(job/'gui-result.json',{**result,'actual_tool_packet':packet,'raw_sha256':sha(job/'raw.png'),'source_sha256':sha(source),
        'source_path':str(source),'byte_identical_copy':True,'dimensions':size,'mode':mode,'alpha_extrema':alpha,
        'actual_Luna_turn_id':turn,'wrapper_call_id':cid,'same_cell_output_call_ids':chain,'actual_image_events_in_dispatched_turn':1,
        'host_transparent_background':event.get('transparentBackground','UNKNOWN'),'source_execution_form':'exact frozen loader + exact single reader command and hash-bound source bytes',
        'backing_image_model':'UNKNOWN','provider_image_call_id':'UNKNOWN'})
    print(json.dumps({'job':job_id,'elapsed_ms':result['image_tool_elapsed_ms'],'size':size,'sha256':sha(job/'raw.png')}))

def close():
    if (BASE/'checks/close-A05.json').exists():raise ValueError('Already closed; no write')
    lease=read(BASE/'checks/lease-A05.json');raw=(BASE/'inputs/generation-hold-original.json.snapshot').read_bytes()
    if sha(HOLD) not in [lease['leased_sha256'],lease['baseline_sha256']] or hashlib.sha256(raw).hexdigest()!=lease['baseline_sha256']:raise ValueError('Hold changed; no blind restore')
    if sha(HOLD)==lease['leased_sha256']:HOLD.write_bytes(raw)
    put(BASE/'checks/close-A05.json',{'at_utc':now(),'restored_hold_sha256':sha(HOLD),'active':read(HOLD)['active']})
    print('Original active hold restored byte-for-byte')

def mapped(group):
    verify();job=BASE/'attempts'/JOBS['AB'.index(group)];raw=job/'raw.png';receipt=read(job/'gui-result.json')
    if sha(raw)!=receipt['raw_sha256']:raise ValueError('Raw changed')
    target=512 if group=='A' else 128;dest=BASE/'mapped'/group;dest.mkdir(parents=True,exist_ok=True)
    with Image.open(raw) as im:
        im.load()
        if im.width!=im.height or im.width<128:
            put(dest/'mapping.json',{'status':'FAILED_NATIVE_GEOMETRY','dimensions':list(im.size),'raw_sha256':sha(raw)});return
        out=im.convert('RGBA').resize((target,target),Image.Resampling.LANCZOS)
    mask=np.array(Image.open(BASE/'inputs'/('mask-full.png' if group=='A' else 'mask-head.png')))>0
    opaque=bool(np.all(np.array(out)[:,:,3][mask]==255))
    with (dest/'candidate.png').open('xb') as f:out.save(f,format='PNG')
    put(dest/'mapping.json',{'status':'MAPPED_OPAQUE_SUPPORT' if opaque else 'FAILED_ALPHA_SUPPORT','raw_sha256':sha(raw),
        'mapped_sha256':sha(dest/'candidate.png'),'target_size':[target,target],'method':'Fixed entire canvas LANCZOS; no content alignment',
        'opaque_editable_support':opaque,'origin':[0,0] if group=='A' else [184,8]})
    if opaque:copy_new(dest/'candidate.png',LAB/'runtime/ComfyUI/input'/('R004-candidate-'+group+'.png'))

def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=['freeze','verify','calibrate','open','claim','collect','close','map','compose']);p.add_argument('--job',choices=JOBS);p.add_argument('--group',choices=['A','B']);a=p.parse_args()
    if a.command in ['claim','collect'] and not a.job:p.error('--job required')
    if a.command in ['map','compose'] and not a.group:p.error('--group required')
    {'freeze':freeze,'verify':verify,'calibrate':calibration,'open':open_lease,'claim':lambda:claim(a.job),
        'collect':lambda:collect(a.job),'close':close,'map':lambda:mapped(a.group),'compose':lambda:graph('COMPOSITE-'+a.group)}[a.command]()
if __name__=='__main__':main()
