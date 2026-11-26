"""Protect previous raw bytes from a resumed executor's stale output path."""
from pathlib import Path
import argparse,json,stat,hashlib
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
a=argparse.ArgumentParser();a.add_argument('mode',choices=['protect','restore']);args=a.parse_args();record=r/'contracts/raw-write-protection.json'
if args.mode=='protect':
 assert not record.exists();rows=[]
 for file in sorted((p/'evidence/experiments').glob('*/attempts/*/raw.png')):
  mode=file.stat().st_mode;rows.append({'path':file.relative_to(p).as_posix(),'sha256':sha(file),'original_mode':mode,'changed_by_this_run':bool(mode&stat.S_IWRITE)})
  if mode&stat.S_IWRITE:file.chmod(stat.S_IREAD)
 record.write_text(json.dumps({'purpose':'Prevent another exact-source delivery overwriting an earlier raw, as happened in NW-A01','files':rows},indent=2)+'\n',encoding='utf-8');print('Protected '+str(len(rows)))
else:
 data=json.loads(record.read_text(encoding='utf-8'))
 for row in data['files']:
  file=p/row['path'];assert sha(file)==row['sha256'],row['path']
  if row['changed_by_this_run']:file.chmod(row['original_mode'])
 (r/'checks/raw-protection-restored.json').write_text(json.dumps({'status':'ALL_PRIOR_RAW_HASHES_UNCHANGED_MODES_RESTORED','files':len(data['files'])},indent=2)+'\n',encoding='utf-8');print('Restored original modes after verifying every hash')
