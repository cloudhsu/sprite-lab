"""Copy frozen parents and diagnose source contribution before choosing a repair."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))

def save(p, v):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf8') as f:
        json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    for d in ['inputs','diagnostics','contracts','checks','reviews','layers','composites','previews']:
        (BASE/d).mkdir(exist_ok=True)
    old=read(APP/'evidence/experiments/R038/inputs/F03-CANDIDATE.json')
    copies=[(x['source'], x['id']+'1254.png') for x in old['layers']]
    copies += [('evidence/experiments/R037/composites/CANDIDATE.png','PARENT-composite1254.png'),
      ('evidence/experiments/R037/layers/CANDIDATE/RIGHT-complete1254.png','RIGHT-complete1254.png'),
      ('evidence/experiments/R037/inputs/complete-arm1024.png','complete-arm1024.png'),
      ('evidence/experiments/R037/inputs/complete-weapon1024.png','complete-weapon1024.png'),
      ('evidence/experiments/R038/inputs/F03-CANDIDATE.json','PARENT-recipe.json'),
      ('evidence/experiments/R037/contracts/trial-v1.json','R037-trial.json'),
      ('evidence/experiments/R037/reviews/astra-final-review.json','R037-review.json'),
      ('METHOD.md','METHOD-used.md'),('runtime/generation-hold.json','hold-before.json')]
    rows=[]
    for src,name in copies:
        dest=BASE/'inputs'/name;assert not dest.exists();shutil.copyfile(APP/src,dest)
        rows.append({'source':src,'copy':dest.relative_to(APP).as_posix(),'sha256':sha(dest),'bytes':dest.stat().st_size})
    save(BASE/'inputs/source-manifest.json',{'status':'COPIED_BEFORE_REPAIR','files':rows})
    layers=[Image.open(BASE/'inputs'/(x['id']+'1254.png')).convert('RGBA') for x in old['layers']]
    full=Image.new('RGBA',(1254,1254));withoutcap=full.copy()
    for i,im in enumerate(layers):
        full.alpha_composite(im)
        if i!=4:withoutcap.alpha_composite(im)
    assert np.array_equal(np.asarray(full),np.asarray(Image.open(BASE/'inputs/PARENT-composite1254.png')))
    socket=np.asarray(layers[2]);cap=np.asarray(layers[4]);points=[]
    for x,y in [(533,596),(538,598),(555,602),(555,601),(548,596),(560,597),(558,610)]:
        points.append({'xy':[x,y],'layers':{v['id']:np.asarray(im)[y,x].tolist() for v,im in zip(old['layers'],layers)}})
    save(BASE/'diagnostics/source-attribution.json',{'status':'PRE_TRIAL_SOURCE_DIAGNOSIS','coordinate_system':'Native1254 top-left xy; half-open boxes','observations':points,'counterfactual':'Remove only top cap; same visible purple band remains. Source not yet repaired.','cause_of_purple':'UNKNOWN; do not assume chroma-key residue','initial_hypothesis_corrected':'PAULDRON low-alpha hypothesis does not explain main lower-arc band. SOCKET implicated, including near-opaque pixels.'})
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',18)
    box=(514,580,574,614)
    board=Image.new('RGB',(1200,720),'#10202a');d=ImageDraw.Draw(board)
    for i,(label,im) in enumerate([('原合成',full),('只移開最上層肩甲',withoutcap),('袖座單層',layers[2]),('肩甲單層',layers[4])]):
        bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im)
        crop=bg.crop(box).resize((480,272),Image.Resampling.NEAREST)
        x=20+(i%2)*600;y=35+(i//2)*350;board.paste(crop,(x,y));d.text((x,y-25),label+'：同一原生座標窗 x514–574／y580–614',font=font,fill='white')
    board.save(BASE/'diagnostics/source-attribution-8x.png')
    save(BASE/'reviews/astra-source-localization.json',{'source':'Actual existing /root/astra_art_review response; root transcription','status':'SOURCE_LOCALIZED_NOT_REPAIR_ACCEPTED','target_layer':'SOCKET-below-sleeve','search_roi':[530,594,558,605],'affected_arc':[[533,596],[538,598],[555,602]],'near_opaque_example':{'xy':[555,601],'rgba':[112,28,137,253]},'protect':[[548,596],[560,597]],'low_alpha_nonproof':{'xy':[558,610],'alpha':2},'recommendation':'Local RGB-only same-cloth donor contrast; preserve alpha/coords/other4layers; three backgrounds native and512 fullbody; root must preregister actual mask and donor before repair.','joint':'Readable; do not move','purple_origin':'UNKNOWN','owner_acceptance':'NOT_REVIEWED'})
    print('R044_PARENTS_COPIED',len(rows),'SOURCE_ATTRIBUTION_REPLAY_EXACT')

if __name__=='__main__':main()
