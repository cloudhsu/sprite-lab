"""Replay retained retained raws into a fresh runtime directory; zero model calls."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def replay(output):
    output=Path(output).resolve()
    if not output.is_relative_to((APP/'runtime').resolve())or output.exists():
        raise ValueError('Use a fresh destination within this lab runtime')
    checkpoint=BASE/'checkpoints/C001'
    verified=0
    if checkpoint.exists():
        manifest=json.loads((checkpoint/'manifest.json').read_text(encoding='utf-8'))
        assert sha(checkpoint/'inventory.json')==manifest['inventory_sha256']
        for row in json.loads((checkpoint/'inventory.json').read_text(encoding='utf-8')):
            p=(BASE/row['path']).resolve()
            assert p.is_relative_to(BASE)and sha(p)==row['sha256']and p.stat().st_size==row['bytes']
            verified+=1
    exporter=BASE/'pipeline-snapshots/export_pose_atlas.py'
    spec=importlib.util.spec_from_file_location('pinned_r010_exporter',exporter)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    pngs=0;arms=[]
    for arm in ['A', 'B']:
        guide='W-action-atlas.png'
        job=BASE/'attempts'/f'POSE-R010-W-ATLAS-{arm}-A01'
        metadata=json.loads((job/'gui-result.json').read_text(encoding='utf-8'))
        assert sha(job/'raw.png')==metadata['raw_sha256']
        old=BASE/f'exports/{arm}/W';new=output/arm/'W'
        binding=json.loads((old/'source-binding.json').read_text(encoding='utf-8'))
        assert binding['exporter_sha256']==sha(exporter)
        recipe=module.extract(job/'raw.png',new,BASE/'guides'/guide)
        for p in sorted(old.rglob('*.png')):
            assert p.read_bytes()==(new/p.relative_to(old)).read_bytes(),str(p)
            pngs+=1
        assert recipe['animation']['decoded_pixels_equal_selected']
        arms.append({'arm':arm,'raw_sha256':metadata['raw_sha256'],'cell':recipe['cell'],'duration_ms':745})
    receipt={'status':'PASS_DETERMINISTIC_REPLAY_NOT_ART_ACCEPTANCE','frozen_files_verified':verified,
             'pngs_byte_identical':pngs,'animations':2,'model_calls':0,'arms':arms}
    (output/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);replay(p.parse_args().output)
