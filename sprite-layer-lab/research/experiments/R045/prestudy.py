"""Locate the next shoulder composition defect in pinned existing directions."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))

def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    assert not (BASE/'prestudy/source-index.json').exists()
    (BASE/'prestudy').mkdir(exist_ok=True)
    cat=read(APP/'viewer/catalog.json');version=next(v for v in cat['versions'] if v['id']=='R016-V002')
    sys.path.insert(0,str(APP/'tools'));from export_locked_frame import compose_locked
    dirs=['N','NE','E','SE','S','SW','W','NW'];cases=[]
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',22)
    for phase in ['F03','F05']:
        board=Image.new('RGBA',(1600,1100),'#007f7f');draw=ImageDraw.Draw(board)
        for i,d in enumerate(dirs):
            frame=next(f for f in version['directions'][d]['frames'] if f['id']==phase)
            rp=(APP/'viewer'/frame['composition_record']).resolve();ip=(APP/'viewer'/frame['image']).resolve();recipe=read(rp)
            im,log=compose_locked(recipe,APP);expected=Image.open(ip).convert('RGBA');assert np.array_equal(np.asarray(im),np.asarray(expected)),(d,phase)
            x=(i%4)*400;y=(i//4)*550
            bg=Image.new('RGBA',(1254,1254),'#007f7f');bg.alpha_composite(im)
            crop=(390,350,860,870);draw.text((x+8,y+5),d+'/'+phase+' native[390,350,860,870)',font=font,fill='white')
            board.alpha_composite(bg.crop(crop).resize((376,416),Image.Resampling.NEAREST),(x+8,y+45))
            cases.append({'direction':d,'frame':phase,'image':ip.relative_to(APP).as_posix(),'image_sha256':sha(ip),'recipe':rp.relative_to(APP).as_posix(),'recipe_sha256':sha(rp),'layers':[{'id':v['id'],'source':v['source'],'sha256':v['sha256']} for v in recipe['layers']],'control_replay_RGBA_changes':0,'raster_read_log':log,'display_native_window':list(crop),'display_scale':0.8,'display_only':True})
        board.save(BASE/'prestudy'/('eight-directions-'+phase+'-same-window.png'))
    save(BASE/'prestudy/source-index.json',{'id':'R045-PRETRIAL-SOURCE-SURVEY','status':'EXPLORATORY_NO_CANDIDATE','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'source_commit':'964187919195d9e9f4ddaa1c44f596d3d4623545','catalog_sha256':sha(APP/'viewer/catalog.json'),'selection':'All8directionsF03andF05, no case omission; currentR016-V002','cases':cases,'counts':{'fixed_cells':16,'image_calls':0,'new_candidates':0,'replayed_controls':16},'limits':'Fixed crop is viewing diagnostic only, not a coordinate transform or posture pass. Source attribution does not identify anatomy or infer missing internal pixels.'})
    print('R045_PRETRIAL_16_CONTROLS_REPLAY_EXACT_TWO_CONTACTS_NO_EDITS')

if __name__=='__main__':main()
