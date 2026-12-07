"""Verify moved Git object identities without materializing two gigabytes in RAM."""
from pathlib import Path
import argparse,hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[3];BASE=Path(__file__).resolve().parent;PREFIX=BASE.relative_to(ROOT).as_posix()+'/'
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def read(ref,name):return json.loads(git('show',ref+':'+name))
def tree(ref):
 if ref:
  records=git('ls-tree','-r','-z',ref).split(b'\0');result={}
  for row in records:
   if not row:continue
   left,name=row.split(b'\t',1);mode,kind,oid=left.split();result[name.decode('utf-8')]=(mode,oid)
  return result
 result={}
 for row in git('ls-files','--stage','-z').split(b'\0'):
  if not row:continue
  left,name=row.split(b'\t',1);mode,oid,stage=left.split()
  if stage!=b'0':raise ValueError('Unmerged index')
  result[name.decode('utf-8')]=(mode,oid)
 return result
def verify(ref):
 before=read(ref,PREFIX+'before.json');inventory=read(ref,PREFIX+'staging-inventory.json');baseline=tree(before['baseline_commit']);current=tree(ref)
 moved=0
 for row in before['files']:
  if not row['tracked']:continue
  old=row['old'];new=old.replace('/evidence/','/research/',1)
  if old in current or current.get(new)!=baseline.get(old):raise ValueError('Moved blob or mode differs: '+new)
  moved+=1
 # Raw/candidate/receipt history is proven by Git OIDs above. Read only owned small edits.
 expected=inventory['owned_edits']
 requests=b''.join((ref+':'+r['path']+'\n').encode()for r in expected)
 output=subprocess.run(['git','cat-file','--batch'],cwd=ROOT,input=requests,capture_output=True,check=True).stdout;pos=0
 for row in expected:
  end=output.index(b'\n',pos);parts=output[pos:end].split()
  if len(parts)!=3 or parts[1]!=b'blob':raise ValueError('Missing owned blob: '+row['path'])
  size=int(parts[2]);data=output[end+1:end+1+size]
  if hashlib.sha256(data).hexdigest()!=row['sha256']:raise ValueError('Owned bytes differ: '+row['path'])
  pos=end+2+size
 if pos!=len(output):raise ValueError('Batch framing')
 for row in before['protected_public_assets']:
  if current.get(row['path'])!=baseline.get(row['path']):raise ValueError('Original author artifact changed')
 result={'status':'PASS_GIT_TREE','ref':ref or'INDEX','moved_blob_and_mode_pairs':moved,'owned_blobs':len(expected),'protected_author_blobs':len(before['protected_public_assets'])}
 print(json.dumps(result));return result
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--ref',default='HEAD');args=parser.parse_args();verify(args.ref)
