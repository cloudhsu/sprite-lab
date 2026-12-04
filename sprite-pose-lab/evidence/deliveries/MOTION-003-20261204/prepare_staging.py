"""Explicit per-file stage inventory; never stages runtime streams or unknown work."""
from pathlib import Path
import hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[4]
BASE=Path(__file__).resolve().parent
def git(*a):return subprocess.run(['git',*a],cwd=ROOT,check=True,capture_output=True).stdout
if git('diff','--cached','--name-only','-z'):raise ValueError('Existing index requires separate ownership review')
explicit={'README.md','docs/ARCHITECTURE_AND_FILE_MAP.md','sprite-pose-lab/action-production.json',
 'sprite-pose-lab/evidence/workflows/report-sources.json'}
prefixes=['evidence/',
 'sprite-pose-lab/evidence/experiments/R024/','sprite-pose-lab/evidence/experiments/R025/','sprite-pose-lab/evidence/experiments/R026/',
 'sprite-pose-lab/evidence/experiments/R031/','sprite-pose-lab/evidence/experiments/R032/','sprite-pose-lab/evidence/experiments/R034/',
 'sprite-pose-lab/evidence/measurements/','sprite-pose-lab/evidence/production/MOTION-003-20261204/',
 'sprite-pose-lab/evidence/deliveries/MOTION-003-20261204/',
 'sprite-pose-lab/evidence/publications/POSE-MOTION-P010/','sprite-pose-lab/evidence/publications/POSE-SERIES/posts/P010/',
 'sprite-pose-lab/devlogs/P010_']
explicit.update('sprite-pose-lab/tools/'+n for n in ['process_motion_job.py','generation_call_evidence.py','measure_generation_timing_v2.py',
 'prepare_padded_strip.py','process_padded_strip.py','test_generation_timing_v2.py','test_inline_packet.py','test_padded_strip.py',
 'test_tui_motion_dispatch.py','tui_motion_dispatch.py'])
explicit.update('sprite-pose-lab/viewer/'+n for n in ['catalog.json','generation-metrics.json','index.html','qa-findings.json',
 'workflow-build.json','workflow-content.html','workflows.html'])
explicit.update('sprite-pose-lab/devlogs/'+n for n in ['SHA256SUMS','index.html','manifest.json','series.json','主題目錄.csv','發布紀錄.md'])
paths=set(git('ls-files','--modified','-z').decode('utf-8').split('\0'))|set(git('ls-files','--others','--exclude-standard','-z').decode('utf-8').split('\0'));paths.discard('')
rows=[]
for n in sorted(paths):
    if n not in explicit and not any(n.startswith(prefix)for prefix in prefixes):raise ValueError('Foreign/unreviewed path: '+n)
    p=ROOT/n
    if not p.is_file()or p.is_symlink()or not p.resolve().is_relative_to(ROOT):raise ValueError('Invalid source: '+n)
    if '/runtime/'in n or p.suffix.lower()in ['.jsonl','.zip','.pyc']or'__pycache__'in p.parts:raise ValueError('Transient/unreviewed format: '+n)
    if p.stat().st_size>20*1024*1024:raise ValueError('Large file requires separate review: '+n)
    rows.append({'path':n,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
manifest=BASE/'staging-inventory.json'
if manifest.exists():raise ValueError('Retain previous inventory; use a new revision')
manifest.write_text(json.dumps({'baseline_commit':git('rev-parse','HEAD').decode().strip(),'scope':'Root-only owned stage; original frozen rounds and old author content excluded',
 'files':rows,'self':'This manifest is an additional exact path, validated as an index blob after staging.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
paths.add(manifest.relative_to(ROOT).as_posix())
out=ROOT/'sprite-pose-lab/runtime/production-20261204/staging-MOTION003.paths'
out.write_bytes(b'\0'.join(p.encode('utf-8')for p in sorted(paths))+b'\0')
print(json.dumps({'files':len(paths),'bytes_without_inventory':sum(r['bytes']for r in rows),
 'largest':sorted(rows,key=lambda r:r['bytes'],reverse=True)[:5],'pathspec':str(out)},ensure_ascii=False))
