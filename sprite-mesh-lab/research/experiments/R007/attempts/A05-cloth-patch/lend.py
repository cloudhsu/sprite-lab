"""East, ready picture: the body of R004 stays as it is; only where its small piece of plate was drawn, the cloth that R006 put under it is set in.
usage: python lend.py      writes lent/E-1-body.png"""
import json
import os

import numpy as np
from PIL import Image, ImageFilter

RUN = os.path.dirname(os.path.abspath(__file__))
R4 = os.path.join(RUN, '..', 'R004/layers/E-1')
m = json.load(open(f'{RUN}/lent/E-1.json', encoding='utf-8'))
old, at = (Image.open(f'{R4}/body.png').convert('RGBA'), json.load(open(f'{R4}/layers.json', encoding='utf-8'))['layers']['body']['at'])
page = lambda im, xy: (lambda c: (c.paste(im, tuple(xy)), c)[1])(Image.new('RGBA', (1672, 1672)))
new = page(Image.open(f'{RUN}/lent/cloth-from-R006.png').convert('RGBA'), m['cloth_at'])
piece = page(Image.open(f'{RUN}/lent/E-1-own-piece.png').convert('RGBA'), m['own_piece_at']).getchannel('A').point(lambda v: 255 * (v > 0))
soft = piece.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(2))
a, b = (np.asarray(page(old, at)).astype(np.float32), np.asarray(new).astype(np.float32))
k = (np.asarray(soft) / 255 * (a[..., 3] > 0) * (b[..., 3] > 250))[..., None]
c = a.copy()
c[..., :3] = a[..., :3] * (1 - k) + b[..., :3] * k      # the outline of the body is not touched
x, y = at
Image.fromarray(c.round().astype(np.uint8)).crop((x, y, x + old.width, y + old.height)).save(f'{RUN}/lent/E-1-body.png')
print('changed', int((k > 0).sum()), 'of', int((a[..., 3] > 0).sum()))
