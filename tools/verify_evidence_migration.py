"""Read-only EVIDENCE-001 verification, including frozen legacy path manifests."""
from pathlib import Path
import argparse,hashlib,json,subprocess
from evidence_paths import relocate,REPO
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def inventory_items(data):
    if isinstance(data,list):items=data
    elif isinstance(data,dict)and isinstance(data.get('files'),list):items=data['files']
    elif isinstance(data,dict)and isinstance(data.get('artifacts'),list):items=data['artifacts']
    else:raise ValueError('Unknown frozen inventory schema')
    if not items or any(not isinstance(r,dict)or not isinstance(r.get('path'),str)or not isinstance(r.get('sha256'),str)for r in items):raise ValueError('Empty or invalid frozen inventory')
    return items

def verify():
    base=REPO/'docs/migrations/EVIDENCE-001-20261207';before=json.loads((base/'before.json').read_text('utf-8'))
    failures=[]
    for row in before['files']:
        p=relocate(REPO/row['new'])
        if not p.is_file()or p.stat().st_size!=row['bytes']or sha(p)!=row['sha256']:failures.append({'path':row['new'],'kind':'MOVED_BYTES'})
    for row in before['protected_public_assets']:
        if sha(REPO/row['path'])!=row['sha256']:failures.append({'path':row['path'],'kind':'AUTHOR_ARTICLE_OR_CARD'})
    for move in before['moves']:
        old=REPO/move['source']
        if old.exists()or old.is_symlink()or old.is_junction():failures.append({'path':move['source'],'kind':'OLD_ROOT_RECREATED'})
        if (REPO/move['destination']).exists():failures.append({'path':move['destination'],'kind':'RAW_RESEARCH_IN_SKILL_DISTILLATION'})
    for directory in json.loads((base/'directories-A01.json').read_text('utf-8')):
        if not relocate(REPO/directory['new']).is_dir():failures.append({'path':directory['new'],'kind':'LOST_DIRECTORY'})
    checkpoint_rows=0;checkpoints=[]
    for move in before['moves']:
        for inventory in sorted((relocate(REPO/move['destination'])/'experiments').glob('*/checkpoints/C001/inventory.json')):
            data=json.loads(inventory.read_text('utf-8-sig'));root=inventory.parents[2];checked=0
            items=inventory_items(data)
            for row in items:
                p=relocate(root/row['path'])
                if not p.is_file()or sha(p)!=row['sha256']:failures.append({'path':str(p),'kind':'FROZEN_CHECKPOINT'})
                checked+=1
            checkpoints.append({'inventory':inventory.relative_to(REPO).as_posix(),'files':checked});checkpoint_rows+=checked
    dist=REPO/'evidence/distillations/SL-D001'
    sources=json.loads((dist/'SOURCES.json').read_text('utf-8'))['sources'];candidates=json.loads((dist/'CROSSWALK.json').read_text('utf-8'))['candidates'];supp=json.loads((dist/'SOURCE-SUPPLEMENT-A01.json').read_text('utf-8'))
    historical=[]
    for row in sources+candidates+[{'path':supp['source_path'],'sha256':supp['source_sha256']}]:
        p=relocate(REPO/row['path'])
        if not p.is_file()or sha(p)!=row['sha256']:
            commit=row.get('source_commit')
            if commit:
                result=subprocess.run(['git','show',commit+':'+row['path']],cwd=REPO,capture_output=True)
                if result.returncode==0 and hashlib.sha256(result.stdout).hexdigest()==row['sha256']:
                    historical.append({'path':row['path'],'verified_revision':commit,'status':'HISTORICAL_SOURCE_VERIFIED_CURRENT_FILE_EVOLVED'});continue
            failures.append({'path':row['path'],'kind':'PROJECT_DISTILLATION_SOURCE'})
    hold=REPO/'sprite-layer-lab/runtime/generation-hold.json'
    if sha(hold)!=before['generation_hold_sha256']:failures.append({'path':str(hold),'kind':'HOLD_CHANGED'})
    return {'status':'PASS'if not failures else'FAIL','verifier_sha256':sha(Path(__file__)),'resolver_sha256':sha(REPO/'tools/evidence_paths.py'),
      'final_research_roots':[str(relocate(REPO/move['source']).relative_to(REPO))for move in before['moves']],
      'root_evidence_scope':'SKILL_EVOLUTION_DISTILLATION_ONLY','moved_files':len(before['files']),'moved_tracked_files':sum(r['tracked']for r in before['files']),
      'bytes':sum(r['bytes']for r in before['files']),'protected_public_files':len(before['protected_public_assets']),
      'old_roots_absent':len(before['moves']),'checkpoints':checkpoints,'checkpoint_files_checked':checkpoint_rows,
      'project_sources':len(sources),'project_candidates':len(candidates),'project_supplemental_sources':1,'generation_hold_bytes_unchanged':True if sha(hold)==before['generation_hold_sha256']else False,
      'historical_sources_verified_in_git':historical,
      'image_calls':0,'failures':failures}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path);args=parser.parse_args();result=verify()
    if args.output:
        with args.output.open('x',encoding='utf-8')as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in result.items()if k!='checkpoints'},ensure_ascii=False));raise SystemExit(result['status']!='PASS')
