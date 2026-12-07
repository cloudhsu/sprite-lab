"""Verify frozen rounds; replay deterministic cell exports in a fresh directory.

This does not regenerate AI art or claim the unknown image-model seed is
reproducible. Original raw images are the immutable replay inputs.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import platform
import sys
from PIL import __version__ as pillow_version

APP=Path(__file__).resolve().parents[3]


def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);parser.add_argument('--rounds',nargs='+',required=True);args=parser.parse_args()
out=Path(args.output).resolve();assert out.is_relative_to(APP/'runtime') and not out.exists(),'Fresh pose runtime destination required';out.mkdir(parents=True)
freeze=module('pose_freeze',APP/'tools/freeze_pose_round.py');export=module('pose_export',APP/'tools/export_pose_atlas.py')
verified=[];replayed=[]
for rid in args.rounds:
    verified.append(freeze.verify(rid));base=APP/'evidence/experiments'/rid
    for recipe_path in sorted((base/'exports').glob('*/extraction.json')):
        direction=recipe_path.parent.name;job=base/'attempts'/f'POSE-{rid}-{direction}-ATLAS-A01/raw.png'
        if not job.exists():continue
        target=out/rid/direction;r=export.extract(job,target,base/'guides'/f'{direction}-action-atlas.png')
        expected=json.loads(recipe_path.read_text(encoding='utf-8'))
        assert r==expected,'Deterministic extraction recipe changed: '+rid+'/'+direction
        for p in target.rglob('*.png'):
            original=recipe_path.parent/p.relative_to(target)
            assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(original.read_bytes()).digest(),str(p)
        replayed.append({'round':rid,'direction':direction,'all_png_bytes_match':True,'animation_decoded_pixels_match':r['animation']['decoded_pixels_equal_selected']})
receipt={'scope':'Frozen evidence verification and exact deterministic extraction/playback; zero model calls, not AI-art regeneration','python':platform.python_version(),'pillow':pillow_version,'verified':verified,'replayed':replayed}
(out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))
