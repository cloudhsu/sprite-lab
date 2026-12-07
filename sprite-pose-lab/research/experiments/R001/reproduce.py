"""Verify the frozen round and copy two exact diagnostic sprites to a new replay.

This replays retained outputs, not image-model generation or art acceptance.
"""
from pathlib import Path
import argparse
import hashlib
import json

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    target=(APP/args.output).resolve()
    if target.parent!=(APP/'runtime').resolve() or not target.name.startswith('REPLAY-') or target.exists():
        raise SystemExit('Require a new direct runtime/REPLAY-* directory inside pose lab')
    inventory_path=BASE/'checkpoints/C001/inventory.json'
    inventory=json.loads(inventory_path.read_text(encoding='utf-8'))
    for row in inventory['files']:
        source=(BASE/row['path']).resolve()
        if not source.is_relative_to(BASE.resolve()) or sha(source)!=row['sha256']:
            raise SystemExit('Frozen source mismatch: '+row['path'])
    target.mkdir(parents=True,exist_ok=False)
    copies=[]
    for arm in ['A','B']:
        source=BASE/'attempts'/f'POSE-R001-SE-F05-{arm}-A01/raw.png'
        destination=target/f'candidate-{arm}.png'
        with destination.open('xb') as stream:stream.write(source.read_bytes())
        if destination.read_bytes()!=(BASE/'exports'/f'candidate-{arm}.png').read_bytes():
            raise SystemExit('Retained export differs from raw')
        copies.append({'arm':arm,'sha256':sha(destination),'path':destination.name})
    receipt={'status':'EXACT_RETAINED_SPRITES_REPLAYED','frozen_files_verified':len(inventory['files']),
             'inventory_sha256':sha(inventory_path),'copies':copies,'image_calls':0,'new_candidates':0,'owner_review':'NOT_REVIEWED'}
    (target/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt))


if __name__=='__main__':
    main()
