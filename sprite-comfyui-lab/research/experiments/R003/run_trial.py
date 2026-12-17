"""Execute only the two reviewed hash-bound local Comfy jobs, once each."""
from pathlib import Path
from datetime import datetime,timezone
import asyncio
import hashlib
import json
import shutil
import time
import uuid
import aiohttp
import psutil
from PIL import Image

HERE=Path(__file__).resolve().parent
LAB=HERE.parents[2]
ROOT=LAB.parent
SERVER='http://127.0.0.1:8188'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path,data):
    with path.open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,ensure_ascii=False,indent=2);stream.write('\n')

async def interrupt_owned(session,prompt_id):
    queue=await(await session.get(SERVER+'/queue')).json()
    if any(x[1]==prompt_id for x in queue['queue_running']):
        await session.post(SERVER+'/interrupt',json={})
    elif any(x[1]==prompt_id for x in queue['queue_pending']):
        await session.post(SERVER+'/queue',json={'delete':[prompt_id]})

async def main():
    preflight=json.loads((HERE/'preflight.json').read_bytes())
    review=json.loads((HERE/'astra-preflight.json').read_bytes())
    if review.get('status')!='APPROVED_BOUNDED_TRIAL' or review.get('preflight_sha256')!=sha(HERE/'preflight.json'):
        raise ValueError('Missing exact original-Astra approval')
    for path,digest in preflight['sha256'].items():
        if sha(ROOT/path)!=digest:raise ValueError('Bound input changed '+path)
    contract=json.loads((HERE/'contract.json').read_bytes())
    budget=contract['budgets']
    process=psutil.Process(json.loads((LAB/'runtime/comfy-server.json').read_bytes())['pid'])
    process_cmd=process.cmdline()
    if not any(str((LAB/'runtime/ComfyUI/main.py').resolve()).lower()==str(Path(x).resolve()).lower() for x in process_cmd if x.endswith('main.py')):
        raise ValueError('Server process identity mismatch')
    started=time.perf_counter();results=[]
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
        stats=await(await session.get(SERVER+'/system_stats')).json()
        if stats['system']['comfyui_version']!='0.49.0' or [x['type'] for x in stats['devices']]!=['cpu']:
            raise ValueError('Unexpected live server version/backend')
        for tag in ('A01','A02'):
            job=HERE/'jobs'/tag
            if (job/'started.json').exists() or (job/'raw.png').exists():raise ValueError('No job rerun/overwrite')
            queue=await(await session.get(SERVER+'/queue')).json()
            if queue['queue_running'] or queue['queue_pending']:raise ValueError('Foreign/old queue present')
            client=str(uuid.uuid4());events=[];peak_rss=process.memory_info().rss;observed_sampler=False
            job_start=time.perf_counter();at=datetime.now(timezone.utc).isoformat()
            write(job/'started.json',{'at_utc':at,'api_prompt_sha256':sha(job/'api-prompt.json'),'automatic_retry':False})
            prompt_id=None
            try:
                async with session.ws_connect(SERVER+'/ws?clientId='+client) as ws:
                    payload={'prompt':json.loads((job/'api-prompt.json').read_bytes()),'client_id':client,
                             'extra_data':{'extra_pnginfo':{'workflow':json.loads((job/'ui-workflow.json').read_bytes())}}}
                    response=await session.post(SERVER+'/prompt',json=payload)
                    accepted=await response.json()
                    write(job/'submission.json',{'HTTP_status':response.status,'body':accepted,'submit_wall_seconds':time.perf_counter()-job_start})
                    if response.status!=200 or 'prompt_id' not in accepted:raise ValueError('Graph rejected')
                    prompt_id=accepted['prompt_id'];history={}
                    while True:
                        elapsed=time.perf_counter()-job_start
                        rss=process.memory_info().rss;peak_rss=max(peak_rss,rss)
                        if elapsed>budget['per_job_wall_seconds'] or rss>budget['server_rss_bytes']:
                            await interrupt_owned(session,prompt_id)
                            raise RuntimeError('Owned graph interrupted: wall/RSS budget exceeded')
                        try:
                            event=await ws.receive_json(timeout=0.5)
                            event['observed_wall_seconds']=time.perf_counter()-job_start
                            events.append(event)
                            if event.get('type')=='executing' and str(event.get('data',{}).get('node'))=='3':observed_sampler=True
                            if event.get('type') in ('execution_error','execution_interrupted'):raise RuntimeError(json.dumps(event))
                        except asyncio.TimeoutError:pass
                        history=await(await session.get(SERVER+'/history/'+prompt_id)).json()
                        if prompt_id in history:break
                    write(job/'history.json',history)
                    entry=history[prompt_id]
                    if entry['status']['status_str']!='success':raise RuntimeError('Execution did not succeed')
                    images=entry.get('outputs',{}).get('9',{}).get('images',[])
                    if len(images)!=1:raise ValueError('Expected one SaveImage output')
                    image=images[0]
                    if image['type']!='output':raise ValueError('Expected output artifact')
                    directory=(LAB/'runtime/ComfyUI/output').resolve()
                    artifact=(directory/image.get('subfolder','')/image['filename']).resolve()
                    if not artifact.is_relative_to(directory):raise ValueError('Artifact escaped output root')
                    shutil.copyfile(artifact,job/'raw.png')
                    with Image.open(job/'raw.png') as png:
                        shape=list(png.size);mode=png.mode;extrema=png.getextrema()
                    if shape!=[512,512]:raise ValueError('Unexpected dimensions: preserve source and stop')
                    timestamps={kind:detail.get('timestamp') for kind,detail in entry['status'].get('messages',[]) if isinstance(detail,dict)}
                    execution_seconds=((timestamps['execution_success']-timestamps['execution_start'])/1000
                        if all(isinstance(timestamps.get(k),(int,float)) for k in ('execution_start','execution_success')) else 'UNKNOWN')
                    result={'job_id':'COMFY-R003-'+tag,'status':'COMPLETED','at_utc':at,'prompt_id':prompt_id,
                            'submit_to_saved_readback_seconds':time.perf_counter()-job_start,'history_execution_seconds':execution_seconds,
                            'timing_scope':'Client wall includes WS/connect/submit, queue, execution, artifact copy and PNG readback. History duration uses server start/success timestamps if exposed.',
                            'observed_sampler_start':observed_sampler,
                            'server_peak_sampled_rss_bytes':peak_rss,'RSS_scope':'Process RSS sampled while awaiting events; not total system RAM or guaranteed instantaneous peak.',
                            'artifact_relative_to_lab':artifact.relative_to(LAB).as_posix(),'raw_sha256':sha(job/'raw.png'),
                            'source_bytes_match':sha(artifact)==sha(job/'raw.png'),'size':shape,'mode':mode,'extrema':extrema,
                            'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
            except Exception as error:
                if prompt_id:
                    await interrupt_owned(session,prompt_id)
                result={'job_id':'COMFY-R003-'+tag,'status':'FAILED','at_utc':at,'prompt_id':prompt_id,'error':repr(error),
                        'observed_sampler_start':observed_sampler,'wall_seconds':time.perf_counter()-job_start,
                        'server_peak_sampled_rss_bytes':peak_rss,'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
            write(job/'events.json',events);write(job/'result.json',result);results.append(result)
            print(json.dumps(result,ensure_ascii=False),flush=True)
            if result['status']!='COMPLETED':break
    write(HERE/'execution-summary.json',{'jobs':results,'graph_submission_attempts':len(results),
        'accepted_graph_submissions':sum(bool(x['prompt_id']) for x in results),'completed_jobs':sum(x['status']=='COMPLETED' for x in results),
        'returned_PNGs':sum((HERE/'jobs'/tag/'raw.png').exists() for tag in ('A01','A02')),
        'sampler_start_observations':sum(x['observed_sampler_start'] for x in results),'automatic_retries':0,
        'batch_wall_seconds':time.perf_counter()-started,'owner_acceptances':0,'gpt_builtin_calls':0,'OpenAI_API_calls':0})

if __name__=='__main__':asyncio.run(main())
