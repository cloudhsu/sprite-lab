"""Append X007 layout correction; hash-guard the unpublished root-authored card."""
from pathlib import Path
import io
import json
from PIL import Image, ImageDraw
import build_followup_devlogs_20261215 as b

ROOT=Path(__file__).resolve().parents[1]
POST=ROOT/'sprite-pixel-lab/research/publications/PIXEL-SERIES/posts/X007'
OLD=POST/'REPEAT-A01';NEW=POST/'LAYOUT-A02'
story=json.loads((OLD/'story.json').read_bytes());receipt=json.loads((OLD/'build-receipt.json').read_bytes())
for row in receipt['artifacts']:
    if b.sha(ROOT/row['path'])!=row['sha256']:raise ValueError('Preserve author edits')
NEW.mkdir();(NEW/'media').mkdir();(NEW/'before').mkdir()
target=ROOT/'sprite-pixel-lab/devlogs'/story['folder']/'06_這次心得.png'
(NEW/'before/06_這次心得.png.snapshot').write_bytes(target.read_bytes())
flow=Image.new('RGB',(960,460),'#eee9df');draw=ImageDraw.Draw(flow)
for i,(title,body) in enumerate([('R008：停止','1次呼叫，Style偏離\n0個有效B樣本'),('R009：讀檔再產','同封包／單次領取\n2次獨立生成'),('BOX後製','同色盤與規則\n不加局部修圖'),('分開判斷','原圖與小圖各自看\n新候選待作者驗收')]):
    y=15+i*110;draw.rounded_rectangle((10,y,950,y+96),radius=12,outline='#73908a',width=2)
    draw.text((28,y+20),title,font=b.font(30),fill='#203c42')
    draw.multiline_text((410,y+12),body,font=b.font(26),fill='#203c42',spacing=6)
source=NEW/'media/verified-workflow.png';flow.save(source)
story['cards'][5]['images'][0].update(path=source.relative_to(ROOT).as_posix(),sha256=b.sha(source))
new_story=NEW/'story.json';new_story.write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Same established card layout; only the flow diagram changes.
canvas=Image.new('RGBA',(1080,1350),'#f2f4ed');draw=ImageDraw.Draw(canvas)
draw.text((56,42),'2D 精靈圖研究',font=b.font(32),fill='#5c776f')
draw.text((56,100),story['theme'].split('｜',1)[1]+'-7',font=b.font(45),fill='#203c42')
card=story['cards'][5];title_end=b.wrapped(draw,card['title'],(56,300),968,size=43)
y=max(430,title_end+20);w,h=flow.size;scale=min(968/w,430/h);flow=flow.resize((round(w*scale),round(h*scale)),Image.Resampling.NEAREST)
canvas.alpha_composite(flow.convert('RGBA'),(56,y));y+=flow.height+22
end=b.wrapped(draw,card['body'],(56,y+10),968,size=31)
if end>1235:raise ValueError('Card overflow')
draw.line((56,1260,1024,1260),fill='#b9ccc0',width=2)
draw.text((56,1282),'X007 · 實測圖／診斷對照 · 文稿作者尚未驗收',font=b.font(23),fill='#58736a')
buffer=io.BytesIO();canvas.convert('RGB').save(buffer,format='PNG')
target.write_bytes(buffer.getvalue())
b.build(new_story)
meta=POST/'post.json';old=meta.read_bytes();(NEW/'before/post.json.snapshot').write_bytes(old)
data=json.loads(old);data['source_record']=new_story.relative_to(ROOT).as_posix();meta.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(NEW/'layout-amendment.json').write_text(json.dumps({'reason':'R009 title overlapped body in flow diagram; body column moved x350→410','old_public_card_sha256':b.sha(NEW/'before/06_這次心得.png.snapshot'),'new_card_sha256':b.sha(target),'unchanged_author_text':True,'other_five_cards_unchanged':True},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
