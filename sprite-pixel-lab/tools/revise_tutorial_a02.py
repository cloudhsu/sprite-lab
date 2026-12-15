"""Preserve the first public tutorial and append corrected pupil facts / final candidate boards."""
from pathlib import Path
import hashlib,json,sys
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];APP=ROOT/'sprite-pixel-lab';META=APP/'research/publications/PIXEL-SERIES/posts/X001'
sys.path.insert(0,str(ROOT/'tools'))
from build_followup_devlogs_20261215 import build

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def row(p,**extra):return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),**extra}

def board(paths,labels,target,crop=None,scale=3,bg='#ece8dc'):
    images=[]
    for p in paths:
        with Image.open(p) as im:images.append(im.convert('RGBA').crop(crop) if crop else im.convert('RGBA'))
    w,h=images[0].size;out=Image.new('RGB',((w*scale+26)*2,h*scale+46),bg);draw=ImageDraw.Draw(out);f=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',22)
    for i,(im,label) in enumerate(zip(images,labels)):
        im=im.resize((w*scale,h*scale),Image.Resampling.NEAREST);x=i*(w*scale+26)+13;out.paste(im,(x,0),im)
        draw.text((x,h*scale+6),label,font=f,fill='#ece8dc' if bg=='#252b3a' else '#203c42')
    if target.exists():raise FileExistsError(target)
    out.save(target)

def main():
    old=META/'TUTORIAL-A01';story=json.loads((old/'story.json').read_bytes());receipt=json.loads((old/'build-receipt.json').read_bytes());archive=old/'public';archive.mkdir(exist_ok=False);mapping=[]
    for r in receipt['artifacts']:
        if sha(ROOT/r['path'])!=r['sha256']:raise ValueError('Author edit detected; stop replacement')
    for r in receipt['artifacts']:
        p=ROOT/r['path'];target=archive/p.name;p.rename(target);mapping.append({'original_path':r['path'],'archive_path':target.relative_to(ROOT).as_posix(),'sha256':sha(target)})
    (old/'archive-map.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    run=APP/'research/experiments';boards=run/'R002/comparisons'
    board([run/'R002/A02/final.png',run/'R003/A03/final.png'],['Normal / 106px','Chibi / 76px'],boards/'final-pair-a03.png')
    board([run/'R003/A01/final.png',run/'R003/A03/final.png'],['Q A01 eyes','Q A03 eyes'],boards/'q-eye-revision-a03.png',crop=(46,58,82,78),scale=8)
    board([run/'R002/A02/final.png',run/'R003/A03/final.png'],['Normal / 106px','Chibi / 76px'],boards/'dark-final-pair-a03.png',bg='#252b3a')
    story['facebook']=story['facebook'].replace('後來只補了眼內8個像素的瞳點，讓視線有落點。','先只改眼內8個像素：6點加深、2點提亮。覆核後又發現暗點偏向鼻側，再只改眼內23點整理瞳位；兩次眼區外都沒有變。')
    story['threads'][1]=story['threads'][1].replace('Q版補眼內8像素','Q版先改眼內8像素（6深2亮），再改23點整理瞳位')
    story['threads'][2]=story['threads'][2].replace('一般版眼神還弱，精確握柄也看不清','一般版眼神還弱，Q版精確視線與兩版握柄也看不清')
    story['cards'][0]['images']=[row(boards/'final-pair-a03.png',height=430,resample='NEAREST')]
    story['cards'][4]={'title':'4 Q版重畫，眼睛也要再看','body':'先只改眼內8點：6點加深、2點提亮。再整理偏內的瞳位，改23點，眼區外0變動。原尺寸仍要能讀到視線。','images':[row(boards/'q-eye-revision-a03.png',height=370,resample='NEAREST')]}
    story['cards'][5]['images']=[row(boards/'dark-final-pair-a03.png',height=430,resample='NEAREST')]
    story['sources'] += [row(run/'R003/RESULTS-A03.md'),row(run/'R003/revision-A03.json')]
    new=META/'TUTORIAL-A02';new.mkdir(exist_ok=False);p=new/'story.json';p.write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');build(p)
    meta_path=META/'post.json';meta=json.loads(meta_path.read_bytes());meta.update(source_record=p.relative_to(ROOT).as_posix(),sources=story['sources'])
    meta_path.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    # This file is a current viewer projection, not a frozen output.
    catalog_path=APP/'viewer/paintings.json';catalog=json.loads(catalog_path.read_bytes());q=next(x for x in catalog['studies'] if x['id']=='R003')
    s=json.loads((run/'R003/drawing-A03.json').read_bytes());r=json.loads((run/'R003/A03/receipt.json').read_bytes())
    q['variants'].append({'id':'A03','height_px':r['measured_body_height_px'],'operations':r['command_count'],'source':'../research/experiments/R003/drawing-A03.json',
      'stages':[{'label':n,'path':'../research/experiments/R003/A03/'+n+'.png'} for n in ['01-base','02-shading','03-details','final']],
      'layers':[{'id':l['id'],'path':'../research/experiments/R003/A03/layers/'+l['id']+'.png'} for l in s['layers']]})
    catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()
