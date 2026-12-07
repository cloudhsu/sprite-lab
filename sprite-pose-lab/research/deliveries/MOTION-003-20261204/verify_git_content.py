"""Verify bound sources and generalized candidates directly from index/commit blobs."""
from pathlib import Path
import argparse,hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[4]
sha=lambda b:hashlib.sha256(b).hexdigest()
def blob(ref,path):
    return subprocess.run(['git','show',ref+(':'if ref else':')+path],cwd=ROOT,check=True,capture_output=True).stdout
def read(ref,path):return json.loads(blob(ref,path))
def verify(ref):
    group='evidence/distillations/SL-D001/'
    sources=read(ref,group+'SOURCES.json')['sources']
    for r in sources:
        if sha(blob(ref,r['path']))!=r['sha256']:raise ValueError('Bound source missing/changed in tree: '+r['path'])
    supplement=read(ref,group+'SOURCE-SUPPLEMENT-A01.json')
    if sha(blob(ref,supplement['source_path']))!=supplement['source_sha256']:raise ValueError('Supplement changed in tree')
    candidates=read(ref,group+'CROSSWALK.json')['candidates']
    for r in candidates:
        if sha(blob(ref,r['path']))!=r['sha256']:raise ValueError('Candidate changed in tree')
    inventory=read(ref,'sprite-pose-lab/evidence/deliveries/MOTION-003-20261204/staging-inventory.json')
    for r in inventory['files']:
        if sha(blob(ref,r['path']))!=r['sha256']:raise ValueError('Owned staged byte mismatch: '+r['path'])
    print(json.dumps({'status':'PASS_GIT_TREE_CONTENT','ref':ref or'INDEX','primary_sources':len(sources),
       'supplemental_sources':1,'candidates':len(candidates),'owned_files':len(inventory['files'])},ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--ref',default='');verify(p.parse_args().ref)
