"""Bounded R004 built-in reference trial; never reads an API key or invokes a model."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
from datetime import datetime, timezone
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'sprite-pixel-lab/research/experiments/R004'
HOLD = ROOT / 'sprite-layer-lab/runtime/generation-hold.json'
SESSION = '01a1ec7e-b958-7c41-a61c-63f19eba1669'
JOBS = ['PIXEL-R004-ILLUSTRATION-A01', 'PIXEL-R004-PIXEL-B01']


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_bytes())
def put(path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, indent=2)+'\n')


def prepare():
    if BASE.exists(): raise ValueError('Fresh experiment only')
    source = ROOT/'sprite-pose-lab/research/experiments/R001/attempts/POSE-R001-SE-F05-B-A01/raw.png'
    ref = BASE/'inputs/identity.png'; ref.parent.mkdir(parents=True); shutil.copyfile(source, ref)
    if sha(ref) != '1afdf5c00215779646785b6b93628236ccd71018c417eb838c42a70e7b283c71': raise ValueError('Identity changed')
    common = '''Use case: stylized-concept
Asset type: one front-facing chibi RPG swordsman design reference for a later native 128x128 pixel-tool experiment.
Input image 1: IDENTITY ONLY. Keep the white short tousled hair, blue eyes, navy high-collar coat with pale edging, silver-gray shoulder armor and bracers, brown belt, dark trousers and boots. Do not copy its attack pose, camera, proportions, or composition.
Primary request: an appealing, professionally designed, compact chibi version of this SAME character, roughly three heads tall, calm confident expression, clear pupils and readable facial features. A single complete character, head and boots fully visible.
Pose and camera: exact FRONT facing the viewer, standing naturally with weight balanced on two planted boots, mild overhead RPG viewpoint. No running or attack. Hair top and boot soles determine the vertical silhouette. Leave generous transparent margins. One straight short sword lowered almost vertically beside his anatomical RIGHT leg (viewer LEFT); sword tip stays above the boot soles. Anatomical LEFT hand is EMPTY on viewer RIGHT.
Anatomy contract: both shoulders connect to upper arms, elbows and forearms; relaxed elbows, neutral straight wrists. Right fingers close naturally around one grip, guard between hand and blade, blade/grip axes continuous. Left arm hangs relaxed, palm toward thigh, thumb on the anatomically appropriate side; do not force a full open palm or twist the wrist to show fingers. Use natural occlusion and keep shoulder armor seated over upper arms. No extra arms, mirrored hand transfer, detached parts, duplicate weapon or bent blade. Distinct left/right boots appropriate to a frontal standing pose.
Composition: full body isolated on true alpha transparency, no ground shadow, backdrop, text, border, labels, UI, grid, comparison sheet or accessory. Dark navy, pale silver hair/metal and warm skin/belt remain distinct. Lighting from upper left.
'''
    styles = [
        'Style/medium: polished ordinary 2D chibi game character illustration, clean smooth ink contours and broad readable cel-shaded shapes. Smooth high-resolution artwork, not pixel art. Restrained detail suitable for later pixel reinterpretation.',
        'Style/medium: carefully designed late-console-era pixel art sprite, logical 128x128 grid with character about 100 logical pixels high. Crisp intentional pixel clusters, controlled one-pixel stepped contours, selective dark outline, roughly 32 visible colors, 2-3 tones per material, readable eyes and face at native size. Enlarge the logical sprite using nearest-neighbor only, with no painted blur, anti-aliasing, noisy dithering or fake checkerboard backdrop.'
    ]
    for job_id, style in zip(JOBS, styles):
        job = BASE/'attempts'/job_id
        packet = {'prompt': common+style, 'transparent_background': True, 'referenced_image_paths': [str(ref)]}
        put(job/'tool-packet.json', packet); put(job/'prompt.txt', packet['prompt']+'\n')
        put(job/'inputs.json', {'references': [{'path': str(ref), 'sha256': sha(ref), 'role': 'identity only'}], 'output_path': str(job/'raw.png')})
        wrapper = '''// @exec: {"yield_time_ms": 1000, "max_output_tokens": 700}
const packet = PACKET;
const startedAt = new Date().toISOString(), startedMs = Date.now();
try {
  const result = await tools.image_gen__imagegen(packet);
  text({job_id: JOB, started_at_utc: startedAt, ended_at_utc: new Date().toISOString(), image_tool_elapsed_ms: Date.now()-startedMs, image_calls: 1, output_hint: result.output_hint, requested_role_model: "gpt-6-luna", backing_image_model: "UNKNOWN"});
} catch (error) {
  text({job_id: JOB, started_at_utc: startedAt, ended_at_utc: new Date().toISOString(), image_tool_elapsed_ms: Date.now()-startedMs, image_calls: 1, error: String(error)});
}
'''.replace('PACKET', json.dumps(packet, ensure_ascii=False)).replace('JOB', json.dumps(job_id))
        put(job/'function-call.js', wrapper)
    put(BASE/'contract.json', {
        'id': 'PIXEL-R004', 'date': '2026-12-15', 'status': 'FROZEN_BEFORE_GENERATION',
        'hypothesis': 'Pixel-style references may preserve useful clusters better than ordinary illustration when passed through the same pixel-tool conversion and explicit AI-local-patch workflow.',
        'variable': 'Reference rendering instruction: ordinary cel illustration vs pixel art. Actual anatomy/style/pose deviations are outcomes, not controlled guarantees.',
        'fixed': ['same identity input/hash', 'same front standing pose instructions', 'same chibi proportions instructions', 'same single tool and original Luna session', 'same downstream 128x128 conversion recipe'],
        'baseline': {'path': 'sprite-pixel-lab/research/experiments/R003/A03/final.png', 'sha256': sha(ROOT/'sprite-pixel-lab/research/experiments/R003/A03/final.png'), 'owner_review': 'REJECTED', 'role': 'historical aesthetic failure, NOT a causal matched control: body height/proportions differ'},
        'downstream': {'canvas': [128,128], 'fit_box': [12,16,116,116], 'registration': 'one static uniform fit of full alpha>=128 bbox, bottom at y=115, horizontally centered; preserve transform; not a per-frame animation policy', 'resampling': 'BOX area reduction', 'alpha_threshold': 128, 'visible_color_budget': 32, 'dither': 'NONE', 'patch_budget': 'at most one root AI-authored local edit version per arm, at most 8 operations, retain exact diff and original converted base', 'naming': 'conversion plus local retouch; NOT independent redraw'},
        'budget': {'total_image_calls': 2, 'per_job': 1, 'automatic_retry': 0, 'repair_calls': 0},
        'jobs': JOBS, 'role_session': SESSION, 'requested_role_model': 'gpt-6-luna', 'backing_image_model': 'UNKNOWN',
        'criteria': ['front facing and right weapon/empty left', 'appealing silhouette/face, recognizable identity', 'palette/alpha/canvas and repeatable conversion', 'native 1x and integer enlargement', 'actual local edit changes tracked, no conversion called redraw'],
        'stop': ['hash/destination/hold mismatch: no call', 'tool or moderation failure: no retry/prompt change', 'anatomy/face failure retained, no direction expansion', 'no style or animation acceptance inferred'],
        'statistics': '2 references from 2 calls, not 2 successes by default; mechanical result, AI opinion and owner decision separate; n=1 per arm supports exploration only',
        'timing': 'Date.now wall time immediately around awaited image tool call; includes tool queue/network; no backend compute claim; preprocessing and patch replay measured separately',
        'owner_review': {'status': 'NOT_REVIEWED', 'label': '作者尚未驗收'}
    })
    put(BASE/'WORKFLOW.md', '# R004 參照類型對照\n\n文件ID：PIXEL-R004-WORKFLOW｜v1.0｜2026-12-15｜準備完成，未產圖。\n\n1. 記錄作者否決R003 Q版，凍結舊稿。\n2. 同身份、正面站姿，兩種媒材提示；每組一個候選，共兩call，不重試。\n3. 原Astra審查後，只在active hold開本輪hash限定allowance，完成後逐位元組恢復。\n4. 保留原參照圖與模型可得資訊／真實工具耗時。兩組同一BOX縮格、32色、二值alpha及固定靜態fit，保留座標。\n5. 看原尺寸與放大圖，再各做最多一次明示局部像素修繪，保存底圖、操作、圖層與差異。這是轉換後修繪，不是獨立重畫。\n6. 分開檢查美術、左右手／握持、像素工藝、時間成本；同頁呈現，追加X003日誌，候選仍待作者驗收。\n\n限制：每組n=1，身份參照原為攻擊姿勢；生成模型可能未遵循姿勢或邏輯像素網格。靜態fit不授權逐格重新置中。\n')
    files = sorted(p for p in BASE.rglob('*') if p.is_file())+[Path(__file__)]
    put(BASE/'candidate.json', {'jobs': JOBS, 'bound_files': [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p)} for p in files], 'budget': read(BASE/'contract.json')['budget'], 'status': 'AWAITING_ORIGINAL_ASTRA'})
    print(json.dumps({'candidate_sha256': sha(BASE/'candidate.json'), 'bound': len(files)}))


def verify(job_id, require_allowance=True):
    proof = BASE/'preflight-v2.json'; p = read(proof)
    if p['status'] != 'MODEL_TRIAL_ALLOWED' or job_id not in p['jobs']: raise ValueError('Not reviewed')
    if p['candidate_sha256'] != sha(BASE/'candidate-v2.json'): raise ValueError('Changed candidate')
    for row in read(BASE/'candidate-v2.json')['bound_files']:
        if sha(ROOT/row['path']) != row['sha256']: raise ValueError('Changed '+row['path'])
    job = BASE/'attempts'/job_id
    packet = read(job/'tool-packet.json'); inputs = read(job/'inputs.json')
    if packet['referenced_image_paths'] != [r['path'] for r in inputs['references']]: raise ValueError('Ref order')
    for ref in inputs['references']:
        if sha(ref['path']) != ref['sha256']: raise ValueError('Ref hash')
    if inputs['output_path'] != str(job/'raw.png'): raise ValueError('Output path')
    if require_allowance:
        hold = read(HOLD)
        expected = {'preflight': '../sprite-pixel-lab/research/experiments/R004/preflight-v2.json', 'preflight_sha256': sha(proof)}
        if not hold['active'] or hold['allowed_trial_jobs'].get(job_id) != expected: raise ValueError('Hold allowance mismatch')
        if (job/'raw.png').exists() or (job/'gui-result.json').exists() or (job/'tool-result.json').exists(): raise ValueError('Already completed')
    return job, packet


def allow():
    for job_id in JOBS: verify(job_id, False)
    data = HOLD.read_bytes(); hold = json.loads(data)
    if not hold['active']: raise ValueError('Expected active hold')
    baseline = BASE/'checks/hold-original.json'; baseline.parent.mkdir(parents=True,exist_ok=True)
    with baseline.open('xb') as stream: stream.write(data)
    for job_id in JOBS:
        hold['allowed_trial_jobs'][job_id] = {'preflight': '../sprite-pixel-lab/research/experiments/R004/preflight-v2.json', 'preflight_sha256': sha(BASE/'preflight-v2.json')}
    HOLD.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    put(BASE/'checks/lease.json', {'baseline_sha256': sha(baseline), 'leased_sha256': sha(HOLD), 'jobs': JOBS, 'active': True})
    print('Pixel-only two-call allowance open; old hold stays active.')


def claim(job_id):
    job, _ = verify(job_id)
    put(job/'claim.json', {'job_id':job_id,'claimed_at_utc':datetime.now(timezone.utc).isoformat(),
        'packet_sha256':sha(job/'tool-packet.json'),'wrapper_sha256':sha(job/'function-call-v2.js'),
        'preflight_sha256':sha(BASE/'preflight-v2.json'),'state':'ONE_CALL_CLAIMED','retry':False})


def text_parts(value):
    if isinstance(value,str): yield value
    elif isinstance(value,list):
        for v in value: yield from text_parts(v)
    elif isinstance(value,dict):
        if value.get('type') in ['input_image','image']: return
        for k,v in value.items():
            if k not in ['data','image_url']: yield from text_parts(v)


def parse_chain(rows, expected, job_id):
    calls=[]; outputs={}; waits=[]
    for row in rows:
        if row.get('type') != 'response_item': continue
        p=row.get('payload',{})
        if p.get('type')=='custom_tool_call' and p.get('input','').strip()==expected: calls.append(p)
        if p.get('type') in ['custom_tool_call_output','function_call_output']:outputs[p.get('call_id')]=p
        if p.get('type')=='function_call' and p.get('name','').split('.')[-1]=='wait':waits.append(p)
    if len(calls) != 1: raise ValueError('Expected exactly one verbatim wrapper call, found '+str(len(calls)))
    output = outputs.get(calls[0]['call_id'])
    if output is None: raise ValueError('Call still pending')
    chain=[output]; initial='\n'.join(text_parts(output.get('output')))
    match=re.search(r'Script running with cell ID ([^\s]+)',initial)
    if match:
        for w in waits:
            if json.loads(w.get('arguments','{}')).get('cell_id')==match.group(1) and w['call_id'] in outputs:
                chain.append(outputs[w['call_id']])
    if not any('Script completed' in '\n'.join(text_parts(o.get('output'))) for o in chain):
        raise ValueError('Same-cell terminal completion not yet observed')
    def find_result(value):
        if isinstance(value,dict):
            if value.get('job_id') == job_id and 'image_tool_elapsed_ms' in value: yield value
            for k,v in value.items():
                if k not in ['data','image_url']: yield from find_result(v)
        elif isinstance(value,list):
            for v in value: yield from find_result(v)
        elif isinstance(value,str):
            # Tool output may be JSON directly or a text wrapper around our JSON object.
            for start in [0]+[m.start() for m in re.finditer(r'\{"job_id"',value)]:
                try: parsed,_=json.JSONDecoder().raw_decode(value[start:])
                except (ValueError,TypeError): continue
                if isinstance(parsed,(dict,list)): yield from find_result(parsed)
    results = list(find_result(chain)); unique = {json.dumps(r,sort_keys=True):r for r in results}
    if len(unique) != 1: raise ValueError('No unique timing/artifact result')
    result = next(iter(unique.values()))
    return result, calls[0]['call_id'], [o['call_id'] for o in chain]


def collect(job_id):
    job, packet = verify(job_id)
    c=read(job/'claim.json')
    if c['packet_sha256']!=sha(job/'tool-packet.json') or c['wrapper_sha256']!=sha(job/'function-call-v2.js') or c['preflight_sha256']!=sha(BASE/'preflight-v2.json'):raise ValueError('Claim mismatch')
    transcripts = list((Path.home()/'.codex/sessions').glob('**/*'+SESSION+'*'))
    if len(transcripts) != 1: raise ValueError('Ambiguous original session transcript')
    expected = (job/'function-call-v2.js').read_text(encoding='utf-8').strip()
    rows=(json.loads(line)for line in transcripts[0].open(encoding='utf-8'))
    result, call_id, chain_ids = parse_chain(rows,expected,job_id)
    put(job/'tool-result.json',result)
    if 'error' in result: raise ValueError('Tool failed, no retry: '+result['error'])
    paths = list(dict.fromkeys(re.findall(r'[A-Za-z]:\\[^\r\n]*?\\exec-[0-9a-f-]{36}\.png',result['output_hint'])))
    if len(paths) != 1: raise ValueError('Ambiguous exact artifact path')
    source = Path(paths[0]).resolve()
    if not source.is_relative_to(Path.home()/'.codex/generated_images'/SESSION): raise ValueError('Wrong role artifact')
    shutil.copyfile(source,job/'raw.png')
    with Image.open(source) as im: size=list(im.size); mode=im.mode; alpha=list(im.getchannel('A').getextrema()) if 'A'in im.getbands() else None
    put(job/'gui-result.json', {**result,'actual_tool_packet':packet,'original_session_id':SESSION,'wrapper_call_id':call_id,'same_cell_output_call_ids':chain_ids,'raw_source':str(source),'raw_destination':str(job/'raw.png'),'raw_sha256':sha(job/'raw.png'),'source_sha256':sha(source),'byte_identical_copy':source.read_bytes()==(job/'raw.png').read_bytes(),'dimensions':size,'mode':mode,'alpha_extrema':alpha,'provider_image_call_id':'UNKNOWN'})
    print(json.dumps({'job':job_id,'sha256':sha(job/'raw.png'),'elapsed_ms':result['image_tool_elapsed_ms'],'size':size}))


def close():
    original = BASE/'checks/hold-original.json'; lease = read(BASE/'checks/lease.json')
    if sha(HOLD) != lease['leased_sha256']: raise ValueError('Concurrent hold modification: manual reconciliation required')
    original_bytes=original.read_bytes()
    if hashlib.sha256(original_bytes).hexdigest()!=lease['baseline_sha256']:raise ValueError('Original hold backup changed')
    HOLD.write_bytes(original_bytes)
    if sha(HOLD)!=lease['baseline_sha256']:raise ValueError('Hold restore verification failed')
    put(BASE/'checks/close.json', {'hold_restored_sha256':sha(HOLD),'baseline_sha256':sha(original),'active':read(HOLD)['active'],'raw_count':sum((BASE/'attempts'/j/'raw.png').exists() for j in JOBS)})
    print('Original active hold restored byte-for-byte.')


if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('command', choices=['prepare','allow','verify','claim','collect','close']);p.add_argument('--job',choices=JOBS);a=p.parse_args()
    if a.command == 'prepare':prepare()
    elif a.command == 'allow':allow()
    elif a.command == 'verify':verify(a.job);print('All bound hashes, destination and active-hold allowance match.')
    elif a.command == 'claim':claim(a.job)
    elif a.command == 'collect':collect(a.job)
    else:close()
