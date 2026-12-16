"""X009 A02: keep non-square raw aspect ratios; preserve root's prior draft."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageOps
import build_followup_devlogs_20261215 as b
ROOT=Path(__file__).resolve().parents[1];APP=ROOT/'sprite-pixel-lab';BASE=APP/'research/experiments/R013';POST=APP/'research/publications/PIXEL-SERIES/posts/X009';OLD=POST/'REFERENCE-A01';NEW=POST/'REFERENCE-A02'
story=json.loads((OLD/'story.json').read_bytes());receipt=json.loads((OLD/'build-receipt.json').read_bytes())
for row in receipt['artifacts']:
    if b.sha(ROOT/row['path'])!=row['sha256']:raise ValueError('Preserve author changes')
NEW.mkdir();(NEW/'media').mkdir();(NEW/'before').mkdir()
for row in receipt['artifacts']:
    source=ROOT/row['path'];(NEW/'before'/(source.name+'.snapshot')).write_bytes(source.read_bytes())
data=json.loads((BASE/'analysis-index.json').read_bytes());samples={s['sample_id']:s for s in data['samples']}
order=['ORIGINAL-A01','ACCEPTED-B01','ORIGINAL-A02','ACCEPTED-B02'];labels=['原參照1／raw','B參照1／raw','原參照2／raw','B參照2／raw']
canvas=Image.new('RGBA',(1648,458),'#eee9df');draw=ImageDraw.Draw(canvas)
for i,(key,label)in enumerate(zip(order,labels)):
    raw=Image.open(ROOT/samples[key]['raw_path']).convert('RGBA');scaled=ImageOps.contain(raw,(384,384),Image.Resampling.NEAREST)
    canvas.alpha_composite(scaled,(i*412+14+(384-scaled.width)//2,(384-scaled.height)//2))
    draw.text((i*412+14,392),label,font=b.font(19),fill='#203c42')
source=NEW/'media/four-raw-proportional.png';canvas.convert('RGB').save(source)
story['cards'][4]['images']=[{'path':source.relative_to(ROOT).as_posix(),'sha256':b.sha(source),'height':390,'resample':'NEAREST'}]
story['cards'][4]['body']='原圖依實際比例縮覽。原參照1199×1312，B參照1122×1402；整張PNG不相同，不代表已排除局部照抄或證明跨姿勢泛化。新成品均待驗收。'
old_text='這個數字只描述靜態副本，不代表新姿勢或動畫能成功。'
new_text='這個數字只比整張RGBA畫布，包含尺寸，不排除局部照抄或移位。原參照回圖是1199×1312，B參照回圖是1122×1402，機制未明；圖卡改按真實比例縮覽，不把原圖拉成同一正方形，也不據此保證新姿勢或動畫。'
if old_text not in story['facebook']:raise ValueError('Draft wording changed')
story['facebook']=story['facebook'].replace(old_text,new_text)
story['threads'][2]=story['threads'][2].replace('先看原圖，再看BOX。','原圖實際尺寸也不同；整張畫布比對不等於排除局部照抄。先看原圖，再看BOX。')
amend=BASE/'amendments/RAW-DIMENSIONS-20261216-A01.json';story['sources'].append({'path':amend.relative_to(ROOT).as_posix(),'sha256':b.sha(amend)})
new_story=NEW/'story.json';new_story.write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
public=APP/'devlogs'/story['folder']
for name in ['發文內容.txt','05_結果與限制.png']:
    target=(public/name).resolve()
    if not target.is_relative_to(APP/'devlogs'):raise ValueError('Unexpected target')
    expected=next(r['sha256']for r in receipt['artifacts']if ROOT/r['path']==target)
    if b.sha(target)!=expected:raise ValueError('Author edited draft')
    target.unlink()  # Exact two unpublished root files, byte backups above; never recursive.
b.build(new_story)
meta=POST/'post.json';(NEW/'before/post.json.snapshot').write_bytes(meta.read_bytes());obj=json.loads(meta.read_bytes());obj['source_record']=new_story.relative_to(ROOT).as_posix();meta.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(NEW/'layout-amendment.json').write_text(json.dumps({'reason':'Raw sources are non-square; preserve aspect ratio instead of square resize. Clarify full-canvas duplicate metric.','old_draft':'REFERENCE-A01','current_draft':'REFERENCE-A02','raw_or_BOX_rewritten':False,'old_public_artifacts_backed_up':7,'changed_public_files':['發文內容.txt','05_結果與限制.png']},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
