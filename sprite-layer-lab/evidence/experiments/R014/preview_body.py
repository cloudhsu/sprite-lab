from pathlib import Path
from PIL import Image
r=Path(__file__).resolve().parent
(r/'previews').mkdir(exist_ok=True)
raw=Image.open(r/'attempts/R014-NW-BODY-ATLAS-A01/raw.png').convert('RGBA')
for name,color in [('light','#eef2ef'),('dark','#202934')]:
 bg=Image.new('RGBA',raw.size,color);bg.alpha_composite(raw);bg.convert('RGB').save(r/f'previews/BODY-A01-{name}.png')
print('Actual-alpha BODY light/dark composites saved;raw retained.')
