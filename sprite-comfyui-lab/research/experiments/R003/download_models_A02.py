"""Bounded range download; retain A01 prefix, verify complete official hashes."""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import time
import urllib.request

HERE=Path(__file__).resolve().parent
LAB=HERE.parents[2]
MODELS=LAB/'runtime/ComfyUI/models'
source=next(x for x in json.loads((HERE/'candidate-sources.json').read_bytes()) if x['repo']=='IDKiro/sdxs-512-dreamshaper')
targets={'unet/diffusion_pytorch_model.safetensors':MODELS/'diffusion_models/SDXS-dreamshaper-original.safetensors',
         'text_encoder/model.safetensors':MODELS/'text_encoders/SDXS-CLIP-L-original.safetensors',
         'vae/diffusion_pytorch_model.safetensors':MODELS/'vae/SDXS-TAESD-diffusers-original.safetensors'}
cache=LAB/'runtime/R003/download-parts'
cache.mkdir(parents=True,exist_ok=False)
start=time.perf_counter()
tasks=[]
records=[]
prefixes={}
for name,dest in targets.items():
    row=next(x for x in source['files'] if x['path']==name)
    if dest.exists(): raise ValueError('Fresh original destination required')
    prefix=dest.with_suffix('.partial')
    length=prefix.stat().st_size if prefix.exists() else 0
    prefixes[name]=length
    for lo in range(length,row['bytes'],16*1024*1024):
        hi=min(row['bytes'],lo+16*1024*1024)-1
        tasks.append((name,lo,hi,cache/(name.split('/')[0]+'-'+str(lo)+'.part')))

def fetch(task):
    name,lo,hi,path=task
    url='https://huggingface.co/'+source['repo']+'/resolve/'+source['revision']+'/'+name
    request=urllib.request.Request(url,headers={'Range':f'bytes={lo}-{hi}'})
    began=time.perf_counter();n=0;digest=hashlib.sha256()
    try:
        with urllib.request.urlopen(request,timeout=60) as response,path.open('xb') as stream:
            if response.status!=206 or response.headers.get('Content-Range')!=f'bytes {lo}-{hi}/'+str(next(x['bytes'] for x in source['files'] if x['path']==name)):
                raise ValueError('Range response mismatch')
            while chunk:=response.read(1024*1024):
                if time.perf_counter()-start>1200: raise TimeoutError('Batch20-minute budget')
                n+=len(chunk)
                if n>hi-lo+1: raise ValueError('Range byte limit')
                digest.update(chunk);stream.write(chunk)
        if n!=hi-lo+1: raise ValueError('Short range')
        return {'name':name,'start':lo,'end':hi,'bytes':n,'sha256':digest.hexdigest(),'wall_seconds':time.perf_counter()-began,'status':'VERIFIED_RANGE'}
    except Exception as error:
        return {'name':name,'start':lo,'end':hi,'bytes_received':n,'wall_seconds':time.perf_counter()-began,'status':'FAILED','error':repr(error)}

with ThreadPoolExecutor(max_workers=8) as pool:
    for future in as_completed([pool.submit(fetch,t) for t in tasks]):
        record=future.result();records.append(record)
        with (cache/'progress.jsonl').open('a',encoding='utf-8') as stream: stream.write(json.dumps(record)+'\n')
        print(json.dumps({'completed_ranges':len(records),'total_ranges':len(tasks),'status':record['status'],'wall_seconds':round(time.perf_counter()-start,1)}),flush=True)
outputs=[]
if all(r['status']=='VERIFIED_RANGE' for r in records):
    for name,dest in targets.items():
        row=next(x for x in source['files'] if x['path']==name)
        dest.parent.mkdir(parents=True,exist_ok=True)
        joined=dest.with_suffix('.joined');digest=hashlib.sha256();n=0
        parts=([dest.with_suffix('.partial')] if prefixes[name] else [])+[t[3] for t in tasks if t[0]==name]
        with joined.open('xb') as out:
            for path in parts:
                with path.open('rb') as stream:
                    while chunk:=stream.read(4*1024*1024):digest.update(chunk);n+=len(chunk);out.write(chunk)
        if digest.hexdigest()!=row['sha256'] or n!=row['bytes']: raise ValueError('Complete official weight hash mismatch')
        joined.rename(dest)
        outputs.append({'source_file':name,'path':dest.relative_to(LAB).as_posix(),'bytes':n,'sha256':digest.hexdigest()})
data={'id':'R003-DOWNLOAD-A02','at_utc':datetime.now(timezone.utc).isoformat(),'repo':source['repo'],'revision':source['revision'],
      'license_from_card':source['declared_license'],'A01_interrupted_for_slow_single_connection':True,'retained_A01_prefix_bytes':prefixes,
      'max_parallel_connections':8,'automatic_retries':0,'range_requests':records,'files':outputs,
      'wall_seconds':time.perf_counter()-start,'model_calls':0,'status':'VERIFIED' if len(outputs)==3 else 'FAILED'}
with (HERE/'model-download-A02.json').open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,ensure_ascii=False,indent=2);stream.write('\n')
print(json.dumps({'status':data['status'],'files':len(outputs),'wall_seconds':data['wall_seconds']}),flush=True)
raise SystemExit(0 if len(outputs)==3 else 1)
