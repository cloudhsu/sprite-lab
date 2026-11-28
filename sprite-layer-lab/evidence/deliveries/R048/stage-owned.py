"""Stage the coherent root-owned phase only, with explicit scope and blob readback."""
from pathlib import Path
import subprocess,json,hashlib
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];APP=ROOT/'sprite-layer-lab'
git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)

def paths():
    data=git('status','--porcelain','-z','--untracked-files=all');rows=[]
    for row in data.split(b'\0'):
        if row:
            status=row[:2].decode();assert 'R' not in status and 'D' not in status
            rows.append((status,row[3:].decode()))
    return rows

def main():
    assert git('branch','--show-current').strip()==b'main'
    assert git('rev-parse','HEAD').strip()==b'7b2986a13850eba297eec99e0e2cb774ca4852a2'
    assert not git('diff','--cached','--name-only','-z')
    exact={'sprite-layer-lab/'+p for p in ['00_START_HERE.md','EXPERIMENT_PLAN.md','METHOD.md','PRODUCTION_PROGRESS.md','evolution.jsonl','evidence/workflows/report-sources.json','viewer/catalog.json','viewer/progress.json','viewer/workflow-build.json','viewer/workflow-content.html','viewer/workflows.html','devlogs/SHA256SUMS','devlogs/index.html','devlogs/manifest.json','devlogs/series.json','devlogs/主題目錄.csv','devlogs/發布紀錄.md','evidence/git/readbacks/7b2986a13850eba297eec99e0e2cb774ca4852a2.json']}
    prefixes=['sprite-layer-lab/'+p for p in ['evidence/experiments/R048/','evidence/deliveries/R048/','evidence/publications/DEVLOG-20261128-R048/','evidence/publications/LAYER-SERIES/posts/L052/','devlogs/L052_有肩甲來源，為什麼還不能撤圖層？/']]
    current=paths();foreign=[p for _,p in current if p not in exact and not any(p.startswith(prefix) for prefix in prefixes)];assert not foreign,foreign
    receipt=BASE/'staged-paths.json';assert not receipt.exists();names=[p for _,p in current]+[receipt.relative_to(ROOT).as_posix()]
    with receipt.open('x',encoding='utf8') as f:json.dump({'status':'OWNED_PHASE_SCOPE','parent_commit':'7b2986a13850eba297eec99e0e2cb774ca4852a2','paths':sorted(set(names)),'scope':'Root owned research/docs/projections/devlog52 andpriorreadback; runtime/caches excluded','audit_output_added_after_check':'sprite-layer-lab/evidence/deliveries/R048/repository-audit.json'},f,ensure_ascii=False,indent=2);f.write('\n')
    subprocess.run(['git','add','--pathspec-from-file=-','--pathspec-file-nul'],cwd=ROOT,input=b'\0'.join(p.encode() for p in sorted(set(names)))+b'\0',check=True)
    staged=[p.decode() for p in git('diff','--cached','--name-only','-z').split(b'\0') if p];assert sorted(staged)==sorted(set(names));assert all(status[1]==' ' for status,_ in paths())
    data=git('cat-file','--batch') if False else subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=b''.join((':'+p+'\n').encode() for p in staged));pos=0
    for p in staged:
        end=data.index(b'\n',pos);h=data[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert data[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
    subprocess.run(['git','-c','core.whitespace=cr-at-eol','diff','--cached','--check'],cwd=ROOT,check=True)
    print(json.dumps({'status':'STAGED_OWNED_BYTES_VERIFIED','files':len(staged),'bytes':sum((ROOT/p).stat().st_size for p in staged)}))

if __name__=='__main__':main()
