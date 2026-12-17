"""No graph/model: inspect the pinned core PNG decoder's numeric mask values."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parent;LAB=BASE.parents[2]
sys.path.insert(0,str(LAB/'runtime/ComfyUI'))
sys.argv=['mask-reader-probe','--cpu','--offline','--disable-all-custom-nodes']
from comfy_api.latest._input_impl.video_types import VideoFromFile

out=BASE/'mask-reader-probe';out.mkdir(exist_ok=False)
rows=[]
for name in ['mask-full.png','mask-head.png']:
    original=BASE/'inputs'/name;target=out/('rgb-'+name)
    with Image.open(original) as im:im.convert('RGB').save(target)
    for path in [original,target]:
        components=VideoFromFile(str(path)).get_components();a=components.images.numpy()[0,:,:,0]
        support=np.array(Image.open(original))>0;white=a[support];black=a[~support]
        rows.append({'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'decoder':'pinned InputImpl.VideoFromFile.get_components.images',
            'white_min':float(white.min()),'white_max':float(white.max()),'black_min':float(black.min()),'black_max':float(black.max()),
            'white_exactly_one':int((white==1).sum()),'white_count':int(support.sum()),'black_exactly_zero':int((black==0).sum()),'dtype':str(a.dtype)})
(out/'result.json').write_text(json.dumps({'graphs':0,'models':0,'rows':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows,ensure_ascii=False))
