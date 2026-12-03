"""Version2 adds per-card provenance footer; v1 remains pinned for earlier posts."""
"""P002 real-evidence cards. Rendering helpers reuse the P001 adapter.

story.json hashes its exact renderer dependency and all inputs. Post TXT is
protected against silent overwrites; this is a local draft, never a publisher.
"""
from pathlib import Path
import hashlib
import importlib.util
import io
import json
import subprocess
import sys
from PIL import Image,ImageDraw

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
helper=BASE.parent/'POSE-R001-P001/build.py'
spec=importlib.util.spec_from_file_location('pose_card_render',helper)
render=importlib.util.module_from_spec(spec);spec.loader.exec_module(render)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main(base=BASE):
    base=Path(base).resolve()
    assert base.is_relative_to(APP/'evidence/publications')
    story=json.loads((base/'story.json').read_text(encoding='utf-8'))
    for row in story['sources']:assert sha(APP/row['path'])==row['sha256'],row['path']
    assert any(r['path']==helper.relative_to(APP).as_posix()for r in story['sources'])
    registry=json.loads((ROOT/'lab-registry.json').read_text(encoding='utf-8'))
    theme=next(l for l in registry['labs']if l['id']=='pose')['theme'];assert story['theme']==theme
    assert story['facebook'].startswith('【'+theme+'】') and len(story['threads'])==3 and len(story['cards'])==6
    out=APP/'devlogs'/story['folder']
    separator='═'*22+'\nThreads：主文與依序回覆\n'+'═'*22
    copy=story['facebook'].strip()+'\n\n'+separator+'\n\n'+'\n\n'.join(story['threads'])+'\n'
    render.preserve_write(out/'發文內容.txt',copy.encode('utf-8'))
    report=[]
    for i,card in enumerate(story['cards']):
        canvas=Image.new('RGBA',(1080,1350),'#f2f4ed');draw=ImageDraw.Draw(canvas)
        draw.text((58,44),'2D 精靈圖研究',font=render.font(31),fill='#5c776f')
        draw.text((58,92),'骨架引導整圖實驗',font=render.font(66),fill='#203c42')
        render.wrapped(draw,card['title'],(58,190),960,size=39,gap=12)
        for source in card.get('images',[]):render.panel(canvas,APP/source['path'],source['box'],source.get('display_crop'))
        for marker in card.get('boundary_marks',[]):
            source=card['images'][marker['source_index']];x,y,w,h=source['box']
            with Image.open(APP/source['path'])as native:sw,sh=native.size
            scale=min(w/sw,h/sh);iw,ih=round(sw*scale),round(sh*scale)
            left=x+(w-iw)//2;right=left+iw;line_y=y+(h-ih)//2+marker['native_y']*scale
            draw.line((left-12,line_y,left+2,line_y),fill='#df6524',width=4)
            draw.line((right-2,line_y,right+12,line_y),fill='#df6524',width=4)
            draw.text((x,y+h+3),'原格界 y418・檢視標記',font=render.font(19),fill='#a64c24')
        for text in card.get('text',[]):
            end=render.wrapped(draw,text['text'],tuple(text['xy']),text.get('width',960),size=text.get('size',30),gap=text.get('gap',13))
            assert end<1260,('Text overflow',i,end)
        draw.line((58,1260,1022,1260),fill='#b9ccc0',width=2)
        draw.text((58,1280),card.get('footer',story['footer']),font=render.font(23),fill='#58736a')
        buffer=io.BytesIO();canvas.convert('RGB').save(buffer,format='PNG')
        p=out/f'{i+1:02}_{render.LABELS[i]}.png';render.preserve_write(p,buffer.getvalue())
        report.append({'path':p.relative_to(APP).as_posix(),'sha256':sha(p),'size':[1080,1350],'sources':card.get('images',[])})
    meta_path=APP/f"evidence/publications/POSE-SERIES/posts/{story['post_id']}/post.json"
    meta={'post_id':story['post_id'],'number':story['number'],'title':story['title'],'folder':out.relative_to(APP).as_posix(),'status':'draft','series_theme':theme,'source_record':(base/'story.json').relative_to(APP).as_posix(),'sources':story['sources'],'review_state':'DRAFT_AWAITING_ASTRA','published_platforms':[]}
    if not meta_path.exists():render.preserve_write(meta_path,(json.dumps(meta,ensure_ascii=False,indent=2)+'\n').encode())
    series_path=APP/'devlogs/series.json';series=json.loads(series_path.read_text(encoding='utf-8'))
    if not any(e['post_id']==story['post_id']for e in series['entries']):
        series['entries'].append({'post_id':story['post_id'],'path':story['folder'],'metadata':meta_path.relative_to(ROOT).as_posix()})
        series_path.write_text(json.dumps(series,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    receipt={'status':'BUILT_LOCAL_DRAFT_NOT_PUBLISHED','cards':report,'article_sha256':sha(out/'發文內容.txt'),'image_generation_calls_for_cards':0,'counts':story['counts'],'art_changes':0,'renderer_dependency':str(helper),'rebuild_command':'python -X utf8 '+(base/'build.py').relative_to(ROOT).as_posix()}
    render.preserve_write(base/'build-receipt.json',(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n').encode())
    subprocess.run([sys.executable,'-X','utf8',str(ROOT/'tools/devlog_series.py'),'--lab','pose'],cwd=ROOT,check=True)
    print(json.dumps({'post_id':story['post_id'],'cards':6,'status':'DRAFT'}))


if __name__=='__main__':main()
