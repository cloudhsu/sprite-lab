"""Native head-cutout checks; no model calls and no sprite-frame statistics."""
from pathlib import Path
import hashlib,json,subprocess,sys
from PIL import Image
BASE=Path(__file__).resolve().parent
raw=BASE/'attempts/POSE-R007-SW-HEAD-A01/raw.png'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=sha(raw);im=Image.open(raw).convert('RGBA');out=BASE/'checks/NATIVE-A01';assert not out.exists();out.mkdir(parents=True)
checker=Path('D:/Cloud/cloudbox-skills/.agents/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py')
rows=[]
for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe']:
    r=subprocess.run([sys.executable,'-X','utf8',str(checker),mode,str(raw)],capture_output=True,text=True)
    (out/(mode+'.stdout.log')).write_text(r.stdout,encoding='utf-8');(out/(mode+'.stderr.log')).write_text(r.stderr,encoding='utf-8');rows.append({'mode':mode,'exit_code':r.returncode})
for label,color in [('light','#f5f1e7'),('dark','#24343e'),('teal','#007e82')]:
    canvas=Image.new('RGBA',im.size,color);canvas.alpha_composite(im);canvas.convert('RGB').save(out/(label+'.png'))
assert sha(raw)==before
receipt={'output_kind':'HEAD_REFERENCE_ONLY','image_calls':1,'sprite_candidate_cells':0,'raw_sha256':before,'native_size':list(im.size),'alpha_extrema':list(im.getchannel('A').getextrema()),'checks':rows,'owner_review':'NOT_REVIEWED','raw_edits':0}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))
