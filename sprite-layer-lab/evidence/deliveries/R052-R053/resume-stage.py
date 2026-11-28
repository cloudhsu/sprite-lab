"""Add only phase-owned recovery receipts after the preserved whitespace failure."""
from pathlib import Path
import json,subprocess,sys
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3]
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
original=json.loads((BASE/'staged-paths.json').read_text('utf8'));allowed=set(original['paths']);prefix=BASE.relative_to(ROOT).as_posix()+'/'
names=[]
for row in git('status','--porcelain','-z','--untracked-files=all').split(b'\0'):
    if not row:continue
    assert b'R' not in row[:2] and b'D' not in row[:2];name=row[3:].decode();assert name in allowed or name.startswith(prefix),name;names.append(name)
receipt=BASE/'final-staged-paths.json';assert not receipt.exists();names=sorted(set(names+[receipt.relative_to(ROOT).as_posix()]))
with receipt.open('x',encoding='utf8') as f:json.dump({'status':'OWNED_PHASE_SCOPE_AFTER_FROZEN_EOF_RECOVERY','parent_commit':original['parent_commit'],'paths':names,'audit_output_added_after_check':prefix+'repository-audit.json','original_scope_receipt':prefix+'staged-paths.json'},f,ensure_ascii=False,indent=2);f.write('\n')
subprocess.run(['git','add','--pathspec-from-file=-','--pathspec-file-nul'],cwd=ROOT,input=b'\0'.join(p.encode() for p in names)+b'\0',check=True);staged=[p.decode() for p in git('diff','--cached','--name-only','-z').split(b'\0') if p];assert staged==names and not git('diff','--name-only','-z') and not git('ls-files','--others','--exclude-standard','-z')
data=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(':'+p+'\n' for p in staged).encode());pos=0
for p in staged:
    end=data.index(b'\n',pos);h=data[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert data[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
subprocess.run([sys.executable,str(BASE/'check-staged-whitespace.py')],cwd=ROOT,check=True);print(json.dumps({'status':'STAGED_OWNED_BYTES_AND_SCOPED_WHITESPACE_VERIFIED','files':len(staged),'bytes':sum((ROOT/p).stat().st_size for p in staged)}))
