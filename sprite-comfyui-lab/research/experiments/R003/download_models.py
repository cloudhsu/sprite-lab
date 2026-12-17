"""Download only three revision/hash-bound SDXS weights; never submit a graph."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import time
import urllib.request

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[2]
MODEL = LAB / 'runtime/ComfyUI/models'
source = next(x for x in json.loads((HERE/'candidate-sources.json').read_bytes()) if x['repo']=='IDKiro/sdxs-512-dreamshaper')
targets = {
    'unet/diffusion_pytorch_model.safetensors': MODEL/'diffusion_models/SDXS-dreamshaper-original.safetensors',
    'text_encoder/model.safetensors': MODEL/'text_encoders/SDXS-CLIP-L-original.safetensors',
    'vae/diffusion_pytorch_model.safetensors': MODEL/'vae/SDXS-TAESD-diffusers-original.safetensors',
}
records = []
for name, destination in targets.items():
    row = next(x for x in source['files'] if x['path']==name)
    destination.parent.mkdir(parents=True, exist_ok=True)
    url = 'https://huggingface.co/'+source['repo']+'/resolve/'+source['revision']+'/'+name
    if destination.exists(): raise ValueError('Fresh destination required: '+str(destination))
    start = time.perf_counter()
    size = 0
    digest = hashlib.sha256()
    partial = destination.with_suffix('.partial')
    try:
        with urllib.request.urlopen(url, timeout=60) as response, partial.open('xb') as stream:
            while chunk := response.read(4*1024*1024):
                size += len(chunk)
                if size > row['bytes'] or time.perf_counter()-start>1200:
                    raise RuntimeError('Download byte/time budget exceeded')
                digest.update(chunk); stream.write(chunk)
        if size != row['bytes'] or digest.hexdigest()!=row['sha256']:
            raise ValueError('Source size/hash mismatch')
        partial.rename(destination)
        record = {'status':'VERIFIED', 'source':url, 'revision':source['revision'], 'path':destination.relative_to(LAB).as_posix(),
                  'bytes':size, 'sha256':digest.hexdigest(), 'wall_seconds':time.perf_counter()-start}
    except Exception as error:
        record = {'status':'FAILED', 'source':url, 'bytes_received':size, 'wall_seconds':time.perf_counter()-start, 'error':repr(error)}
    records.append(record)
    print(json.dumps(record), flush=True)
    if record['status']=='FAILED': break
data = {'recorded_at_utc':datetime.now(timezone.utc).isoformat(), 'repo':source['repo'], 'revision':source['revision'],
        'license_from_source_card':source['declared_license'], 'files':records, 'model_calls':0,
        'status':'VERIFIED' if len(records)==3 and all(x['status']=='VERIFIED' for x in records) else 'FAILED'}
with (HERE/'model-download.json').open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(data,stream,ensure_ascii=False,indent=2); stream.write('\n')
raise SystemExit(0 if data['status']=='VERIFIED' else 1)
