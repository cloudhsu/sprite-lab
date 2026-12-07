"""Preserve9frozen recorder EOFs; check everyother staged file withdefault rules."""
from pathlib import Path
import sys,json,hashlib,subprocess
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];APP=ROOT/'sprite-layer-lab'
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    names={'R052':['R052-S01-DESIGN','R052-S02-GENERATE-NA','R052-S03-ATTRIBUTION'],'R053':['R053-S01-DESIGN','R053-S02-GENERATE-NA','R053-S03-REGISTER','R053-S04-COMPOSE','R053-S05-FRAME-REVIEW','R053-S06-SHORT-SEQUENCE']};rows=[]
    for id,ids in names.items():
        folder=APP/'evidence/experiments'/id;cp=folder/'checkpoints/C001/inventory.json';frozen={v['path']:v['sha256'] for v in read(cp)['files']}
        for key in ids:
            p=folder/'steps'/(key+'.md');assert sha(p)==frozen['steps/'+key+'.md'];assert p.read_bytes().replace(b'\r\n',b'\n').endswith(b'\n\n');rows.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'frozen_inventory_sha256':sha(cp),'only_waived_check':'blank-at-eof'})
    assert len(rows)==9
    subprocess.run(['git','-c','core.whitespace=cr-at-eol','diff','--cached','--check','--','.']+[':(exclude)'+v['path'] for v in rows],cwd=ROOT,check=True)
    subprocess.run(['git','-c','core.whitespace=cr-at-eol,-blank-at-eof','diff','--cached','--check','--']+[v['path'] for v in rows],cwd=ROOT,check=True)
    result={'status':'PASS_DEFAULT_OTHER_FILES_AND_SCOPED_FROZEN_EOF_EXCEPTION','frozen_files':rows,'frozen_bytes_changed':0,'nonfrozen_public_and_other_files':'Default whitespace checks; no exclusions','reason':'Immutable frozen source bytes have precedence over cosmetic EOF normalization. No gitattributes/globalconfig change.'}
    p=BASE/'whitespace-scope.json'
    if '--write-receipt' in sys.argv:
        with p.open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    else:assert result==read(p)
    print(json.dumps({'status':result['status'],'exact_frozen_EOF_exceptions':9,'frozen_bytes_changed':0}))
if __name__=='__main__':main()
