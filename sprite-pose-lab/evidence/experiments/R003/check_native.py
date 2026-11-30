"""Append-only native checks and light/dark previews; never alter sprite bytes."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys
from PIL import Image

BASE=Path(__file__).resolve().parent
CHECKER=Path('D:/Cloud/cloudbox-skills/.agents/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
parser=argparse.ArgumentParser();parser.add_argument('frames',nargs='+');parser.add_argument('--run',required=True);args=parser.parse_args()
out=BASE/'checks'/args.run;assert not out.exists(),'Preserve previous check run';out.mkdir(parents=True)
rows=[]
for frame in args.frames:
    assert frame in ['F01','F02','F03','F04','F05','F06','F07','F08']
    raw=BASE/f'exports/SE/{frame}.png';before=sha(raw);im=Image.open(raw).convert('RGBA')
    row={'frame':frame,'raw':raw.relative_to(BASE).as_posix(),'sha256':before,'size':list(im.size),'alpha_extrema':list(im.getchannel('A').getextrema()),'checks':[],'owner_review':'ACCEPTED_SINGLE_FRAME' if frame=='F05' else 'NOT_REVIEWED'}
    for label,color in [('light','#f5f1e7'),('dark','#24343e'),('teal','#007e82')]:
        composite=Image.new('RGBA',im.size,color);composite.alpha_composite(im);composite.convert('RGB').save(out/f'{frame}-{label}.png')
    for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe']:
        result=subprocess.run([sys.executable,'-X','utf8',str(CHECKER),mode,str(raw)],capture_output=True,text=True)
        (out/f'{frame}-{mode}.stdout.log').write_text(result.stdout,encoding='utf-8')
        (out/f'{frame}-{mode}.stderr.log').write_text(result.stderr,encoding='utf-8')
        row['checks'].append({'mode':mode,'exit_code':result.returncode,'meaning':'NO_FLAG_IN_THIS_CHECK' if result.returncode==0 else 'FLAG_OR_ERROR_REQUIRES_VISUAL_REVIEW'})
    assert sha(raw)==before;rows.append(row)
receipt={'checker':str(CHECKER),'checker_sha256':sha(CHECKER),'rows':rows,'raw_changes':0,'scope':'Mechanical flags only; not anatomy or owner animation acceptance'}
(out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps([{'frame':r['frame'],'checks':r['checks']}for r in rows]))
