"""Collect direct Luna skill execution, with literal or byte-identical file execution."""
from pathlib import Path
import hashlib
import json
import shutil
from PIL import Image
import reference_trial as transcript
from collect_reference_artifact import artifact_paths

def collect(guard,job_id):
    job,packet=guard.verify(job_id);claim=guard.read(job/'dispatch-claim.json')
    if claim['packet_sha256']!=guard.sha(job/'tool-packet.json')or claim['direct_script_sha256']!=guard.sha(job/'direct-call.js'):raise ValueError('Dispatch source changed')
    sessions=list((Path.home()/'.codex/sessions').glob('**/*'+guard.SESSION+'*'))
    if len(sessions)!=1:raise ValueError('Ambiguous Luna session')
    data=sessions[0].read_bytes();cursor=claim['transcript_cursor_bytes']
    if hashlib.sha256(data[:cursor]).hexdigest()!=claim['transcript_prefix_sha256']:raise ValueError('Transcript prefix changed')
    rows=[json.loads(line)for line in data[cursor:].decode('utf-8').splitlines()]
    turns={r['payload']['turn_id']for r in rows if r.get('type')=='turn_context'and r['payload'].get('turn_id')}
    if len(turns)!=1:raise ValueError('Unexpected concurrent or extra Luna turn')
    turn_id=next(iter(turns))
    events=[r['payload']['item']for r in rows if r.get('type')=='event_msg'and r['payload'].get('type')=='item_completed'and r['payload'].get('turn_id')==turn_id and r['payload'].get('item',{}).get('type')=='Extension'and r['payload']['item'].get('kind')=='image_gen.generation']
    if len(events)!=1 or events[0].get('status')!='completed':raise ValueError('Expected exactly one completed actual host image event')
    event=events[0];refs=guard.read(job/'inputs.json')['references']
    if event['revisedPrompt']!=packet['prompt']or event['transparentBackground']is not True or [(Path(x['path']).resolve(),x['sha256'])for x in event['inputImages']]!=[(Path(x['path']).resolve(),x['sha256'])for x in refs]:raise ValueError('Actual host prompt or reference differs')
    calls=[r['payload']for r in rows if r.get('type')=='response_item'and r['payload'].get('type')=='custom_tool_call']
    matches=[]
    for call in calls:
        try:result,call_id,chain=transcript.parse_chain(rows,call['input'].strip(),job_id)
        except ValueError:continue
        if result.get('image_calls')==1 and'output_hint'in result:matches.append((call,result,call_id,chain))
    if len(matches)!=1:raise ValueError('No unique same-cell image result')
    call,result,call_id,chain=matches[0];expected=(job/'direct-call.js').read_text(encoding='utf-8').strip()
    same_inline=call['input'].strip()==expected
    source_reads=[r['payload']['item']for r in rows if r.get('type')=='event_msg'and r['payload'].get('type')=='item_completed'and r['payload'].get('turn_id')==turn_id and r['payload'].get('item',{}).get('type')=='CommandExecution'and'direct-call.js'in str(r['payload']['item'].get('command',''))and r['payload']['item'].get('exit_code')==0]
    exact_source_read=any(x.get('aggregated_output','').replace('\r\n','\n').strip()==expected for x in source_reads)
    if not same_inline and not(exact_source_read and'AsyncFunction'in call['input']and'load('in call['input']):raise ValueError('Unsupported source execution form')
    sources=artifact_paths(result['output_hint'])
    if len(sources)!=1:raise ValueError('Ambiguous output hint')
    source=Path(sources[0]).resolve()
    if not source.is_relative_to(Path.home()/'.codex/generated_images'/guard.SESSION)or source!=Path(event['savedPath']).resolve():raise ValueError('Host/hint artifact mismatch')
    guard.put(job/'tool-result.json',result)
    with (job/'actual-call.js.snapshot').open('x',encoding='utf-8')as f:f.write(call['input']+'\n')
    guard.put(job/'host-generation-event.json',{k:v for k,v in event.items()if k!='result'})
    with (job/'raw.png').open('xb')as target,source.open('rb')as original:shutil.copyfileobj(original,target)
    if guard.sha(source)!=guard.sha(job/'raw.png'):raise ValueError('Raw copy differs')
    with Image.open(source)as im:dim=list(im.size);mode=im.mode;alpha=list(im.getchannel('A').getextrema())if'A'in im.getbands()else None
    guard.put(job/'gui-result.json',{**result,'actual_tool_packet':packet,'raw_sha256':guard.sha(job/'raw.png'),'source_sha256':guard.sha(source),'source_path':str(source),'byte_identical_copy':True,'dimensions':dim,'mode':mode,'alpha_extrema':alpha,'actual_Luna_turn_id':turn_id,'wrapper_call_id':call_id,'same_cell_output_call_ids':chain,'actual_image_events_in_dispatched_turn':1,'host_generation_id':event.get('generationId'),'source_execution_form':'inline exact source'if same_inline else'byte-identical file source executed through AsyncFunction','frozen_direct_script_sha256':guard.sha(job/'direct-call.js'),'backing_image_model':'UNKNOWN','provider_image_call_id':'UNKNOWN'})
    print(json.dumps({'job':job_id,'image_calls':1,'elapsed_ms':result['image_tool_elapsed_ms'],'raw_sha256':guard.sha(job/'raw.png')}))

if __name__=='__main__':
    import luna_reference_trial as guard
    collect(guard,guard.JOBS[0])
