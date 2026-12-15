"""Preserve the one R008 off-protocol artifact; never call generation again."""
from pathlib import Path
import json
import hashlib
import shutil
from PIL import Image
import b_repeat_trial as guard
import reference_trial
from collect_reference_artifact import artifact_paths

def main():
    job_id = guard.JOBS[0]
    job, packet = guard.verify(job_id)
    session = next((Path.home()/'.codex/sessions').glob('**/*'+guard.SESSION+'*'))
    rows = [json.loads(line) for line in session.open(encoding='utf-8')]
    calls = [r['payload'] for r in rows if r.get('type') == 'response_item'
             and r['payload'].get('type') == 'custom_tool_call'
             and 'await tools.image_gen__imagegen(packet)' in r['payload'].get('input', '')
             and job_id in r['payload'].get('input', '')]
    if len(calls) != 1: raise ValueError('Ambiguous actual call')
    actual = calls[0]['input'].strip()
    original = (job/'function-call.js').read_text(encoding='utf-8').strip()
    if actual == original: raise ValueError('No deviation to collect')
    actual_packet = json.loads(actual.split('const packet = ', 1)[1].split(';\nconst startedAt', 1)[0])
    result, call_id, chain = reference_trial.parse_chain(rows, actual, job_id)
    guard.textfile(job/'actual-function-call.js.snapshot', actual+'\n')
    guard.put(job/'actual-tool-packet.json', actual_packet)
    guard.put(job/'tool-result.json', result)
    source_paths = artifact_paths(result['output_hint'])
    if len(source_paths) != 1: raise ValueError('Ambiguous exact artifact')
    source = Path(source_paths[0]).resolve()
    if not source.is_relative_to(Path.home()/'.codex/generated_images'/guard.SESSION): raise ValueError('Wrong role artifact')
    with (job/'raw.png').open('xb') as target, source.open('rb') as original_file:
        shutil.copyfileobj(original_file, target)
    if guard.sha(source) != guard.sha(job/'raw.png'): raise ValueError('Raw changed')
    with Image.open(source) as im: dimensions=list(im.size); mode=im.mode; alpha=list(im.getchannel('A').getextrema())
    guard.put(job/'deviation-result.json', {**result, 'protocol_status':'FAILED_PROMPT_MISMATCH',
        'valid_B_repeat_sample':False, 'actual_tool_packet':actual_packet,
        'expected_packet_sha256':guard.sha(job/'tool-packet.json'), 'actual_packet_sha256':guard.sha(job/'actual-tool-packet.json'),
        'wrapper_call_id':call_id, 'same_cell_output_call_ids':chain,
        'source_path':str(source), 'source_sha256':guard.sha(source), 'raw_sha256':guard.sha(job/'raw.png'),
        'byte_identical_copy':True, 'dimensions':dimensions, 'mode':mode, 'alpha_extrema':alpha,
        'decision':'Stop R008 batch; job 02 not dispatched; no conversion or aesthetic success claim for this invalid sample.',
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    guard.put(guard.BASE/'statistics.json', {'image_calls':1, 'raw_outputs':1, 'valid_B_repeat_candidates':0,
        'protocol_failures':1, 'unused_image_budget':1, 'job_02':'NOT_DISPATCHED_BATCH_STOPPED',
        'image_tool_elapsed_ms':result['image_tool_elapsed_ms'], 'art_success_rate':'N/A: 0 valid B candidates',
        'mechanical_inspections':0, 'AI_art_reviews':0, 'owner_reviews':0, 'retries':0})
    print(json.dumps({'image_calls':1,'valid_B_samples':0,'elapsed_ms':result['image_tool_elapsed_ms'],'raw_sha256':guard.sha(job/'raw.png')}))

if __name__ == '__main__': main()
