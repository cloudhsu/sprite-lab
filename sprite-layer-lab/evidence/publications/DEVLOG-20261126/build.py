raise SystemExit('Historical batch initializer retired by MLAB-002. Refresh current TXT/PNG reader with python tools/devlog_series.py from repository root. No articles or images changed.')
"""One rebuild command for the package or a single story; no publishing action."""
from pathlib import Path
import argparse,subprocess,sys,hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2]
parser=argparse.ArgumentParser();parser.add_argument('--story',type=int);args=parser.parse_args()
if args.story is not None and not 1<=args.story<=22:raise SystemExit('Story must be 1..22')
out=(p/Path((r/'output-path.txt').read_text(encoding='utf-8').strip())).resolve()
guard=r/('authored-text-baseline.json' if (r/'authored-text-baseline.json').exists() else 'final-output-hashes.json')
if guard.exists():
 for row in json.loads(guard.read_text(encoding='utf-8'))['files']:
  file=out/row['path']
  if file.suffix=='.txt' and file.is_file() and hashlib.sha256(file.read_bytes()).hexdigest()!=row['sha256']:raise SystemExit('Manual text change detected;preserve/adopt it before rebuild: '+str(file))
subprocess.run([sys.executable,'-X','utf8',str(r/'compile_stories.py')],cwd=p,check=True)
command=['node',str(r/'render-cards.mjs')]
if args.story:command.append(str(args.story))
subprocess.run(command,cwd=p,check=True)
if not args.story:subprocess.run([sys.executable,'-X','utf8',str(r/'package.py')],cwd=p,check=True)
else:print('One-story images rebuilt;run package.py to refresh the preview and ZIP after final review.')
if args.story:subprocess.run([sys.executable,'-X','utf8',str(r/'sync_publication.py')],cwd=p,check=True)
