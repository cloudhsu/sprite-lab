"""Two reviewed CPU jobs: immutable parsed payloads, owned UUIDs and exact PNGs."""
from pathlib import Path
from datetime import datetime,timezone
from io import BytesIO
import asyncio
import hashlib
import json
import time
import uuid
import aiohttp
import psutil
from PIL import Image

HERE=Path(__file__).resolve().parent
LAB=HERE.parents[2];ROOT=LAB.parent
SERVER='http://127.0.0.1:8188'
def sha(path):
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        while chunk:=stream.read(4*1024*1024):digest.update(chunk)
    return digest.hexdigest()
def write(path,data):
    with path.open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,ensure_ascii=False,indent=2);stream.write('\n')
def load_bound_json(path,digest):
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('Bound JSON changed '+str(path))
    return json.loads(raw)
def is_own_sampler_event(event,prompt_id):
    return event.get('type')=='executing' and event.get('data',{}).get('prompt_id')==prompt_id and str(event.get('data',{}).get('node'))=='3'
async def interrupt_owned(session,prompt_id):
    await session.post(SERVER+'/interrupt',json={'prompt_id':prompt_id})
    await session.post(SERVER+'/queue',json={'delete':[prompt_id]})

async def main():
    preflight=json.loads((HERE/'preflight-v2.json').read_bytes())
    review=json.loads((HERE/'astra-preflight-v2.json').read_bytes())
    if review.get('status')!='APPROVED_BOUNDED_TRIAL' or review.get('preflight_sha256')!=sha(HERE/'preflight-v2.json'):
        raise ValueError('Missing exact original-Astra approval')
    frozen={}
    for relative,digest in preflight['sha256'].items():
        path=ROOT/relative
        if path.name in ('api-prompt.json','ui-workflow.json','planned-jobs-v2.json','contract.json'):
            frozen[path]=load_bound_json(path,digest)
        elif sha(path)!=digest:raise ValueError('Bound input changed '+relative)
    contract=frozen[HERE/'contract.json'];budget=contract['budgets']
    planned=frozen[HERE/'planned-jobs-v2.json']
    process=psutil.Process(json.loads((LAB/'runtime/comfy-server.json').read_bytes())['pid'])
    if not any(str((LAB/'runtime/ComfyUI/main.py').resolve()).lower()==str(Path(x).resolve()).lower() for x in process.cmdline() if x.endswith('main.py')):
        raise ValueError('Server process identity mismatch')
    for tag in ('A01','A02'):
        if any((HERE/'jobs'/tag/name).exists() for name in ('started.json','raw.png')):raise ValueError('No rerun/overwrite')
    results=[];batch_start=time.perf_counter()
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
        stats=await(await session.get(SERVER+'/system_stats')).json()
        if stats['system']['comfyui_version']!='0.49.0' or [x['type'] for x in stats['devices']]!=['cpu']:
            raise ValueError('Unexpected live version/backend')
        for tag in ('A01','A02'):
            job=HERE/'jobs'/tag;request_id=planned[tag];client_id=str(uuid.uuid4())
            queue=await(await session.get(SERVER+'/queue')).json()
            if queue['queue_running'] or queue['queue_pending']:raise ValueError('Foreign/old queue present')
            peak_rss=process.memory_info().rss
            events=[];observed_sampler=False;cached_sampler=False;attempted=False;acknowledged=False
            image_saved=False;image_decoded=False;cleanup_error=None;began=time.perf_counter()
            at=datetime.now(timezone.utc).isoformat()
            write(job/'started.json',{'at_utc':at,'requested_prompt_id':request_id,'api_prompt_sha256':sha(job/'api-prompt.json'),'automatic_retry':False})
            try:
                async with asyncio.timeout(budget['per_job_wall_seconds']):
                    if peak_rss>budget['server_rss_bytes']:raise RuntimeError('RSS over budget before POST')
                    async with session.ws_connect(SERVER+'/ws?clientId='+client_id) as ws:
                        payload={'prompt':frozen[job/'api-prompt.json'],'prompt_id':request_id,'client_id':client_id,
                                 'extra_data':{'extra_pnginfo':{'workflow':frozen[job/'ui-workflow.json']}}}
                        write(job/'request.json',payload)
                        attempted=True
                        response=await session.post(SERVER+'/prompt',json=payload)
                        accepted=await response.json()
                        write(job/'submission.json',{'HTTP_status':response.status,'body':accepted,'requested_prompt_id':request_id})
                        if response.status!=200 or accepted.get('prompt_id')!=request_id:raise ValueError('Graph rejected or response UUID mismatch')
                        acknowledged=True
                        while True:
                            rss=process.memory_info().rss;peak_rss=max(peak_rss,rss)
                            if rss>budget['server_rss_bytes']:raise RuntimeError('Observed RSS budget exceeded')
                            try:
                                message=await ws.receive(timeout=0.5)
                                if message.type==aiohttp.WSMsgType.TEXT:
                                    event=json.loads(message.data);event['observed_wall_seconds']=time.perf_counter()-began
                                    events.append(event)
                                    own=event.get('data',{}).get('prompt_id')==request_id
                                    if is_own_sampler_event(event,request_id):observed_sampler=True
                                    if own and event.get('type')=='execution_cached' and '3' in [str(x) for x in event.get('data',{}).get('nodes',[])]:cached_sampler=True
                                    if own and event.get('type') in ('execution_error','execution_interrupted'):raise RuntimeError(json.dumps(event))
                                elif message.type==aiohttp.WSMsgType.BINARY:
                                    events.append({'type':'preview_binary','bytes':len(message.data),'observed_wall_seconds':time.perf_counter()-began})
                                elif message.type in (aiohttp.WSMsgType.CLOSE,aiohttp.WSMsgType.CLOSED,aiohttp.WSMsgType.ERROR):raise RuntimeError('WebSocket closed')
                            except asyncio.TimeoutError:pass
                            history=await(await session.get(SERVER+'/history/'+request_id)).json()
                            if request_id in history:break
                        write(job/'history.json',history)
                        entry=history[request_id]
                        if entry['status']['status_str']!='success':raise RuntimeError('Execution did not succeed')
                        images=entry.get('outputs',{}).get('9',{}).get('images',[])
                        if len(images)!=1 or images[0]['type']!='output':raise ValueError('Expected one SaveImage output')
                        source=images[0];directory=(LAB/'runtime/ComfyUI/output').resolve()
                        artifact=(directory/source.get('subfolder','')/source['filename']).resolve()
                        if not artifact.is_relative_to(directory) or not artifact.name.startswith('COMFY-R003-SDXS-'+tag):raise ValueError('Unexpected artifact namespace')
                        raw=artifact.read_bytes();digest=hashlib.sha256(raw).hexdigest()
                        with (job/'raw.png').open('xb') as stream:stream.write(raw)
                        image_saved=True
                        if sha(job/'raw.png')!=digest:raise ValueError('Raw byte-copy mismatch')
                        with Image.open(BytesIO(raw)) as png:
                            png.load();image_decoded=True
                            fmt=png.format;mode=png.mode;size=list(png.size);extrema=png.getextrema()
                        if fmt!='PNG' or mode not in ('RGB','RGBA') or size!=[512,512]:raise ValueError('Unexpected PNG format/mode/dimensions')
                        if not observed_sampler or cached_sampler:raise ValueError('Saved output without confirmed fresh owned sampler event')
                        timestamps={kind:detail.get('timestamp') for kind,detail in entry['status'].get('messages',[]) if isinstance(detail,dict)}
                        execution_seconds=((timestamps['execution_success']-timestamps['execution_start'])/1000
                            if all(isinstance(timestamps.get(k),(int,float)) for k in ('execution_start','execution_success')) else 'UNKNOWN')
                        result={'status':'COMPLETED','raw_sha256':digest,'source_bytes_match':True,'format':fmt,'mode':mode,'size':size,'extrema':extrema,
                                'artifact_relative_to_lab':artifact.relative_to(LAB).as_posix(),'history_execution_seconds':execution_seconds,
                                'submit_to_saved_readback_seconds':time.perf_counter()-began,
                                'timing_scope':'Client wall includes WS/connect/submit, queue, execution, artifact copy and decode; server duration uses history timestamps.'}
            except Exception as error:
                if attempted:
                    try:await interrupt_owned(session,request_id)
                    except Exception as cleanup:cleanup_error=repr(cleanup)
                result={'status':'FAILED','error':repr(error),'cleanup_error':cleanup_error,'wall_seconds':time.perf_counter()-began}
            result.update(job_id='COMFY-R003-'+tag,at_utc=at,prompt_id=request_id,graph_submission_attempted=attempted,
                          server_acknowledged=acknowledged,server_acceptance='ACKNOWLEDGED' if acknowledged else ('UNKNOWN' if attempted else 'NOT_SUBMITTED'),
                          image_saved=image_saved,image_decoded=image_decoded,observed_sampler_start=observed_sampler,observed_sampler_cached=cached_sampler,
                          server_peak_sampled_rss_bytes=peak_rss,RSS_scope='Process RSS sampled, not instantaneous guaranteed peak or full system RAM.',
                          owner_review={'status':'NOT_REVIEWED','label':'作者尚未驗收'})
            write(job/'events.json',events);write(job/'result.json',result);results.append(result)
            print(json.dumps(result,ensure_ascii=False),flush=True)
            if result['status']!='COMPLETED':break
    write(HERE/'execution-summary.json',{'jobs':results,'graph_submission_attempts':sum(x['graph_submission_attempted'] for x in results),
          'accepted_graph_submissions':sum(x['server_acknowledged'] for x in results),'completed_jobs':sum(x['status']=='COMPLETED' for x in results),
          'returned_PNGs':sum(x['image_saved'] for x in results),'decoded_images':sum(x['image_decoded'] for x in results),
          'sampler_start_observations':sum(x['observed_sampler_start'] for x in results),'automatic_retries':0,
          'batch_wall_seconds':time.perf_counter()-batch_start,'owner_acceptances':0,'gpt_builtin_calls':0,'OpenAI_API_calls':0})
    return len(results)==2 and all(x['status']=='COMPLETED' for x in results)

if __name__=='__main__':raise SystemExit(0 if asyncio.run(main()) else 1)
