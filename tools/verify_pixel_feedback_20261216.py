"""Readback of the bound owner event and its current projection; no generation."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'sprite-pixel-lab/research/reviews/OWNER-20261216-01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def local():
    before=json.loads((BASE/'before.json').read_bytes())
    for row in before['protected_files']:
        if sha(ROOT/row['path'])!=row['sha256']:raise ValueError('Changed protected file: '+row['path'])
    decision=json.loads((BASE/'decision.json').read_bytes())
    for row in decision['accepted']+decision['rejected']+decision['not_reviewed']+[decision['source_report']]:
        if sha(ROOT/row['path'])!=row['sha256']:raise ValueError('Changed bound source')
    catalog=ROOT/'sprite-pixel-lab/viewer/experiment-catalog.json'
    case=next(c for c in json.loads(catalog.read_bytes())['cases']if c['id']=='R009')
    expected={'1-raw':'NOT_REVIEWED','1-BOX':'REJECTED','2-raw':'NOT_REVIEWED','2-BOX':'NOT_REVIEWED'}
    if {c['id']:c['panels'][1]['owner_status']for c in case['choices']}!=expected:raise ValueError('Overextended owner review scope')
    for choice in case['choices']:
        if choice['panels'][0]['owner_status']!='ACCEPTED':raise ValueError('Accepted baseline changed')
    box=next(c['panels'][1]for c in case['choices']if c['id']=='1-BOX')
    if not all(v in box['note']for v in ['頭髮','鞋子','手']):raise ValueError('Missing owner reasons')
    record={'status':'PASS','protected_files_unchanged':len(before['protected_files']),
        'R009_current_owner_scope':expected,'catalog_sha256':sha(catalog),
        'decision_sha256':sha(BASE/'decision.json'),'new_image_calls':0,'frozen_images_or_author_copy_rewritten':False}
    with (BASE/'checks/final-readback.json').open('x',encoding='utf-8')as stream:stream.write(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':'PASS','protected_files_unchanged':len(before['protected_files']),'owner_scope_verified':True}))

def remote():
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    remote_head=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],cwd=ROOT,text=True).split()[0]
    if head!=remote_head:raise ValueError('Remote main mismatch')
    paths=[BASE/'user-feedback.txt',BASE/'decision.json',BASE/'astra-review.json',ROOT/'sprite-pixel-lab/research/reviews/index.json',ROOT/'sprite-pixel-lab/viewer/experiment-catalog.json',ROOT/'sprite-pixel-lab/research/experiments/R009/amendments/OWNER-REVIEW-20261216-A01.json']
    for path in paths:
        if subprocess.check_output(['git','show','origin/main:'+path.relative_to(ROOT).as_posix()],cwd=ROOT)!=path.read_bytes():raise ValueError('Remote bytes differ')
    print(json.dumps({'remote_main':head,'remote_files_byte_verified':len(paths)}))

if __name__=='__main__':remote()if'--remote'in sys.argv else local()
