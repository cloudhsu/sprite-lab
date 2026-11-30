"""Reproduce only the reviewed white-backed boot excerpt, never model artwork."""
from pathlib import Path
import argparse
import hashlib
from PIL import Image,ImageDraw

BASE=Path(__file__).resolve().parent
parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args();out=Path(args.output)
assert not out.exists(),'Do not overwrite an existing artifact'
im=Image.open(BASE/'guides/F04-calibrated.png').convert('RGBA')
patch=Image.open(BASE/'guides/B-rear-boot-ankle-reference.png').convert('RGBA')
white=Image.new('RGBA',patch.size,'white');white.alpha_composite(patch);im.paste(white,(505,915))
ImageDraw.Draw(im).rectangle((505,915,590,990),outline='#b56b1d',width=2)
out.parent.mkdir(parents=True,exist_ok=True);im.convert('RGB').save(out)
actual=hashlib.sha256(out.read_bytes()).hexdigest();expected=hashlib.sha256((BASE/'guides/F04-calibrated-v2.png').read_bytes()).hexdigest()
assert actual==expected,'Guide reproduction bytes differ'
print(actual)
