"""Native whole-image checks and display-only backgrounds; never repair raw art."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import sys

import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent
CHECKER = Path('D:/Cloud/cloudbox-skills/.agents/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    out = BASE/'analysis/A01'
    out.mkdir(parents=True, exist_ok=False)
    rows = []
    for arm in ['A', 'B']:
        job = BASE/'attempts'/f'POSE-R001-SE-F05-{arm}-A01'
        raw = job/'raw.png'
        if not raw.is_file():
            rows.append({'arm':arm,'state':'NO_RAW','source':None,'native_image_checks':'NOT_RUN'})
            continue
        original_hash = sha(raw)
        image = Image.open(raw)
        native_mode = image.mode
        rgba = image.convert('RGBA')
        data = np.array(rgba)
        alpha = data[:,:,3]
        ys, xs = np.where(alpha > 16)
        bbox = [int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)] if len(xs) else None
        previews = {}
        for name,color in [('light','#f1efe5'),('dark','#24343e')]:
            bg = Image.new('RGBA',rgba.size,color)
            bg.alpha_composite(rgba)
            target = out/f'{arm}-{name}.png'
            bg.convert('RGB').save(target)
            previews[name] = {'path':target.relative_to(BASE).as_posix(),'sha256':sha(target)}
        checks = []
        for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe']:
            run = subprocess.run([sys.executable,'-X','utf8',str(CHECKER),mode,str(raw)],capture_output=True)
            prefix = out/f'{arm}-{mode}'
            prefix.with_suffix('.stdout.log').write_bytes(run.stdout)
            prefix.with_suffix('.stderr.log').write_bytes(run.stderr)
            checks.append({'mode':mode,'exit_code':run.returncode,'classification':'NO_FLAG_IN_THIS_CHECK' if run.returncode==0 else 'FLAG_OR_TOOL_ERROR_REQUIRES_REVIEW',
                           'stdout':prefix.with_suffix('.stdout.log').relative_to(BASE).as_posix(),'stderr':prefix.with_suffix('.stderr.log').relative_to(BASE).as_posix()})
        assert sha(raw)==original_hash
        rows.append({'arm':arm,'state':'RAW_RETURNED','raw':raw.relative_to(BASE).as_posix(),'raw_sha256':original_hash,'native_size':list(image.size),'native_mode':native_mode,
                     'requested_canvas_check':'MATCH' if image.size==(1254,1254) else 'FAIL', 'alpha_extrema':[int(alpha.min()),int(alpha.max())],
                     'transparent_pixel_count':int((alpha==0).sum()),'semi_alpha_pixel_count':int(((alpha>0)&(alpha<255)).sum()),'bbox_alpha_gt16':bbox,
                     'previews':previews,'shared_checks':checks,'raw_bytes_unchanged':True,'anatomy':'PENDING_INDEPENDENT_AI_REVIEW','owner_review':'NOT_REVIEWED'})
    result={'scope':'Native whole-image mechanical checks; no anatomy or art acceptance inferred','recorded_at_utc':datetime.now(timezone.utc).isoformat(),
            'checker':{'path':str(CHECKER),'sha256':sha(CHECKER)},'operator_sha256':sha(Path(__file__)), 'arms':rows,'image_calls_in_this_script':0,
            'note':'Background composites are display-only. No generated sprite translation, scale, repaint, alpha change or cropping was applied.'}
    (out/'native-checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'analyzed':sum(r['state']=='RAW_RETURNED' for r in rows),'report':str(out/'native-checks.json')}))


if __name__=='__main__':
    main()
