"""Emit exact NUL pathspecs for reviewed moves and owned edits; never git-add a tree."""
from pathlib import Path
import hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[3];BASE=Path(__file__).resolve().parent
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def names(*args):return set(git(*args,'-z').decode('utf-8').split('\0'))-{''}
if git('diff','--cached','--name-only'):raise ValueError('Foreign index')
before=json.loads((BASE/'before.json').read_text('utf-8'));head=git('rev-parse','HEAD').decode().strip()
if head!=before['baseline_commit']:raise ValueError('Baseline changed')
moves=[{'old':r['old'],'new':r['old'].replace('/evidence/','/research/',1),'sha256':r['sha256']}for r in before['files']if r['tracked']]
old={r['old']for r in moves};new={r['new']for r in moves}
deleted=names('ls-files','--deleted');modified=names('ls-files','--modified')-deleted;untracked=names('ls-files','--others','--exclude-standard')
if deleted!=old:raise ValueError('Unexpected deletion scope')
if not new.issubset(untracked):raise ValueError('Missing moved file')
ignored_before={r['old'].replace('/evidence/','/research/',1)for r in before['files']if not r['tracked']}
if untracked&ignored_before:raise ValueError('Moved cache was accidentally unignored')
explicit={'.gitignore','AGENTS.md','LAB_GOVERNANCE.md','README.md','lab-registry.json','evidence/README.md','docs/ARCHITECTURE_AND_FILE_MAP.md'}
prefixes=['docs/migrations/EVIDENCE-001-20261207/','docs/decisions/ADR-004-evidence-and-research.md','tools/']
for lab in ['sprite-layer-lab','sprite-pose-lab','sprite-anatomy-lab','sprite-video-lab','comparisons']:
 prefixes += [lab+'/tools/',lab+'/viewer/',lab+'/devlogs/',lab+'/research/']
 explicit.update(p.relative_to(ROOT).as_posix()for p in (ROOT/lab).glob('*.md'))
 explicit.update([lab+'/serve_viewer.py',lab+'/start-viewer.ps1'])
extra=(modified|untracked)-new;rows=[]
for name in sorted(extra):
 if name not in explicit and not any(name.startswith(prefix)for prefix in prefixes):raise ValueError('Unowned path: '+name)
 p=ROOT/name
 if not p.is_file()or p.is_symlink()or p.is_junction()or not p.resolve().is_relative_to(ROOT):raise ValueError('Invalid owned file')
 if '/runtime/'in name or '__pycache__'in p.parts or p.suffix in ['.pyc','.pyo','.zip','.jsonl']:raise ValueError('Transient/unreviewed format: '+name)
 rows.append({'path':name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
manifest=BASE/'staging-inventory.json'
with manifest.open('x',encoding='utf-8')as f:json.dump({'baseline_commit':head,'moved_tracked_files':len(moves),'move_mapping':'before.json old replace /evidence/ with /research/, SHA unchanged; scope-correction-A01 records authority.',
 'before_inventory_sha256':hashlib.sha256((BASE/'before.json').read_bytes()).hexdigest(),'owned_edits':rows,'self':'This manifest is one additional literal path.'},f,ensure_ascii=False,indent=2);f.write('\n')
all_paths=old|new|extra|{manifest.relative_to(ROOT).as_posix()};output=ROOT/'sprite-pose-lab/runtime/production-20261204/staging-EVIDENCE001.paths'
output.write_bytes(b'\0'.join(n.encode('utf-8')for n in sorted(all_paths))+b'\0')
print(json.dumps({'literal_paths':len(all_paths),'renamed_files':len(moves),'owned_edits':len(rows),'owned_edit_bytes':sum(r['bytes']for r in rows),'pathspec':str(output)}))
