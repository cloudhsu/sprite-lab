"""Contact sheets: every exposure of the Layer Lab above the same exposure of this lab, all at one scale. No text on them.
usage: python sheet.py <run folder>      writes comparison.png and comparison/<direction>.png into the run"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import COMPOSITES
ORDER = 'SE E NE N NW W SW S'.split()
BG = (203, 207, 202, 255)


def cell(p, w, h):
    im = Image.open(p).convert('RGBA')
    box = Image.new('RGBA', im.size, BG)
    box.alpha_composite(im)
    return box.crop((97, 130, 1157, 1137)).resize((w, h), Image.LANCZOS).convert('RGB')


def pair(run, d, w, h):
    out = Image.new('RGB', (8 * w, 2 * h + 1), (150, 156, 152))
    for f in range(8):
        out.paste(cell(f'{COMPOSITES}/{d}/F{f + 1:02d}.png', w, h), (f * w, 0))
        out.paste(cell(f'{run}/frames/{d}/F{f + 1:02d}.png', w, h), (f * w, h + 1))
    return out


def main():
    run = sys.argv[1]
    ds = [d for d in ORDER if os.path.exists(f'{run}/frames/{d}')]
    os.makedirs(f'{run}/comparison', exist_ok=True)
    out = Image.new('RGB', (1600, 385 * len(ds)), (90, 96, 92))
    for i, d in enumerate(ds):
        out.paste(pair(run, d, 200, 190), (0, i * 385))
        pair(run, d, 320, 304).save(f'{run}/comparison/{d}.png', optimize=True)
    out.save(f'{run}/comparison.png', optimize=True)


if __name__ == '__main__':
    main()
