"""Freeze/verify round inventories without rewriting experimental evidence."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime,timezone
import argparse
import hashlib
import json

APP=relocate(Path(__file__)).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def freeze(round_id):
    base=relocate(APP/'evidence/experiments'/round_id);assert base.is_dir() and round_id.startswith('R') and round_id[1:].isdigit()
    checkpoint=base/'checkpoints/C001';assert not checkpoint.exists(),'Never replace a checkpoint'
    files=sorted(p for p in base.rglob('*')if p.is_file() and '__pycache__'not in p.parts and 'checkpoints'not in p.relative_to(base).parts)
    rows=[{'path':lab_relative(p, base).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}for p in files]
    checkpoint.mkdir(parents=True);inventory=checkpoint/'inventory.json';inventory.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    manifest={'id':f'POSE-{round_id}-C001','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'inventory_sha256':sha(inventory),'files':len(rows),'bytes':sum(r['bytes']for r in rows),'policy':'Frozen source, raw, failures, intermediate exports and checks; corrections append outside this checkpoint. No claim of owner acceptance.'}
    (checkpoint/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');return manifest


def verify(round_id):
    base=relocate(APP/'evidence/experiments'/round_id);cp=base/'checkpoints/C001';m=json.loads((cp/'manifest.json').read_text(encoding='utf-8'));assert sha(cp/'inventory.json')==m['inventory_sha256']
    rows=json.loads((cp/'inventory.json').read_text(encoding='utf-8'))
    for r in rows:
        path=relocate(base/r['path']).resolve();assert lab_contains(path, relocate(base).resolve()) and sha(path)==r['sha256'] and path.stat().st_size==r['bytes'],r['path']
    return {'round':round_id,'verified_files':len(rows),'inventory_sha256':m['inventory_sha256']}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--round',required=True);p.add_argument('--verify',action='store_true');a=p.parse_args();print(json.dumps(verify(a.round)if a.verify else freeze(a.round)))
