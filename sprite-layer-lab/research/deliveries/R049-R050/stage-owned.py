"""Root-owned phase whitelist; stage exact paths and verify index bytes."""
from pathlib import Path
import subprocess,json
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3]
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def main():
    parent='f7fed927d49937305f68b0363c17cc5e7ee9346d';assert git('branch','--show-current').strip()==b'main' and git('rev-parse','HEAD').decode().strip()==parent;assert not git('diff','--cached','--name-only','-z')
    exact={'sprite-layer-lab/'+p for p in ['00_START_HERE.md','EXPERIMENT_PLAN.md','METHOD.md','PRODUCTION_PROGRESS.md','evolution.jsonl','evidence/workflows/report-sources.json','viewer/catalog.json','viewer/progress.json','viewer/workflow-build.json','viewer/workflow-content.html','viewer/workflows.html','devlogs/SHA256SUMS','devlogs/index.html','devlogs/manifest.json','devlogs/series.json','devlogs/主題目錄.csv','devlogs/發布紀錄.md','evidence/git/readbacks/'+parent+'.json']}
    prefixes=['sprite-layer-lab/'+p for p in ['evidence/experiments/R049/','evidence/experiments/R050/','evidence/deliveries/R049-R050/','evidence/publications/DEVLOG-20261128-R049-R050/','evidence/publications/LAYER-SERIES/posts/L053/','devlogs/L053_分類能重播，肩甲還是被切了/']]
    names=[]
    for row in git('status','--porcelain','-z','--untracked-files=all').split(b'\0'):
        if not row:continue
        status=row[:2].decode();assert 'R' not in status and 'D' not in status;name=row[3:].decode();assert name in exact or any(name.startswith(p) for p in prefixes),name;names.append(name)
    receipt=BASE/'staged-paths.json';assert not receipt.exists();names=sorted(set(names+[receipt.relative_to(ROOT).as_posix()]))
    with receipt.open('x',encoding='utf8') as f:json.dump({'status':'OWNED_PHASE_SCOPE','parent_commit':parent,'paths':names,'audit_output_added_after_check':'sprite-layer-lab/evidence/deliveries/R049-R050/repository-audit.json','scope':'Two source experiments,sharedprojections,L053 andpriorremote readback; noforeign/runtime/cache content'},f,ensure_ascii=False,indent=2);f.write('\n')
    subprocess.run(['git','add','--pathspec-from-file=-','--pathspec-file-nul'],cwd=ROOT,input=b'\0'.join(p.encode() for p in names)+b'\0',check=True)
    staged=[p.decode() for p in git('diff','--cached','--name-only','-z').split(b'\0') if p];assert staged==names;assert not git('diff','--name-only','-z') and not git('ls-files','--others','--exclude-standard','-z')
    data=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(':'+p+'\n' for p in staged).encode());pos=0
    for p in staged:
        end=data.index(b'\n',pos);h=data[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert data[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    subprocess.run(['git','-c','core.whitespace=cr-at-eol','diff','--cached','--check'],cwd=ROOT,check=True);print(json.dumps({'status':'STAGED_OWNED_BYTES_VERIFIED','files':len(staged),'bytes':sum((ROOT/p).stat().st_size for p in staged)}))
if __name__=='__main__':main()
