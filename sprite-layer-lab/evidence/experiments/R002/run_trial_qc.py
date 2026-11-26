"""Run the existing Skill checker unchanged; preserve every flag and log."""
from pathlib import Path
import subprocess,sys,json,hashlib,time
from datetime import datetime,timezone
root=Path(__file__).resolve().parent
checker=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-art-pipeline\scripts\check_sprite_crop_integrity.py')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for version in sys.argv[1:]:
    dest=root/'checks'/version;dest.mkdir(exist_ok=False)
    files=sorted((root/'composites'/version).glob('NW-F??.png'));assert len(files)==8
    results=[]
    for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe','sequence-qc']:
        command=[sys.executable,str(checker),mode,*map(str,files)]
        if mode=='sequence-qc':command.append('--reject-edge-touch')
        start=time.monotonic();result=subprocess.run(command,capture_output=True)
        (dest/f'{mode}.stdout.txt').write_bytes(result.stdout)
        (dest/f'{mode}.stderr.txt').write_bytes(result.stderr)
        results.append({'mode':mode,'command':command,'exit_code':result.returncode,'elapsed_seconds':round(time.monotonic()-start,3),'tool_status':'NO_FLAGS' if result.returncode==0 else 'FLAGGED_REQUIRES_INTERPRETATION','stdout':f'{mode}.stdout.txt','stderr':f'{mode}.stderr.txt'})
        print(json.dumps({'version':version,'mode':mode,'exit_code':result.returncode}),flush=True)
    value={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'checker_path':str(checker),'checker_sha256':sha(checker),'files':[{'path':p.relative_to(root).as_posix(),'sha256':sha(p)} for p in files],'runs':results,'scope_limit':'Mechanical heuristics only. Flags are retained, not silently changed to PASS. Anatomy, handedness, body-side depth and visual acceptance require separate source/visual review.'}
    with (dest/'execution.json').open('x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2)
