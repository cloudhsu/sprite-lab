"""Construct an identity-reference mask from accepted pixels, not final-art repair."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import numpy as np
from PIL import Image,ImageDraw

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def put(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8')as out:
        json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')


def build():
    assert not (BASE/'inputs').exists(), 'Preserve previous preparation'
    (BASE/'inputs').mkdir();(BASE/'guides').mkdir()
    sources=[]
    for source,relative in [
      (APP/'evidence/experiments/R009/inputs/anchor-B-F05.png','inputs/A-full-identity.png'),
      (APP/'evidence/experiments/R009/guides/B-W-body-visible-line.png','guides/W-action-atlas.png'),
      (APP/'evidence/experiments/R009/inputs/original-prompt.txt','inputs/R009-prompt.txt')]:
        target=BASE/relative;shutil.copyfile(source,target)
        sources.append({'source':source.relative_to(ROOT).as_posix(),'copy':relative,'sha256':sha(target)})
    raw=np.asarray(Image.open(BASE/'inputs/A-full-identity.png').convert('RGBA'))
    assert raw.shape==(1254,1254,4)
    polygon=[(650,530),(815,530),(815,650),(775,650),(767,657),(754,663),
             (737,651),(725,638),(708,628),(695,632),(680,636),(650,636)]
    mask=Image.new('L',(1254,1254));ImageDraw.Draw(mask).polygon(polygon,fill=255)
    keep=np.asarray(mask)>0
    result=np.zeros_like(raw);result[keep]=raw[keep]
    assert np.array_equal(result[keep],raw[keep]) and not result[~keep].any()
    Image.fromarray(result).save(BASE/'inputs/B-head-identity.png')
    mask.save(BASE/'inputs/head-keep-mask.png')
    Image.fromarray(result).crop((650,530,815,682)).save(BASE/'checks-head-detail.png')
    for label,color in [('light','#f5f1e7'),('dark','#24343e'),('teal','#007e82')]:
        canvas=Image.new('RGBA',(1254,1254),color);canvas.alpha_composite(Image.fromarray(result))
        folder=BASE/'checks/reference-native';folder.mkdir(parents=True,exist_ok=True)
        canvas.convert('RGB').save(folder/(label+'.png'))
        canvas.crop((650,530,815,682)).convert('RGB').save(folder/(label+'-detail.png'))
    checker=Path('D:/Cloud/cloudbox-skills/.agents/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py')
    checks=[]
    for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe']:
        completed=subprocess.run([sys.executable,'-X','utf8',str(checker),mode,str(BASE/'inputs/B-head-identity.png')],capture_output=True,text=True)
        (BASE/'checks/reference-native'/f'{mode}.stdout.log').write_text(completed.stdout,encoding='utf-8')
        (BASE/'checks/reference-native'/f'{mode}.stderr.log').write_text(completed.stderr,encoding='utf-8')
        checks.append({'mode':mode,'exit_code':completed.returncode})
    put(BASE/'checks/reference-native/receipt.json',{'status':'AWAITING_ORIGINAL_ASTRA_ADMISSION','checker':str(checker),'checker_sha256':sha(checker),'checks':checks,'head_reference_not_sprite_candidate':True,'image_calls':0})
    put(BASE/'inputs/source-index.json',sources)
    put(BASE/'checks/reference-delta.json',{'mask_polygon_original_xy':polygon,'source_sha256':sha(BASE/'inputs/A-full-identity.png'),
      'A_sha256':sha(BASE/'inputs/A-full-identity.png'),'B_sha256':sha(BASE/'inputs/B-head-identity.png'),
      'same_canvas':[1254,1254],'same_head_coordinates':True,'preserved_RGBA_exact':True,
      'outside_mask_transparent_black':True,'preserved_alpha_nonzero':int((keep&(raw[:,:,3]>0)).sum()),
      'removed_alpha_nonzero':int((~keep&(raw[:,:,3]>0)).sum()),'image_calls':0,
      'scope':'Full body versus head-only information package, not weapon-only removal. Original accepted B unchanged; no promotion of new reference to accepted art.'})
    print(json.dumps({'refs':2,'actual_image_calls':0,'preserved_head_pixels':int((keep&(raw[:,:,3]>0)).sum()),'reference_flags':checks}))


if __name__=='__main__':build()
