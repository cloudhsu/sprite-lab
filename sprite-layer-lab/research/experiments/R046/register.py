"""Freeze verified old-cap core, four-stage comparison and one candidate budget."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
import numpy as np
from scipy.ndimage import label
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))

def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    assert not (BASE/'layers').exists()
    for d in ['inputs','contracts','checks','reviews','previews','composites']:(BASE/d).mkdir(exist_ok=True)
    parent=APP/'evidence/experiments/R045';assert sha(parent/'checkpoints/C001/inventory.json')=='7fc77c2ea14b2512594e7c1096073a044073bc7472cb9168553b23b155118cfd'
    recipe=read(parent/'composites/OMIT-TOP-DIAGNOSTIC.json');assert len(recipe['layers'])==5
    body=recipe['layers'][2];a=np.asarray(Image.open(APP/body['source']).convert('RGBA'));rgb=a[:,:,:3].astype('int16')
    roi=np.zeros(a.shape[:2],bool);roi[570:641,636:724]=True
    neutral=roi&(a[:,:,3]>=200)&(rgb.mean(2)>=85)&(np.ptp(rgb,axis=2)<=40)
    lab,n=label(neutral,np.ones((3,3)));seed=[674,610];selected=lab[seed[1],seed[0]];assert selected>0
    mask=lab==selected;assert mask.any();Image.fromarray(mask.astype('uint8')*255).save(BASE/'contracts/verified-metal-core-mask1254.png')
    # Diagnostic colour overlay only; never an input to production composition.
    im=Image.new('RGBA',(1254,1254),'#007f7f');im.alpha_composite(Image.fromarray(a));overlay=np.array(im);overlay[mask,:3]=[255,190,30]
    crop=Image.fromarray(overlay).crop((625,558,725,646)).resize((600,528),Image.Resampling.NEAREST);crop.save(BASE/'previews/registered-metal-core-mask6x.png')
    files=[]
    for p in [parent/'checkpoints/C001/inventory.json',parent/'outcome.json',parent/'reviews/astra-ablation.json',parent/'checks/native-arc-attribution.json',parent/'composites/CONTROL.png',parent/'composites/OMIT-TOP-DIAGNOSTIC.png',parent/'composites/OMIT-TOP-DIAGNOSTIC.json']:
        files.append({'path':p.relative_to(APP).as_posix(),'sha256':sha(p)})
    for v in recipe['layers']:files.append({'path':v['source'],'sha256':v['sha256']})
    for role,v in recipe['source_cells'].items():
        for key in ['path','raw']:
            if key in v:files.append({'path':v[key],'sha256':sha(APP/v[key]),'role':'Retained complete parent '+role+' '+key})
    for name,path in [('METHOD-used.md','METHOD.md'),('hold-before.json','runtime/generation-hold.json')]:
        shutil.copyfile(APP/path,BASE/'inputs'/name);files.append({'path':path,'sha256':sha(APP/path),'copy':'inputs/'+name})
    alpha=a[mask,3];yy,xx=np.where(mask)
    save(BASE/'contracts/trial-v1.json',{'id':'R046-NE-F03-OLD-CAP-PARTITION-ORDER','status':'FROZEN_TRIAL','method_used':'0.31','case':'atk01 NE/F03','source_parent':'R045 frozen44files; R016-V002 original6layer frame remains available','hypothesis':'Verified oldBODYmetal core can be separate RGBA ownership with exact same-position replay. Moving this one component above sleeve may preserve singlecap appearance without a duplicate newcap.','mask':{'path':'contracts/verified-metal-core-mask1254.png','sha256':sha(BASE/'contracts/verified-metal-core-mask1254.png'),'pixels':int(mask.sum()),'native_bbox':[int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1],'selection':'NativeBODY ROI[636,570,724,641),alpha>=200,meanRGB>=85,RGBspread<=40,8connectedcomponent at(674,610); no dilation or feather.','alpha_range':[int(alpha.min()),int(alpha.max())],'meaning':'Verified neutral-metal core only, not full anatomical cap segmentation. Mixed/dark/unknown boundary retainedBODY.'},'inputs':files,'baseline_recipe':'evidence/experiments/R045/composites/OMIT-TOP-DIAGNOSTIC.json','comparisons':[{'id':'A-ORIGINAL-DUPLICATE','purpose':'FrozenR045originalsixlayer control, existing'}, {'id':'B-SINGLE-CAP-BASELINE','purpose':'FrozenR045topoff five layers; sourcechoice effect A→B'}, {'id':'C-SPLIT-ORIGINAL-POSITION','purpose':'BODYbinarypartition then core immediatelyafterBODY; exact B replay required'}, {'id':'D-SPLIT-ABOVE-SLEEVE','purpose':'Same BODY/core raster bytes as C, only core layer moves after RIGHT-front; one diagnostic candidate'}],'changed_factors_separated':'A→B removesredundant newsource; B→C changesownership only; C→D only changeslayerorder. Do not attribute all visualimprovement to extraction/order.','criteria':['BODYremaining+coreuint16 perchannel reconstruct originalexactly','No alpha masking multiplication or source RGB edit','C allRGBA equal B','D differs C only where core overlaps later SOCKET/RIGHT-front, otherwise exact','A/B sourceeffect separate from C/D order effect','Astra one silverarc, sleeve/upback continuous, no new gap or swallowed cloth','Zero3DguideRGB; new transparentcanvas, originalpivot/xy'],'budgets':{'image_tool_calls':0,'new_source_images':0,'art_candidates':1,'core_masks':1},'stop':['Any hash/partition/replay/support violation','Core source identity rejected byAstra','OneD exported and reviewed; no adjustmask after seeing candidate'],'unknowns':['Mixedboundary remainsBODY','Full hiddenbody not reconstructed','Otherframes/directions unmodified','Full8x8 and owner acceptance incomplete'],'operator_sha256':sha(BASE/'partition_core.py'),'owner_acceptance':'NOT_REVIEWED'})
    print(json.dumps({'status':'R046_PREREGISTERED_BEFORE_CANDIDATE','mask_pixels':int(mask.sum()),'bbox':[int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1],'alpha_range':[int(alpha.min()),int(alpha.max())],'trial_sha256':sha(BASE/'contracts/trial-v1.json')}))

if __name__=='__main__':main()
