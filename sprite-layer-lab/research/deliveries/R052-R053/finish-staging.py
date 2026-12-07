"""Handle Windows CRLF inspection without editing any frozen bytes."""
from pathlib import Path
import subprocess,json,sys,hashlib
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3]
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
helper=BASE/'check-staged-whitespace.py';history=BASE/'history/check-staged-whitespace-A01.py';assert not history.exists();history.parent.mkdir(parents=True);history.write_bytes(helper.read_bytes());text=helper.read_text('utf8');old=r"assert p.read_bytes().endswith(b'\n\n')";new=r"assert p.read_bytes().replace(b'\r\n',b'\n').endswith(b'\n\n')";assert old in text;helper.write_bytes(text.replace(old,new).encode())
subprocess.run([sys.executable,str(helper),'--write-receipt'],cwd=ROOT,check=True)
notes=BASE/'HANDOFF.md'
with notes.open('a',encoding='utf8') as f:f.write('\n檔尾檢查恢復補記：有界例外檢查器最初只辨LF空行，實際凍結步驟為CRLF，兩次觀測同一assert失敗。保留A01程式後改為僅在讀取驗證時辨識CRLF；沒有重寫任何凍結文件。final-staged-paths-v2記最後範圍，初始兩份stage清單保留。\n')
original=json.loads((BASE/'staged-paths.json').read_text('utf8'));allowed=set(original['paths']);prefix=BASE.relative_to(ROOT).as_posix()+'/';names=[]
for row in git('status','--porcelain','-z','--untracked-files=all').split(b'\0'):
    if not row:continue
    assert b'R' not in row[:2] and b'D' not in row[:2];name=row[3:].decode();assert name in allowed or name.startswith(prefix),name;names.append(name)
receipt=BASE/'final-staged-paths-v2.json';assert not receipt.exists();names=sorted(set(names+[receipt.relative_to(ROOT).as_posix()]))
with receipt.open('x',encoding='utf8') as f:json.dump({'status':'OWNED_PHASE_SCOPE_AFTER_CRLF_INSPECTION_RECOVERY','parent_commit':original['parent_commit'],'paths':names,'audit_output_added_after_check':prefix+'repository-audit.json','preserved_scope_receipts':[prefix+'staged-paths.json',prefix+'final-staged-paths.json'],'fixed_checker':'ReadsCRLFcorrectly; frozenbytes unchanged'},f,ensure_ascii=False,indent=2);f.write('\n')
subprocess.run(['git','add','--pathspec-from-file=-','--pathspec-file-nul'],cwd=ROOT,input=b'\0'.join(p.encode() for p in names)+b'\0',check=True);staged=[p.decode() for p in git('diff','--cached','--name-only','-z').split(b'\0') if p];assert staged==names and not git('diff','--name-only','-z') and not git('ls-files','--others','--exclude-standard','-z')
payload=subprocess.check_output(['git','cat-file','--batch'],cwd=ROOT,input=''.join(':'+p+'\n' for p in staged).encode());pos=0
for p in staged:
    end=payload.index(b'\n',pos);h=payload[pos:end].split();assert h[1]==b'blob';n=int(h[2]);assert payload[end+1:end+1+n]==(ROOT/p).read_bytes(),p;pos=end+n+2
subprocess.run([sys.executable,str(helper)],cwd=ROOT,check=True);print(json.dumps({'status':'STAGED_OWNED_BYTES_VERIFIED_FROZEN_EOF_SCOPE_CHECKED','files':len(staged),'bytes':sum((ROOT/p).stat().st_size for p in staged)}))
