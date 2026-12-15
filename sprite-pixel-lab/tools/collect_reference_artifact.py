"""Root collector for R004; preserves the preflight-bound dispatch implementation.

The reviewed dispatch module's collector regex could span two C: paths in one
output_hint sentence. This scoped collector excludes drive separators, and uses
the same immutable packet/claim/terminal-chain validation before copying.
"""
import argparse
import json
from pathlib import Path
import re
import shutil
from PIL import Image
import reference_trial as trial


def collect(job_id):
    job,packet=trial.verify(job_id)
    claim=trial.read(job/'claim.json')
    for field,path in [('packet_sha256',job/'tool-packet.json'),('wrapper_sha256',job/'function-call-v2.js'),('preflight_sha256',trial.BASE/'preflight-v2.json')]:
        if claim[field]!=trial.sha(path):raise ValueError('Claim mismatch')
    transcripts=list((Path.home()/'.codex/sessions').glob('**/*'+trial.SESSION+'*'))
    if len(transcripts)!=1:raise ValueError('Ambiguous source transcript')
    rows=(json.loads(l)for l in transcripts[0].open(encoding='utf-8'))
    result,call_id,chain=trial.parse_chain(rows,(job/'function-call-v2.js').read_text(encoding='utf-8').strip(),job_id)
    trial.put(job/'tool-result.json',result)
    if 'error'in result:raise ValueError('Terminal error, no retry: '+result['error'])
    paths=artifact_paths(result['output_hint'])
    if len(paths)!=1:raise ValueError('Expected one exact artifact in terminal output')
    source=Path(paths[0]).resolve()
    if not source.is_relative_to(Path.home()/'.codex/generated_images'/trial.SESSION):raise ValueError('Wrong original role artifact')
    with (job/'raw.png').open('xb')as target,source.open('rb')as original:shutil.copyfileobj(original,target)
    if source.read_bytes()!=(job/'raw.png').read_bytes():raise ValueError('Raw copy differs')
    with Image.open(source)as im:size=list(im.size);mode=im.mode;alpha=list(im.getchannel('A').getextrema())if'A'in im.getbands()else None
    trial.put(job/'gui-result.json',{**result,'actual_tool_packet':packet,'original_session_id':trial.SESSION,'wrapper_call_id':call_id,'same_cell_output_call_ids':chain,
        'raw_source':str(source),'raw_destination':str(job/'raw.png'),'source_sha256':trial.sha(source),'raw_sha256':trial.sha(job/'raw.png'),'byte_identical_copy':True,
        'dimensions':size,'mode':mode,'alpha_extrema':alpha,'provider_image_call_id':'UNKNOWN','collector_sha256':trial.sha(__file__),
        'collector_note':'Root exact-call collector with drive-bounded output_hint parser; dispatch proof and packet unchanged.'})
    print(json.dumps({'job':job_id,'elapsed_ms':result['image_tool_elapsed_ms'],'dimensions':size,'sha256':trial.sha(job/'raw.png')}))


def artifact_paths(hint):
    return list(dict.fromkeys(re.findall(r'[A-Za-z]:\\[^:\r\n]*?\\exec-[0-9a-f-]{36}\.png',hint)))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--job',choices=trial.JOBS,required=True);collect(p.parse_args().job)
