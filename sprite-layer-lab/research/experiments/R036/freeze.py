"""Freeze actual R036 sources, reviews and mechanical checks; no art promotion."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import subprocess

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    assert not (BASE/'checkpoints/C001').exists()
    baseline='920bee1ead0e932caaa5804dca27340fee997203'
    names=subprocess.check_output(['git','ls-tree','-rz','--name-only',baseline,'--','sprite-layer-lab/devlogs'],cwd=ROOT).split(b'\0')
    names=[n.decode('utf-8') for n in names if n and n.lower().endswith((b'.txt',b'.png'))]
    assert len(names)==302
    request=b''.join((baseline+':'+n+'\n').encode() for n in names)
    payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=request)
    offset=0
    for name in names:
        end=payload.index(b'\n',offset);header=payload[offset:end].split();assert header[1]==b'blob'
        size=int(header[2]);data=payload[end+1:end+1+size]
        assert hashlib.sha256(data).hexdigest()==sha(ROOT/name),name
        offset=end+size+2
    assert offset==len(payload)
    old=[]
    for n in range(17,36):
        r=BASE.parent/f'R{n:03d}';p=r/'checkpoints/C001/inventory.json';inv=read(p)
        for row in inv['files']:assert sha(r/row['path'])==row['sha256'],(r.name,row['path'])
        old.append({'round':r.name,'files':len(inv['files']),'inventory_sha256':sha(p)})
    save(BASE/'checks/preservation.json',{'status':'PASS','baseline_commit':baseline,'prior_public_TXT_PNG_equal':301,'extra_root_TXT_equal':1,'frozen_inventories':old})
    browser=read(BASE/'checks/viewer-browser.json');assert browser['status']=='PASS' and browser['prior_catalog_versions_identical']==93
    assert read(BASE/'checks/preflight-unit-result.json')['exit_code']==0
    testlog=(BASE/'checks/preflight-unit.stderr.log').read_text('utf-8');assert 'Ran 116 tests' in testlog and 'OK' in testlog
    replay=list((BASE/'checks').glob('replay-*/replay.json'));assert len(replay)==1
    assert read(replay[0])['status']=='PASS' and len(read(replay[0])['outputs'])==14
    fixed=read(BASE/'contracts/trial-v1.json')['fixed_inputs']
    snapshots=[]
    for row in fixed:
        assert sha(APP/row['copy'])==row['sha256'],row['copy']
        current=sha(APP/row['source'])
        if current!=row['sha256']:
            assert row['source'] in ['METHOD.md','runtime/generation-hold.json']
            snapshots.append({'source':row['source'],'historical_snapshot_sha256':row['sha256'],'live_after_sha256':current})
    for group in ['A','B']:
        receipt=read(BASE/f'checks/{group}-full-artifact-path.json')
        raw=BASE/f'attempts/R036-SE-F03-CONTACT-{group}-A01/raw.png'
        assert receipt['original_and_raw_bytes_equal'] and receipt['raw_sha256']==sha(raw)
        assert Path(receipt['actual_source_full_path']).read_bytes()==raw.read_bytes()
    hold=read(BASE/'contracts/hold-close-receipt.json')
    assert hold['active'] and hold['remaining_image_call_budget']==0 and hold['original_unrelated_bytes_preserved']
    assert hold['current_runtime_sha256']==sha(APP/'runtime/generation-hold.json')
    assert sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-after-0.26.snapshot.md')
    shutil.copyfile(ROOT/'tests/test_r036_contact_window.py',BASE/'checks/test-r036.snapshot.py')
    save(BASE/'checks/final-validation.json',{'status':'PASS','standard_tests':116,'exact_replay_outputs':14,'original_native_calls':2,
         'source_snapshots_preserved':len(fixed),'legitimate_live_after_changes':snapshots,'hold_active_remaining_budget':0,
         'prior_catalog_versions_equal':93,'prior_public_files_equal':301,'prior_frozen_inventories_equal':19,
         'new_source_windows':2,'A':'REJECTED','B':'LOCAL_VISUAL_SUPPORT_GEOMETRY_UNKNOWN','new_final_characters':0,
         'new_animations':0,'method_used':'0.25','method_after':'0.26','owner_acceptance':'NOT_REVIEWED'})
    cp=BASE/'checkpoints/C001';cp.mkdir(parents=True)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(cp/'inventory.json',{'id':'R036-C001','status':'FROZEN_A_REJECTED_B_LOCAL_CANDIDATE_GEOMETRY_UNKNOWN',
         'recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.25','method_after':'0.26','image_calls':2,
         'new_final_frames':0,'owner_acceptance':'NOT_REVIEWED','files':files,'corrections':'Append amendments, never rewrite frozen sources'})
    print(json.dumps({'status':'FROZEN','source_files':len(files),'inventory_sha256':sha(cp/'inventory.json')}))


if __name__=='__main__':main()
