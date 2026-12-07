"""Inspect owned files, then emit literal per-file paths; never stage a whole directory."""
from pathlib import Path
import hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[4];BASE=Path(__file__).resolve().parent
def git(*a):return subprocess.run(['git',*a],cwd=ROOT,check=True,capture_output=True).stdout
if git('diff','--cached','--name-only','-z'):raise ValueError('Existing index requires ownership review')
explicit={'README.md','sprite-pose-lab/00_START_HERE.md','sprite-pose-lab/METHOD.md','sprite-pose-lab/action-production.json',
 'sprite-pose-lab/evidence/workflows/report-sources.json'}
explicit.update('sprite-pose-lab/tools/'+n for n in ['assemble_chunked_strip.py','prepare_chunked_strip.py','prepare_relocated_recovery.py',
 'process_chunked_strip.py','repair_chunked_references.py','process_motion_job.py','measure_generation_timing_v2.py',
 'test_chunked_strip.py','test_motion_publication.py','test_timing_recovery.py'])
explicit.update('sprite-pose-lab/viewer/'+n for n in ['catalog.json','generation-metrics.json','index.html','qa-findings.json','workflow-build.json','workflow-content.html','workflows.html'])
explicit.update('sprite-pose-lab/devlogs/'+n for n in ['SHA256SUMS','index.html','manifest.json','series.json','主題目錄.csv','發布紀錄.md'])
prefixes=['sprite-pose-lab/evidence/experiments/'+r+'/'for r in ['R037','R038','R039']]
prefixes+=['sprite-pose-lab/evidence/deliveries/MOTION-004-20261207/','sprite-pose-lab/evidence/production/MOTION-004-20261207/',
 'sprite-pose-lab/evidence/measurements/GENERATION-TIMING-20261203/M-20261207']
for post in ['P011','P012']:
 prefixes+=['sprite-pose-lab/evidence/publications/POSE-MOTION-'+post+'/', 'sprite-pose-lab/evidence/publications/POSE-SERIES/posts/'+post+'/', 'sprite-pose-lab/devlogs/'+post+'_']
paths=set(git('ls-files','--modified','-z').decode('utf-8').split('\0'))|set(git('ls-files','--others','--exclude-standard','-z').decode('utf-8').split('\0'));paths.discard('')
rows=[]
for n in sorted(paths):
 if n not in explicit and not any(n.startswith(prefix)for prefix in prefixes):raise ValueError('Foreign/unreviewed path: '+n)
 p=ROOT/n
 if not p.is_file()or p.is_symlink()or not p.resolve().is_relative_to(ROOT):raise ValueError('Invalid path: '+n)
 if '/runtime/'in n or p.suffix.lower()in ['.jsonl','.zip','.pyc']or'__pycache__'in p.parts:raise ValueError('Transient format: '+n)
 if p.stat().st_size>20*1024*1024:raise ValueError('Large file needs review: '+n)
 rows.append({'path':n,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
manifest=BASE/'staging-inventory.json'
with manifest.open('x',encoding='utf-8')as f:json.dump({'baseline_commit':git('rev-parse','HEAD').decode().strip(),'scope':'MOTION004 root-owned stage, no historical author/frozen rewrite','files':rows,'self':'Additional exact inventory path, checked in index and remote.'},f,ensure_ascii=False,indent=2);f.write('\n')
paths.add(manifest.relative_to(ROOT).as_posix());out=ROOT/'sprite-pose-lab/runtime/production-20261204/staging-MOTION004.paths'
out.write_bytes(b'\0'.join(p.encode('utf-8')for p in sorted(paths))+b'\0')
print(json.dumps({'files':len(paths),'bytes_without_inventory':sum(r['bytes']for r in rows),'largest':sorted(rows,key=lambda r:r['bytes'],reverse=True)[:5],'pathspec':str(out)},ensure_ascii=False))
