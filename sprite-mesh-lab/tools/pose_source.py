"""Whole figures of the Pose Lab, read only: 8 frames for each direction of one slash."""
import json
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
POSE = os.path.join(ROOT, 'sprite-pose-lab')
SEQUENCE = {d: 'ATLAS-V002' for d in 'N NE E SE S SW NW'.split()} | {'W': 'ATLAS-W-P011'}      # west: the later repair, whose sword tip is whole
FRAMES = [f'F{i:02d}' for i in range(1, 9)]
_all = {}


def record(d, f, sequence=None):
    if not _all:
        for s in json.load(open(os.path.join(POSE, 'viewer/catalog.json'), encoding='utf-8'))['sequences']:
            for k, v in s['directions'].items():
                _all[s['id'], k] = {x['id']: x for x in v.get('frames', [])}
    return _all[sequence or SEQUENCE[d], d][f]


def path(d, f, sequence=None):
    """from the repository root"""
    return 'sprite-pose-lab/research/' + record(d, f, sequence)['raw'].split('../evidence/')[1]


def picture(d, f, sequence=None):
    return Image.open(os.path.join(ROOT, path(d, f, sequence))).convert('RGBA')


def sole(im):
    return int(np.where((np.asarray(im)[..., 3] > 127).any(1))[0][-1])


def tall(d):
    """hair top to sole of the standing frame F01, without the sword: the first row that holds hair wider than a blade"""
    a = np.asarray(picture(d, 'F01')).astype(int)
    p = a[..., :3]
    hair = (a[..., 3] > 200) & (p.min(2) > 150) & (p.max(2) - p.min(2) < 34)
    rows = np.where(hair.sum(1) > 6)[0]
    return sole(picture(d, 'F01')) - int(rows[0])
