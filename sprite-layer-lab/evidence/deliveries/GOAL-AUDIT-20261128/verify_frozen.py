"""Read-only inventory validation with explicit legacy/current schema handling."""
from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];APP=ROOT/'sprite-layer-lab'
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    rows=[];failures=[]
    for folder in sorted((APP/'evidence/experiments').glob('R[0-9][0-9][0-9]')):
        p=folder/'checkpoints/C001/inventory.json'
        if not p.exists():continue
        iv=read(p);entries=iv.get('files',iv.get('artifacts'));assert isinstance(entries,list) and entries,folder.name;checked=0;snaps=0
        for row in entries:
            target=folder/row['path'];target.resolve().relative_to(folder.resolve());actual=sha(target) if target.is_file() else None;checked+=1
            if actual!=row['sha256']:failures.append({'round':folder.name,'path':target.relative_to(ROOT).as_posix(),'expected':row['sha256'],'actual':actual})
        for row in iv.get('authority_and_view_snapshots',[]):
            target=p.parent/row['snapshot'];target.resolve().relative_to(p.parent.resolve());actual=sha(target) if target.is_file() else None;snaps+=1
            if actual!=row['sha256']:failures.append({'round':folder.name,'path':target.relative_to(ROOT).as_posix(),'expected':row['sha256'],'actual':actual})
        rows.append({'round':folder.name,'inventory':p.relative_to(ROOT).as_posix(),'inventory_sha256':sha(p),'schema':'artifacts' if 'artifacts'in iv else 'files','entries':checked,'authority_snapshots':snaps})
    result={'status':'PASS_ALL_DECLARED_FROZEN_BYTES' if not failures else 'REVIEW_FROZEN_MISMATCHES','inventories':rows,'inventory_count':len(rows),'entry_checks':sum(v['entries'] for v in rows),'authority_snapshot_checks':sum(v['authority_snapshots'] for v in rows),'failures':failures,'scope':'Only declared immutable entries and authority snapshots. current_project_files are historical hashes of mutable consumers, not immutable claims. R000/R003-R007 without C001 remain Git/history evidence, not falsely counted as C001.'}
    out=BASE/'checks/frozen-inventories.json';out.parent.mkdir(exist_ok=True)
    with out.open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k!='inventories'},ensure_ascii=False))
if __name__=='__main__':main()
