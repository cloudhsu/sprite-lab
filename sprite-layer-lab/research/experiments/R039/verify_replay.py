"""Reproduce material RGB, six-layer final and two source clips in runtime."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,importlib.util,json,platform
import numpy as np
from PIL import Image,__version__ as pillow_version
from material_core import replace_material
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--receipt',type=Path);args=parser.parse_args()
    if args.receipt and args.receipt.resolve().is_relative_to(BASE) and (BASE/'checkpoints/C001').exists():raise ValueError('Frozenround: newreceipt outside oramendment only')
    target=APP/'runtime'/('REPLAY-R039-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));target.mkdir()
    original=Image.open(BASE/'inputs/F02-original1254.png').convert('RGBA');base=Image.open(BASE/'inputs/ORIGINAL-outside-repair1254.png').convert('RGBA')
    raw=Image.open(BASE/'attempts/R039-SE-F02-BLADE-MATERIAL-A01/raw.png');mask=Image.open(BASE/'inputs/interior-mask1254.png')
    old=read(BASE/'inputs/F02-original-recipe.snapshot.json');others=[Image.open(APP/l['source']) for l in old['layers'][1:]]
    edited,patch,_=replace_material(original,base,raw,mask,others,180);newbase=target/'base.png';edited.save(newbase);newpatch=target/'patch.png';patch.save(newpatch)
    expected_base=BASE/'layers/ORIGINAL-outside-repair-MATERIAL-RGB1254.png';expected_patch=BASE/'layers/material-RGB-viewing-plane1254.png'
    assert sha(newbase)==sha(expected_base) and sha(newpatch)==sha(expected_patch)
    recipe=read(BASE/'composites/F02-CANDIDATE.json');recipe['layers'][0]['source']=newbase.relative_to(APP).as_posix();recipe['layers'][0]['sha256']=sha(newbase)
    import sys;sys.path.insert(0,str(APP/'tools'));from export_locked_frame import compose_locked
    final,log=compose_locked(recipe,APP);out=target/'final.png';final.save(out);expected_final=BASE/'composites/F02-CANDIDATE.png';assert sha(out)==sha(expected_final)
    rows=[{'source':p.relative_to(BASE).as_posix(),'sha256':sha(p),'byte_equal':True} for p in [expected_base,expected_patch,expected_final]]
    spec=importlib.util.spec_from_file_location('r038_apng_replay_r039',BASE.parent/'R038/build_clips.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.BASE=target
    clips=read(BASE/'checks/diagnostic-clips.json')['files']
    for group,first in [('CONTROL',original),('CANDIDATE',final)]:
        images=[first,Image.open(BASE/'inputs/F03-B-style-context1254.png').convert('RGBA'),Image.open(BASE/'inputs/F04-common1254.png').convert('RGBA')]
        name=group+'-three-once.apng';p=target/name;module.apng(p,images,[90,140,65]);expected=BASE/'previews'/name
        assert sha(p)==sha(expected);assert next(c['sha256'] for c in clips if c['path'].endswith(name))==sha(p)
        rows.append({'source':expected.relative_to(BASE).as_posix(),'sha256':sha(p),'byte_equal':True})
    result={'status':'PASS','exact_raster_files':rows,'count':5,'new_image_calls':0,'guide_RGB_reads':log['guide_raster_reads'],'initial_canvas_rgba':log['initial_canvas_rgba'],
        'runtime_output':target.relative_to(APP).as_posix(),'metadata_scope':'Rasterresults exact; recipeaddresses intentionally pointtoruntime base, not claiming JSONbytes equal',
        'dependencies':{'python':platform.python_version(),'Pillow':pillow_version,'numpy':np.__version__},'art_acceptance':'NOT_INFERRED'}
    payload=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode();(target/'receipt.json').write_bytes(payload)
    if args.receipt:
        args.receipt.parent.mkdir(parents=True,exist_ok=True)
        with args.receipt.open('xb') as stream:stream.write(payload)
    print(json.dumps({'status':'PASS','exact_raster_files':5,'new_image_calls':0}))


if __name__=='__main__':main()
