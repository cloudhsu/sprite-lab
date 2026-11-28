"""Root owns only current delivery docs/projections and the prior remote proof."""
from pathlib import Path
import json,subprocess,hashlib
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];APP=ROOT/'sprite-layer-lab'
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
parent='333811d90ceb69a92fb5b6d80cf398cfd23a0b08';assert git('branch','--show-current').strip()==b'main' and git('rev-parse','HEAD').decode().strip()==parent and not git('diff','--cached','--name-only','-z')
iv=json.loads((BASE/'baseline-manifest.json').read_text('utf8'))
for row in iv['files']:assert sha(BASE/row['path'])==row['sha256']
exact={'sprite-layer-lab/'+p for p in ['DELIVERY_HANDOFF.md','00_START_HERE.md','tools/README.md','evidence/workflows/report-sources.json','viewer/workflow-build.json','viewer/workflow-content.html','viewer/workflows.html','evidence/git/readbacks/'+parent+'.json']};prefix=BASE.relative_to(ROOT).as_posix()+'/';names=[]
for row in git('status','--porcelain','-z','--untracked-files=all').split(b'\0'):
    if not row:continue
    assert b'R'not in row[:2] and b'D'not in row[:2];name=row[3:].decode();assert name in exact or name.startswith(prefix),name;names.append(name)
p=BASE/'git/staged-paths.json';assert not p.exists();p.parent.mkdir();names=sorted(set(names+[p.relative_to(ROOT).as_posix()]))
with p.open('x',encoding='utf8') as f:json.dump({'status':'ROOT_DELIVERY_SCOPE','parent_commit':parent,'paths':names,'audit_added_after_check':prefix+'git/repository-audit.json','scope':'Deliveryevidence anddocs only; sourceart/oldposts/hold/roles unchanged'},f,ensure_ascii=False,indent=2);f.write('\n')
subprocess.run(['git','add','--pathspec-from-file=-','--pathspec-file-nul'],cwd=ROOT,input=b'\0'.join(p.encode() for p in names)+b'\0',check=True);staged=[p.decode() for p in git('diff','--cached','--name-only','-z').split(b'\0') if p];assert staged==names and not git('diff','--name-only','-z') and not git('ls-files','--others','--exclude-standard','-z')
payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(':'+p+'\n' for p in staged).encode());pos=0
for path in staged:
    end=payload.index(b'\n',pos);h=payload[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert payload[end+1:end+1+n]==(ROOT/path).read_bytes(),path;pos=end+n+2
subprocess.run(['git','-c','core.whitespace=cr-at-eol','diff','--cached','--check'],cwd=ROOT,check=True);print(json.dumps({'status':'ROOT_DELIVERY_STAGED_BYTES_VERIFIED','files':len(staged),'bytes':sum((ROOT/p).stat().st_size for p in staged)}))
