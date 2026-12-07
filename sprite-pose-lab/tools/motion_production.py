"""Prepare and execute bounded jobs in the original Luna session.

The CLI resumes an existing role; image generation itself uses the built-in
tool. Root owns hash validation, active-hold leases and exact artifact custody.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime, timezone
import argparse
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from PIL import Image

APP=relocate(Path(__file__)).resolve().parents[1]
ROOT=APP.parent
PRODUCTION=relocate(APP/'evidence/production/MOTION-002-20261203')
SESSION='01a1ec7e-b958-7c41-a61c-63f19eba1669'
HOLD=ROOT/'sprite-layer-lab/runtime/generation-hold.json'
sha=lambda p:hashlib.sha256(relocate(Path(p)).read_bytes()).hexdigest()
read=lambda p:json.loads(relocate(Path(p)).read_text(encoding='utf-8-sig'))


def put(path,value):
    path=relocate(Path(path));path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8')as stream:
        stream.write(value if isinstance(value,str)else json.dumps(value,ensure_ascii=False,indent=2)+'\n')


def prepare(round_id,actions,directions):
    base=relocate(APP/'evidence/experiments'/round_id)
    if base.exists()and any(p.name!='history'for p in base.iterdir()):raise ValueError('Preserve existing round')
    base.mkdir(parents=True,exist_ok=True)
    catalog=read(PRODUCTION/'motion-catalog.json');old=read(APP/'viewer/catalog.json')
    copied={}
    for name,path in [('identity.png',relocate(APP/'evidence/experiments/R011/inputs/identity.png')),
                      ('motion-catalog.json',PRODUCTION/'motion-catalog.json'),('envelope.json',PRODUCTION/'envelope.json'),
                      ('builder.py',APP/'tools/build_motion_guides_v2.py'),('producer.py',relocate(Path(__file__))),
                      ('exporter.py',APP/'tools/export_action_atlas.py')]:
        dest=base/'inputs'/name;dest.parent.mkdir(exist_ok=True);dest.write_bytes(path.read_bytes());copied[str(lab_relative(dest, base))]={'source':str(path),'sha256':sha(path)}
    for direction in directions:
        version='ATLAS-W-P011'if direction=='W'else'ATLAS-V002'
        seq=next(s for s in old['sequences']if s['id']==version)
        frame=seq['directions'][direction]['frames'][0]
        path=relocate(APP/'viewer'/frame['raw']).resolve();dest=base/'inputs'/f'{direction}-appearance-only.png';dest.write_bytes(path.read_bytes())
        copied[str(lab_relative(dest, base))]={'source':str(path),'sha256':sha(path),'role':'Facing/costume rendering only, not target pose or accepted anatomy'}
    jobs=[]
    views={'N':'strict BACK view, no front face', 'NE':'BACK three-quarter, screen-right and away',
           'E':'strict SIDE profile facing screen-right','SE':'FRONT three-quarter facing screen-right',
           'S':'FRONT view toward camera, respect sword foreshortening','SW':'FRONT three-quarter facing screen-left',
           'W':'strict SIDE profile facing screen-left; nearer LEFT arm is EMPTY and far RIGHT grip may be hidden',
           'NW':'BACK three-quarter facing screen-left and away; near LEFT arm is empty, far RIGHT sword can be partly hidden'}
    intent={
      'atk02':'A connected SECOND sword practice swing: from low follow-through, redirect and perform a reverse horizontal sweep. Keep the lead-foot support through the sequence. Do not reset to idle between swings.',
      'atk03':'A connected THIRD finishing sword practice swing: carry the preceding reverse sweep into an overhead windup, a decisive downward swing and a smooth recovery to neutral.',
      'idle':'A clearly VISIBLE BREATHING idle, not three static copies. Cell1 exhaled/lower chest, cell2 intermediate, cell3 inhalation peak with chest/back and coat expanding and shoulders rising subtly. Both boots stay planted at identical coordinates. Do not translate the whole person or merely bob the head. Right sword hangs naturally without wagging.',
      'move':'One complete in-place RUN cycle with alternating anatomical left/right support and lifted swing foot, opposite arm rhythm. Cell1 left contact, cell5 right contact. Limb motion must read as running, not eight standing variations. No baked world travel.',
      'dash':'One short forward DASH: crouch/load, push off with forward lean, extend in the burst, brake on lead foot, recover. Distinct from faster running. Keep camera/root registration; no motion trails.',
      'cast':'A left-hand CASTING gesture: prepare, raise empty left palm, gather, extend/release, retract, recover. Anatomical RIGHT always retains the sword; LEFT remains empty. No magic, particles or glow: those are separate assets.',
      'hurt':'A non-graphic hit RECOIL and recovery: initial reaction, maximum backward recoil with bent knees, rebound, return to stance. No wounds, blood, impact marks or other characters. Keep the anatomical RIGHT sword grip.'}
    for action in actions:
        motion=catalog['actions'][action];n=motion['source_cells']
        for i in range(n):
            src=PRODUCTION/f'world/{action}/F{i+1:02}.json';dst=base/f'inputs/world/{action}/F{i+1:02}.json'
            if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(src.read_bytes())
        for direction in directions:
            guide=base/f'guides/{action}/{direction}/volume-atlas.png';guide.parent.mkdir(parents=True)
            source=PRODUCTION/f'guides/{action}/{direction}/volume-atlas.png';guide.write_bytes(source.read_bytes())
            line=guide.with_name('line-atlas.png');line.write_bytes(source.with_name('line-atlas.png').read_bytes())
            job_id=f'POSE-{round_id}-{action.upper()}-{direction}-A01';job=base/'attempts'/job_id;job.mkdir(parents=True)
            refs=[base/'inputs/identity.png',guide,base/'inputs'/f'{direction}-appearance-only.png']
            phases='\n'.join(f'CELL{i+1}: {label}.'for i,label in enumerate(motion['phases']))
            prompt=f'''Create ONE transparent 1254x1254 RGBA 2D character animation sprite sheet, an EXACT 3-column by 3-row grid of418x418 cells. Occupy ONLY cells1..{n} in reading order. Cells{n+1}..9 must be entirely transparent. ONE same character per occupied cell. No text, labels, borders, panels, grid lines, floor or cast shadow.
IDENTITY: silver-white short layered hair, navy fitted SHORT coat with pale-gray edging, silver-gray shoulder plates and forearm bracers, brown belt, dark trousers and rounded leather boots. Clean dark outlines, complete color fills and two-step cel shading. Same face, proportions, armor, boot design, blade length and lighting in every cell. No gold buttons or red blade. No 3D blocks in final art.
REFERENCE ROLES: Reference1 gives character identity and 2D rendering only, not its pose or facing. Reference2 is the EXACT new action, camera, fixed cell layout and absolute placement from depth-tested3D. Reference3 supplies target-view costume/facing context ONLY, not poses. Follow reference2 for EVERY phase, empty cells and body placement; do not copy previous poses from references1/3. Do not enlarge the figures to fill the cells, recenter, mirror, crop or zoom individual figures.
CAMERA: orthographic pitch30; {direction} yaw{catalog['directions'][direction]}: {views[direction]}. Body twist varies by phase while retaining this camera. Do not infer facing from screen positions alone.
Anatomical RIGHT holds ONE straight silver sword; anatomical LEFT is empty. Continuous shoulders/elbows/forearms/hands, neutral plausible wrists, natural finger grip. Preserve the COMPLETE limb and sword lengths in3D, with real perspective/occlusion. Keeping the weapon INSIDE its cell does NOT require exposing hidden hand, handle or blade. Never transfer a hidden far weapon to the near empty sleeve just to show it. Do not draw through torso or show x-ray limbs. The far grip may remain unobservable. Full body and visible sword fragments stay inside each own cell.
ACTION {action}: {intent[action]}
{phases}
All remaining cells EMPTY. Adjacent figures must depict consecutive phases of ONE movement; preserve the same head/torso/boot scale and shared root/pivot. No effects, slash trails, aura, afterimages, baked guide colors or 3D scaffold. Exactly ONE raw sheet, no alternates or cleaned copies.'''
            packet={'prompt':prompt,'transparent_background':True,'referenced_image_paths':[str(relocate(p).resolve())for p in refs]}
            put(job/'prompt.txt',prompt+'\n');put(job/'tool-packet.json',packet)
            put(job/'inputs.json',{'job_id':job_id,'round':round_id,'action':action,'direction':direction,
                'references':[{'path':str(relocate(p).resolve()),'sha256':sha(p)}for p in refs],'output_path':str(relocate(job/'raw.png').resolve()),
                'source_cells':n,'timing_ms':motion['times'],'selected_sources':motion['selected_sources'],'loop':motion['loop']})
            wrapper='// @exec: {"yield_time_ms": 120000, "max_output_tokens": 1000}\nconst packet='+json.dumps(packet,ensure_ascii=False)+';\nconst result=await tools.image_gen__imagegen(packet);\ntext({job_id:'+json.dumps(job_id)+',output_hint:result.output_hint??null,result_keys:Object.keys(result)});\ngeneratedImage(result);\n'
            put(job/'function-call.js',wrapper);jobs.append(job_id)
    put(base/'inputs/source-index.json',copied)
    put(base/'contract.json',{'id':f'POSE-{round_id}-MOTION-CONTRACT','status':'BOUNDED_PRODUCTION_TRIAL','actions':actions,'directions':directions,'jobs':jobs,
        'budget':{'total_image_calls':len(jobs),'per_job':1,'automatic_retry':0,'repair_calls':0},
        'checks':['RGBA/native grid correspondence and blank cells','fixed canvas/pivot and all3D envelopes','light/dark/teal visible-background/baked-matte/separator-line/edge-halo per native cell','right sword/empty left and phase/facing','full action and chain contacts without per-frame registration'],
        'stops':['moderation or tool failure: stop job with no retry','confirmed hand transfer/facing flip/connected grid overflow or broken joint: stop expansion of that action batch and diagnose','natural hidden details UNKNOWN, never expose by moving arm','no source artifact or mismatched hashes: no export'],
        'method_limit':'One sheet per direction is one model sample, not independent frame trials. New art author not yet reviewed. Prior R012 backup was never created; this is a new named motion production scope.',
        'source_production':str(PRODUCTION),'requested_role_model':'gpt-6-luna','original_session':SESSION,'backing_image_model':'UNKNOWN'})
    put(base/'WORKFLOW.md',f'# {round_id} 真正動作產製\n\n文件ID：POSE-{round_id}-WORKFLOW｜版本1.0｜2026-12-03｜狀態 PREPARED／人物尚未生成｜維護 root｜審查 原Astra｜美術接受 使用者。\n\nS01：依作者「製作完成」執行{actions}、{directions}，共{len(jobs)}個有界工作。每方向完整一張3×3圖集，原生來源格數及曝光分列。\n\nS02：同一套保留世界比例／左右鞋掌與深度渲染重定向到新姿勢。所有相位八向包絡程式通過，完整網格／關節、色塊、線稿和深度可追溯。骨架正確不算成圖正確。\n\nS03：固定角色身份、目標相位與視角上下文三ref；字面prompt、wrapper及來源hash保存。下一步原Astra核精確preflight，root保留active hold只開當批1–2call。人物尚未生成，不將準備當完成。\n')
    files=sorted(p for p in base.rglob('*')if p.is_file()and 'history'not in p.relative_to(base).parts and p.name!='WORKFLOW.md')
    put(base/'contracts/candidate-v1.json',{'status':'AWAITING_ORIGINAL_ASTRA','budget':read(base/'contract.json')['budget'],'jobs':jobs,
         'bound_files':[{'path':lab_relative(p, ROOT).as_posix(),'sha256':sha(p)}for p in files]})
    print(json.dumps({'round':round_id,'jobs':jobs,'candidate_sha256':sha(base/'contracts/candidate-v1.json'),'bound_files':len(files)}))


def validate(base,job_id,proposed_hold=None):
    base=relocate(Path(base)).resolve();proof=base/'contracts/preflight-v1.json';p=read(proof)
    if p['status']!='MODEL_TRIAL_ALLOWED' or job_id not in p['jobs']:raise ValueError('Unreviewed job')
    if p['budget']!={'total_image_calls':len(p['jobs']),'per_job':1,'automatic_retry':0,'repair_calls':0}:raise ValueError('Invalid budget')
    for row in p['bound_files']:
        f=relocate(ROOT/row['path']).resolve()
        if not lab_contains(f, base)or sha(f)!=row['sha256']:raise ValueError('Bound file changed: '+row['path'])
    hold=read(HOLD)if proposed_hold is None else proposed_hold;expected={'preflight':'../sprite-pose-lab/'+lab_relative(proof, APP).as_posix(),'preflight_sha256':sha(proof)}
    if not hold['active']or hold['allowed_trial_jobs'].get(job_id)!=expected:raise ValueError('No exact active-hold allowance')
    job=base/'attempts'/job_id
    if not lab_contains(job, base)or any((job/n).exists()for n in ['call-start.json','raw.png','gui-result.json','error.json']):raise ValueError('Job already claimed or escaped')
    packet=read(job/'tool-packet.json');inputs=read(job/'inputs.json')
    if len(packet['referenced_image_paths'])!=3 or packet['transparent_background']is not True:raise ValueError('Unexpected packet')
    if packet['referenced_image_paths']!=[r['path']for r in inputs['references']]:raise ValueError('Changed ref order')
    for r in inputs['references']:
        # Read-only historical relocation must never validate a different locator
        # than the literal file that will be submitted to the image tool.
        from pathlib import Path as LiteralPath
        literal=LiteralPath(r['path'])
        if not literal.is_absolute()or not literal.is_file():raise ValueError('Submitted literal reference is missing')
        f=relocate(Path(r['path'])).resolve()
        if literal.resolve()!=f:raise ValueError('Submitted reference is a legacy locator')
        if not lab_contains(f, base)or sha(f)!=r['sha256']:raise ValueError('Changed ref hash')
    if inputs['output_path']!=str(job/'raw.png')or (job/'prompt.txt').read_text(encoding='utf-8').rstrip('\n')!=packet['prompt']:raise ValueError('Prompt/destination mismatch')
    return job,packet


def hints(v):
    if isinstance(v,dict):
        if v.get('type')in ['input_image','image']:return
        if isinstance(v.get('output_hint'),str):yield v['output_hint']
        for k,c in v.items():
            if k not in ['output_hint','data','image_url']:yield from hints(c)
    elif isinstance(v,list):
        for c in v:yield from hints(c)
    elif isinstance(v,str):
        try:c=json.loads(v)
        except (ValueError,TypeError):return
        if isinstance(c,(dict,list)):yield from hints(c)


def collect(job,last):
    packet=read(job/'tool-packet.json');result=read(last);started=read(job/'call-start.json')['recorded_at_utc']
    transcript=next((Path.home()/'.codex/sessions').glob('**/*'+SESSION+'*'))
    calls=[];outputs={}
    for line in transcript.open(encoding='utf-8'):
        row=json.loads(line)
        if row.get('timestamp','')<started:continue
        p=row.get('payload',{})
        if row.get('type')=='response_item'and p.get('type')=='custom_tool_call'and 'tools.image_gen__imagegen('in p.get('input',''):
            code=p['input'];match=re.search(r'const\s+packet\s*=\s*',code)
            if not match:raise ValueError('Actual call packet not recorded')
            literal=re.sub(r'(?m)^(\s*)(prompt|transparent_background|referenced_image_paths)\s*:',r'\1"\2":',code[match.end():])
            actual,_=json.JSONDecoder().raw_decode(literal)
            if actual!=packet or code.count('tools.image_gen__imagegen(')!=1:raise ValueError('Actual tool packet changed')
            calls.append(p)
        if row.get('type')=='response_item'and p.get('type')=='custom_tool_call_output':outputs[p.get('call_id')]=p
    if len(calls)!=1:raise ValueError('Expected exactly one actual image call')
    call=calls[0];actual_hints=list(hints(outputs.get(call['call_id'],{})))
    sources=[]
    for hint in actual_hints:
        sources.extend(relocate(Path(p)).resolve()for p in re.findall(r'([A-Za-z]:\\[^:\r\n]*?\\exec-[0-9a-f-]{36}\.png)',hint))
    sources=list(dict.fromkeys(sources))
    if len(sources)!=1:raise ValueError('No unique full-path image artifact in exact matching tool output')
    source=sources[0]
    if not lab_contains(source, Path.home()/'.codex/generated_images'/SESSION)or not source.is_file():raise ValueError('Artifact outside original role output root')
    if (job/'raw.png').exists():raise ValueError('Never replace raw')
    shutil.copyfile(source,job/'raw.png')
    if source.read_bytes()!=(job/'raw.png').read_bytes():raise ValueError('Raw copy differs')
    put(job/'actual-function-call.js',call['input']);put(job/'worker-result.json',result)
    with Image.open(source)as im:dim=list(im.size);mode=im.mode;alpha=list(im.getchannel('A').getextrema())if 'A'in im.getbands()else None
    put(job/'gui-result.json',{'job_id':job.name,'actual_tool_packet':packet,'actual_submitted_prompt':packet['prompt'],
        'original_session_id':SESSION,'wrapper_call_id':call['call_id'],'actual_image_calls':1,
        'raw_source':str(source),'raw_destination':str(job/'raw.png'),'source_sha256':sha(source),'raw_sha256':sha(job/'raw.png'),
        'full_source_path_verified_in_exact_call_output':True,'output_hints':actual_hints,'byte_identical_copy':True,
        'dimensions':dim,'mode':mode,'alpha_extrema':alpha,'requested_role_model':'gpt-6-luna','backing_image_model':'UNKNOWN',
        'source_artifact_identity':'Full normalized path parsed only from output_hint of matching call_id, source/raw SHA equal',
        'collector_sha256':sha(__file__),'provider_image_call_id':'UNKNOWN'})
    return read(job/'gui-result.json')


def run_pair(round_id,job_ids):
    if not 1<=len(job_ids)<=2:raise ValueError('Only1–2 approved calls per lease')
    base=relocate(APP/'evidence/experiments'/round_id);proof=base/'contracts/preflight-v1.json';approval=read(base/'preflight/astra-approval.json')
    if approval['preflight_sha256']!=sha(proof):raise ValueError('Approval hash mismatch')
    baseline=HOLD.read_bytes();hold=read(HOLD)
    if not hold['active']:raise ValueError('Preserve existing active hold')
    for job_id in job_ids:hold['allowed_trial_jobs'][job_id]={'preflight':'../sprite-pose-lab/'+lab_relative(proof, APP).as_posix(),'preflight_sha256':sha(proof)}
    runtime=APP/'runtime'/round_id;runtime.mkdir(exist_ok=True)
    lease_id='-'.join(job_ids);put(base/'checks'/('lease-'+lease_id+'.json'),{'baseline_hold_sha256':hashlib.sha256(baseline).hexdigest(),'jobs':job_ids,'preflight_sha256':sha(proof),'active':True})
    HOLD.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    completed=[]
    try:
        for job_id in job_ids:
            job,packet=validate(base,job_id)
            put(job/'call-start.json',{'job_id':job_id,'recorded_at_utc':datetime.now(timezone.utc).isoformat(),'state':'ONE_CALL_CLAIMED','automatic_retry':False})
            wrapper=(job/'function-call.js').read_text(encoding='utf-8')
            request=f'Original Luna raw-image role, same UUID. Execute ONLY {job_id}. Original Astra approved preflight {sha(proof)}. Root verified hashes, active hold and claimed job. Inspect only the3 exact packet refs; no prior conversation image or other candidate. Execute this function-call.js verbatim via built-in image tool ONCE, no retries or shell/file writes. Root copies exact output_hint artifact. Return compact JSON with job_id, output_hint, image_calls=1, exposed model information or null. Never print base64. On failure stop with error, no prompt change.\nWRAPPER:\n'+wrapper
            put(job/'worker-request.txt',request)
            last=runtime/(job_id+'-last.txt')
            cmd=[str(Path.home()/'AppData/Roaming/npm/codex.cmd'),'exec','-C',str(APP),'-s','read-only','-m','gpt-6-luna','resume',SESSION,'--json','-o',str(last),'-']
            print(json.dumps({'started':job_id}),flush=True)
            with (runtime/(job_id+'-stdout.jsonl')).open('wb')as out,(runtime/(job_id+'-stderr.txt')).open('wb')as err:
                p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=out,stderr=err,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));p.communicate(request.encode('utf-8'))
            if p.returncode:raise ValueError('Role resume failed: '+str(p.returncode))
            result=collect(job,last);completed.append(job_id)
            print(json.dumps({'completed':job_id,'sha256':result['raw_sha256'],'dimensions':result['dimensions']}),flush=True)
    finally:
        HOLD.write_bytes(baseline)
        put(base/'checks'/('close-'+lease_id+'.json'),{'completed_jobs':completed,'hold_restored_sha256':sha(HOLD),'active':read(HOLD)['active'],'actual_raw_artifacts':len(completed)})


if __name__=='__main__':
    parser=argparse.ArgumentParser();sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('prepare');p.add_argument('--round',required=True);p.add_argument('--actions',nargs='+',required=True);p.add_argument('--directions',nargs='+',required=True)
    p=sub.add_parser('run-pair');p.add_argument('--round',required=True);p.add_argument('--jobs',nargs='+',required=True)
    a=parser.parse_args()
    if a.command=='prepare':prepare(a.round,a.actions,a.directions)
    else:run_pair(a.round,a.jobs)
