"""R040 bounded model comparison via the unchanged imagegen CLI, existing Luna only."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import re
import subprocess
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8',newline='\n') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def now():
    return datetime.now(timezone.utc).isoformat()


def run():
    packet_path=HERE/'packet-v2.json'
    packet_bytes=packet_path.read_bytes()
    approved_hash=hashlib.sha256(packet_bytes).hexdigest()
    packet=json.loads(packet_bytes)
    review=json.loads((HERE/'reviews/preflight.json').read_bytes())
    if review['status']!='APPROVED' or review['packet_sha256']!=approved_hash:
        raise ValueError('Exact Astra packet approval required')
    if packet['invocation_budget']!=12 or len(packet['jobs'])!=12:
        raise ValueError('Unexpected budget')
    for row in packet['bound_inputs']:
        if sha(Path(row['path']))!=row['sha256']:
            raise ValueError('Changed input: '+row['path'])
    hold_path=Path(packet['parent_hold_path'])
    original_hold=hold_path.read_bytes()
    if hashlib.sha256(original_hold).hexdigest()!=packet['parent_hold_sha256']:
        raise ValueError('Parent hold changed')
    hold=json.loads(original_hold)
    if not hold.get('active'):
        raise ValueError('Parent hold must remain active')
    destinations=[]
    for job in packet['jobs']:
        folder=Path(job['folder']).resolve()
        if folder.parent!=(HERE/'attempts').resolve() or folder.name!=job['job_id']:
            raise ValueError('Destination outside bounded attempt')
        if job['model'] not in {'gpt-image-2.6-sunburst','gpt-image-2.6-flare'}:
            raise ValueError('Unreviewed model')
        if Path(job['command'][0])!=Path(packet['python']) or Path(job['command'][4])!=Path(packet['cli']):
            raise ValueError('Unexpected CLI entry')
        if job['command'][-2]!='--out' or Path(job['command'][-1]).resolve()!=folder/'raw.png':
            raise ValueError('Command destination mismatch')
        if any((folder/name).exists() for name in ('claim.json','raw.png','stdout.txt','stderr.txt','result.json')):
            raise FileExistsError('Existing candidate or execution record')
        destinations.append(folder)
    if any((HERE/name).exists() for name in ('batch-claim.json','batch-result.json','lease.json','execution-error.json')):
        raise FileExistsError('Existing batch; no automatic resume/retry')
    save(HERE/'batch-claim.json',{'started_at_utc':now(),'packet_sha256':approved_hash,'executor':'existing Luna session'})
    secret='';env=None;leased=None;rows=[];start=time.perf_counter()

    def redact(text):
        return re.sub(r'sk-[A-Za-z0-9_.-]{8,}','[REDACTED]',text.replace(secret,'[REDACTED]') if secret else text)

    try:
        secret=Path(packet['credential_file']).read_text('utf-8-sig').strip()
        if secret.startswith('OPENAI_API_KEY='):
            secret=secret.split('=',1)[1].strip().strip('\"\'')
        if not secret.startswith('sk-') or any(c.isspace() for c in secret):
            raise ValueError('Invalid external credential format')
        for job in packet['jobs']:
            hold.setdefault('allowed_trial_jobs',{})[job['job_id']]={'preflight':str(packet_path),
                'preflight_sha256':approved_hash,'scope':'One exact CLI reference-conditioned character candidate; no retry'}
        leased=(json.dumps(hold,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
        if hold_path.read_bytes()!=original_hold:
            raise ValueError('Concurrent hold change before lease')
        hold_path.write_bytes(leased)
        save(HERE/'lease.json',{'active':True,'before_sha256':hashlib.sha256(original_hold).hexdigest(),
                              'leased_sha256':hashlib.sha256(leased).hexdigest(),'jobs':len(packet['jobs'])})
        env=os.environ.copy();env['OPENAI_API_KEY']=secret
        env.pop('OPENAI_BASE_URL',None);env['PYTHONDONTWRITEBYTECODE']='1'
        for job,folder in zip(packet['jobs'],destinations):
            if packet_path.read_bytes()!=packet_bytes:
                raise ValueError('Approved packet changed before dispatch')
            for row in packet['bound_inputs']:
                if sha(Path(row['path']))!=row['sha256']:
                    raise ValueError('Bound input changed before next invocation')
            if hold_path.read_bytes()!=leased:
                raise ValueError('Concurrent hold change; stop batch')
            save(folder/'claim.json',{'job_id':job['job_id'],'started_at_utc':now(),'packet_sha256':approved_hash})
            result={'job_id':job['job_id'],'case':job['case'],'replicate':job['replicate'],
                    'requested_model':job['model'],'provider_returned_model':'UNKNOWN',
                    'started_at_utc':now(),'cli_invocations':1,'http_attempts':'UNKNOWN',
                    'sdk_retry_policy':'SDK default; no orchestrator retries',
                    'usage_tokens':None,'actual_cost_usd':None,'api_request_id':'UNKNOWN',
                    'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
            stamp=time.perf_counter()
            try:
                child=subprocess.run(job['command'],cwd=ROOT,env=env,capture_output=True,text=True,
                                     encoding='utf-8',errors='replace',timeout=300)
                stdout,stderr=redact(child.stdout),redact(child.stderr)
                with (folder/'stdout.txt').open('x',encoding='utf-8') as stream:stream.write(stdout)
                with (folder/'stderr.txt').open('x',encoding='utf-8') as stream:stream.write(stderr)
                result['exit_code']=child.returncode
                match=re.search(r'Edit completed in ([\d.]+)s',stderr)
                result['cli_reported_edit_seconds']=float(match[1]) if match else None
                output=folder/'raw.png'
                if output.is_file():
                    from PIL import Image
                    with Image.open(output) as image:
                        image.load()
                        result['output']={'sha256':sha(output),'size':list(image.size),'format':image.format,
                                          'mode':image.mode,'alpha_extrema':list(image.convert('RGBA').getchannel('A').getextrema())}
                    result['status']=('IMAGE_FORMAT_CHECK_FAILED' if result['output']['format']!='PNG' else ('API_IMAGE_RETURNED' if child.returncode==0 else 'API_ERROR_WITH_ARTIFACT'))
                else:
                    result['status']='API_CALL_FAILED' if child.returncode else 'NO_IMAGE_RETURNED'
            except Exception as error:
                result.update(status='EXECUTION_ERROR',error=redact(str(error)))
            result.update(completed_at_utc=now(),elapsed_wall_seconds=round(time.perf_counter()-stamp,3))
            save(folder/'result.json',result);rows.append(result)
            print(json.dumps({'job_id':job['job_id'],'status':result['status'],'elapsed_wall_seconds':result['elapsed_wall_seconds']}),flush=True)
            if result['status']!='API_IMAGE_RETURNED':
                break  # Access/moderation/timeout failures stop the batch; no substitutions.
    except Exception as error:
        save(HERE/'execution-error.json',{'error':redact(str(error)),'completed_at_utc':now()})
    finally:
        if env is not None:env.pop('OPENAI_API_KEY',None)
        if leased is not None and hold_path.read_bytes()==leased:
            hold_path.write_bytes(original_hold)
        save(HERE/'batch-result.json',{'jobs_budgeted':12,'jobs_executed':len(rows),
             'image_returns':sum(r['status']=='API_IMAGE_RETURNED' for r in rows),
             'elapsed_wall_seconds':round(time.perf_counter()-start,3),
             'parent_hold_restored_exactly':hold_path.read_bytes()==original_hold,
             'unexecuted_jobs':[j['job_id'] for j in packet['jobs'][len(rows):]],
             'results':[r['job_id'] for r in rows]})


if __name__=='__main__':
    run()
