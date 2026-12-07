"""Mechanical checks on eight native atlas cells; visual acceptance stays separate."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import argparse
import hashlib
import json
import subprocess
import sys
from PIL import Image

APP=relocate(Path(__file__)).resolve().parents[1]
CHECKER=relocate(Path('D:/Cloud/cloudbox-skills/.agents/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def check(round_id,direction,run,export_subdir=None):
    assert round_id.startswith('R') and round_id[1:].isdigit() and direction in ['N','NE','E','SE','S','SW','W','NW'] and run.isalnum()
    base=relocate(APP/'evidence/experiments'/round_id);export=relocate(base/'exports'/(export_subdir or direction)).resolve()
    if not lab_contains(export, relocate(base/'exports').resolve()):raise ValueError('Export escaped this round')
    recipe=json.loads((export/'extraction.json').read_text(encoding='utf-8'))
    out=base/'checks'/f'ATLAS-NATIVE-{direction}-{run}';assert not out.exists(),'Retain previous check run';out.mkdir(parents=True)
    rows=[]
    for i in range(8):
        f=f'F{i+1:02}';raw=export/'raw-cells'/f'{f}.png';before=sha(raw);assert before==recipe['rows'][i]['sha256']
        im=Image.open(raw).convert('RGBA');row={'frame':f,'raw':lab_relative(raw, base).as_posix(),'sha256':before,'size':list(im.size),'alpha_extrema':list(im.getchannel('A').getextrema()),'checks':[],'owner_review':'NOT_REVIEWED'}
        for label,color in [('light','#f5f1e7'),('dark','#24343e'),('teal','#007e82')]:
            canvas=Image.new('RGBA',im.size,color);canvas.alpha_composite(im);canvas.convert('RGB').save(out/f'{f}-{label}.png')
        for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe']:
            result=subprocess.run([sys.executable,'-X','utf8',str(CHECKER),mode,str(raw)],capture_output=True,text=True)
            (out/f'{f}-{mode}.stdout.log').write_text(result.stdout,encoding='utf-8');(out/f'{f}-{mode}.stderr.log').write_text(result.stderr,encoding='utf-8')
            row['checks'].append({'mode':mode,'exit_code':result.returncode,'meaning':'NO_FLAG_IN_THIS_CHECK' if result.returncode==0 else 'FLAG_OR_ERROR_REQUIRES_VISUAL_REVIEW'})
        assert sha(raw)==before;rows.append(row)
    receipt={'scope':'Eight native raw cells from ONE model sheet, not eight independent calls; F08 here is original model cell8, not playback copy F01','checker':str(CHECKER),'checker_sha256':sha(CHECKER),'checker_invocations':32,'unique_candidate_cells':8,'flagged_cells':sum(any(c['exit_code']!=0 for c in r['checks'])for r in rows),'rows':rows,'raw_edits':0,'owner_animation':'NOT_REVIEWED'}
    (out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'round':round_id,'direction':direction,'checked_raw_cells':8,'flagged_cells':receipt['flagged_cells'],'receipt':str(out/'receipt.json')}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--round',required=True);p.add_argument('--direction',required=True);p.add_argument('--run',default='A01');p.add_argument('--export-subdir');a=p.parse_args();check(a.round,a.direction,a.run,a.export_subdir)
