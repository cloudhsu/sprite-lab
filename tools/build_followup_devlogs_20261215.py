"""Real-source cards for this research continuation; preserves all author files."""
from pathlib import Path
import argparse
import hashlib
import io
import json
from PIL import Image,ImageDraw,ImageFont
import add_cover_logo

ROOT=Path(__file__).resolve().parents[1]
LABELS=['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得']


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(n):return ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',n)


def wrapped(draw,text,xy,width,size=32):
    x,y=xy;face=font(size)
    for paragraph in text.split('\n'):
        line=''
        for char in paragraph:
            if line and draw.textlength(line+char,font=face)>width:
                draw.text((x,y),line,font=face,fill='#203c42');y+=size+14;line=''
            line+=char
        if line:draw.text((x,y),line,font=face,fill='#203c42')
        y+=size+14
    return y


def preserve(path,data):
    if path.exists():
        if path.read_bytes()!=data:raise ValueError('Preserve author artifact: '+str(path))
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(data)


def build(story_path):
    story_path=Path(story_path).resolve();story=json.loads(story_path.read_bytes())
    registry=json.loads((ROOT/'lab-registry.json').read_bytes())
    lab=next(x for x in registry['labs'] if x['id']==story['lab_id'])
    app=ROOT/lab['path'];folder=ROOT/lab['devlogs']/story['folder']
    if story['post_id'] not in {'L057','P018','X001','X002','X003','X004','X005','X006','X007','X008','X009','X010','X011','X012','X013','X014'} or not folder.name.startswith(story['post_id']+'_'):
        raise ValueError('This builder only owns the named continuation drafts')
    for row in story['sources']:
        if sha(ROOT/row['path'])!=row['sha256']:raise ValueError('Changed research source')
    if story['theme']!=lab['theme'] or len(story['cards'])!=6 or len(story['threads'])!=3:
        raise ValueError('Series contract')
    heading=f"【{story['theme']}-{story['number']}】"
    if not story['facebook'].startswith(heading+'\n') or not story['threads'][0].endswith(heading+' · 1/3'):
        raise ValueError('Numbered theme missing')
    separator='═'*22+'\nThreads：主文與依序回覆\n'+'═'*22
    text=story['facebook'].strip()+'\n\n'+separator+'\n\n'+'\n\n'.join(story['threads'])+'\n'
    if story.get('instagram'):
        text+='\n'+'═'*22+'\nInstagram：貼文文案\n'+'═'*22+'\n\n'+story['instagram'].strip()+'\n'
    outputs={folder/'發文內容.txt':text.encode('utf-8')}
    cards=[]
    for i,card in enumerate(story['cards']):
        canvas=Image.new('RGBA',(1080,1350),'#f2f4ed');draw=ImageDraw.Draw(canvas)
        draw.text((56,42),'2D 精靈圖研究',font=font(32),fill='#5c776f')
        subtitle=story['theme'].split('｜',1)[1]+f"-{story['number']}"
        draw.text((56,100),subtitle,font=font(45),fill='#203c42')
        title_end=wrapped(draw,card['title'],(56,300),968,size=43)
        y=max(430,title_end+20)
        for image_row in card.get('images',[]):
            path=ROOT/image_row['path']
            if sha(path)!=image_row['sha256']:raise ValueError('Changed image source')
            with Image.open(path) as im:
                im=im.convert('RGBA')
                if image_row.get('crop'):im=im.crop(image_row['crop'])
                w,h=im.size;scale=min(968/w,image_row.get('height',500)/h)
                resample=Image.Resampling.NEAREST if image_row.get('resample')=='NEAREST' else Image.Resampling.LANCZOS
                im=im.resize((round(w*scale),round(h*scale)),resample)
                canvas.alpha_composite(im,(56,y));y+=im.height+22
        end=wrapped(draw,card['body'],(56,y+10),968,size=31)
        if end>1235:raise ValueError('Card overflow: '+str(i+1))
        draw.line((56,1260,1024,1260),fill='#b9ccc0',width=2)
        review_label=story.get('artifact_review_label','作者尚未驗收')
        draw.text((56,1282),f"{story['post_id']} · 實測圖／診斷對照 · {review_label}",font=font(23),fill='#58736a')
        if i==0:add_cover_logo.apply(canvas)
        buf=io.BytesIO();canvas.convert('RGB').save(buf,format='PNG')
        path=folder/f'{i+1:02}_{LABELS[i]}.png';outputs[path]=buf.getvalue()
        cards.append({'path':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(buf.getvalue()).hexdigest(),
                      'source_images':card.get('images',[])})
    # Validate every existing author artifact before writing anything.
    for path,data in outputs.items():
        if path.exists() and path.read_bytes()!=data:raise ValueError('Author change: '+str(path))
    for path,data in outputs.items():preserve(path,data)
    metadata={'post_id':story['post_id'],'number':story['number'],'title':story['title'],
        'folder':folder.relative_to(app).as_posix(),'status':'draft',
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'},
        'threads_copy_format':'muse-three-part-v1','source_record':story_path.relative_to(ROOT).as_posix(),
        'sources':story['sources'],'style_reference':story['style_reference'],'published_platforms':[]}
    meta_path=ROOT/lab['post_metadata_root']/story['post_id']/'post.json'
    if not meta_path.exists():preserve(meta_path,(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n').encode())
    series_path=ROOT/lab['series'];series=json.loads(series_path.read_bytes())
    entry={'post_id':story['post_id'],'path':story['folder'],'metadata':meta_path.relative_to(ROOT).as_posix()}
    if not any(e['post_id']==story['post_id'] for e in series['entries']):
        series['entries'].append(entry);series_path.write_text(json.dumps(series,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    receipt={'status':'LOCAL_DRAFT_NOT_PUBLISHED','artifacts':[{'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(b).hexdigest()} for p,b in outputs.items()],
        'cards':cards,'new_image_generation_calls':0,'renderer_sha256':sha(Path(__file__)),
        'threads_style':'User-designated Muse three-part rewrite; no older author copy overwritten'}
    preserve(story_path.parent/'build-receipt.json',(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps({'post_id':story['post_id'],'files':7,'status':'DRAFT'},ensure_ascii=False))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--story',required=True);build(p.parse_args().story)
