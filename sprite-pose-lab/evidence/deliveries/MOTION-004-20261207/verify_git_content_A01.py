"""Verify this stage inventory and retained whole-Lab source/candidate bytes in one batch."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[4]
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(ref,path):
    return json.loads(subprocess.run(['git','show',ref+':'+path],cwd=ROOT,check=True,capture_output=True).stdout)
def verify(ref):
    base='evidence/distillations/SL-D001/'
    sources=read(ref,base+'SOURCES.json')['sources'];candidates=read(ref,base+'CROSSWALK.json')['candidates']
    s=read(ref,base+'SOURCE-SUPPLEMENT-A01.json')
    inv=read(ref,'sprite-pose-lab/evidence/deliveries/MOTION-004-20261207/staging-inventory.json')
    expected={}
    for r in sources+candidates+inv['files']+[{'path':s['source_path'],'sha256':s['source_sha256']}]:
        name=r['path'];p=PurePosixPath(name)
        if p.is_absolute()or'..'in p.parts or any(c in name for c in '\r\n\0'):raise ValueError('Invalid manifest path')
        if name in expected and expected[name]!=r['sha256']:raise ValueError('Conflicting expectations')
        expected[name]=r['sha256']
    data=subprocess.run(['git','cat-file','--batch'],cwd=ROOT,input=b''.join((ref+':'+n+'\n').encode()for n in expected),check=True,capture_output=True).stdout
    pos=0
    for name,digest in expected.items():
        end=data.index(b'\n',pos);header=data[pos:end].split()
        if len(header)!=3 or header[1]!=b'blob':raise ValueError('Missing/nonblob: '+name)
        size=int(header[2]);b=data[end+1:end+1+size]
        if sha(b)!=digest:raise ValueError('Git bytes differ: '+name)
        pos=end+2+size
    if pos!=len(data):raise ValueError('Unexpected batch output')
    value={'status':'PASS_GIT_TREE_CONTENT','ref':ref or'INDEX','primary_sources':len(sources),'supplemental_sources':1,
           'candidates':len(candidates),'owned_files':len(inv['files']),'distinct_blobs_checked':len(expected)}
    print(json.dumps(value));return value
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--ref',default='HEAD');verify(p.parse_args().ref)
