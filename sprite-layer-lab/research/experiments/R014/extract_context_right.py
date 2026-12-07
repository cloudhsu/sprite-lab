"""Use the existing shared magenta-key helper; preserve raw, masks and exact deltas."""
from pathlib import Path
import hashlib,importlib.util,json
import numpy as np
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
helper=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\scripts\sprite2d\sprite2d_pixels.py')
spec=importlib.util.spec_from_file_location('shared_sprite_pixels',helper);pixels=importlib.util.module_from_spec(spec);spec.loader.exec_module(pixels)
job=r/'attempts/R014-NW-RIGHT-CONTEXT-A02';raw=job/'raw.png';response=json.loads((job/'response.txt').read_text(encoding='utf-8'));assert sha(raw)==sha(Path(response['raw_source']))
source=np.array(Image.open(raw).convert('RGBA'));clean=pixels.key_magenta(source.copy(),90,160)
# Invisible RGB is not final visible art; normalize it only in derived sources.
clean[clean[:,:,3]==0]=0
delta=np.any(source!=clean,axis=2);changed_visible=(source[:,:,3]>0)&delta
kept=np.any(source!=clean,axis=2)&(clean[:,:,3]>0);assert not kept.any(),'Key must not repaint retained visible art.'
dest=r/'derived/RIGHT-CONTEXT-A02';dest.mkdir(parents=True,exist_ok=False);Image.fromarray(clean).save(dest/'keyed-atlas.png');Image.fromarray((changed_visible*255).astype('uint8')).save(dest/'removed-context-mask.png')
rows=[];keys=json.loads((r/'contracts/production-v1.json').read_text(encoding='utf-8'))['new_unique_phases']
assert clean.shape[:2]==(1024,1536)
for index,key in enumerate(keys):
 box=[(index%3)*512,(index//3)*512,(index%3+1)*512,(index//3+1)*512];tile=Image.fromarray(clean).crop(box);tile.save(dest/(key+'-native.png'));tile.resize((1254,1254),Image.Resampling.LANCZOS).save(dest/(key+'-complete.png'))
 a=np.array(tile);excess=np.minimum(a[:,:,0].astype('int16'),a[:,:,2].astype('int16'))-a[:,:,1]
 rows.append({'frame':key,'source_cell_box':box,'residual_magenta_pixels_alpha32_excess60':int(((a[:,:,3]>=32)&(excess>60)&(a[:,:,0]>100)&(a[:,:,2]>100)).sum()),
  'native_complete_sha256':sha(dest/(key+'-native.png')),'full_complete_sha256':sha(dest/(key+'-complete.png'))})
for name,color in [('light','#eef2ef'),('dark','#202934')]:
 bg=Image.new('RGBA',(1536,1024),color);bg.alpha_composite(Image.fromarray(clean));bg.convert('RGB').save(dest/('keyed-'+name+'.png'))
report={'id':'R014-CONTEXT-RIGHT-EXTRACTION-v1','raw_sha256':sha(raw),'exact_call_source_match':True,'shared_helper':str(helper),'shared_helper_sha256':sha(helper),
 'parameters':{'threshold':90,'edge_threshold':160},'visible_source_pixels_removed':int(changed_visible.sum()),'visible_retained_pixels_repainted':int(kept.sum()),
 'transparent_RGB_normalized_in_derived_only':True,'rows':rows,'limits':'One-keysemi-alphaambiguitynotresolved;lightdarkandactualthumb/guard/tip/lengthreviewrequired;geometrynotfinalRGB.'}
(r/'checks/RIGHT-CONTEXT-A02-extraction.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
