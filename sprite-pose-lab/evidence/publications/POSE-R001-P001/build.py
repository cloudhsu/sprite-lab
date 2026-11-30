"""P001 only: six cards from real R001 evidence, no image-model calls.

Existing layer renderers hard-code layer story IDs/catalog. This story-owned
adapter keeps its real-input mapping here and uses the shared series reader.
Evidence cards may show a declared display crop; raw sprite bytes stay intact.
"""
from pathlib import Path
import hashlib
import io
import json
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
LABELS = ['主題封面','當時問題','對照觀察','處理流程','結果與限制','這次心得']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def preserve_write(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError('Existing author/content artifact differs; retain before revision: '+str(path))
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(data)


def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',size)


def wrapped(draw,text,xy,width,size=31,fill='#203c42',gap=14):
    x,y=xy
    face=font(size)
    for paragraph in text.split('\n'):
        line=''
        for char in paragraph:
            if draw.textlength(line+char,font=face)>width and line:
                draw.text((x,y),line,font=face,fill=fill)
                y+=size+gap
                line=char
            else:
                line+=char
        draw.text((x,y),line,font=face,fill=fill)
        y+=size+gap
    return y


def panel(canvas,source,box,crop=None):
    image=Image.open(source).convert('RGBA')
    if crop:
        image=image.crop(tuple(crop))
    x,y,w,h=box
    layer=Image.new('RGBA',(w,h),'#e6ece5')
    scale=min(w/image.width,h/image.height)
    image=image.resize((round(image.width*scale),round(image.height*scale)),Image.Resampling.LANCZOS)
    layer.alpha_composite(image,((w-image.width)//2,(h-image.height)//2))
    canvas.alpha_composite(layer,(x,y))


def main():
    story=json.loads((BASE/'story.json').read_text(encoding='utf-8'))
    facts=json.loads((APP/'evidence/experiments/R001/outcome.json').read_text(encoding='utf-8'))
    assert facts['counts']['image_calls']==story['asserted_image_calls']==2
    assert facts['counts']['raw_images']==story['asserted_raw_images']==2
    assert facts['counts']['program_flagged_images']==2 and facts['counts']['ai_pose_defect_images']==2
    assert facts['counts']['automatic_retries']==0 and facts['counts']['owner_reviewed_images']==0
    assert all(a['native_size']==[1254,1254] for a in facts['arms'])
    assert facts['owner_review']['status']=='NOT_REVIEWED'
    for row in story['sources']:
        assert sha(APP/row['path'])==row['sha256'],row['path']
    binding=json.loads((APP/'evidence/amendments/OWNER-R001-20261130/binding.json').read_text(encoding='utf-8'))
    assert len(binding['accepted_artifacts'])==2 and binding['preferred_artifact']=='B'
    registry=json.loads((ROOT/'lab-registry.json').read_text(encoding='utf-8'))
    lab=next(x for x in registry['labs'] if x['id']=='pose')
    theme=lab['theme']
    assert story['theme']==theme
    out=APP/'devlogs'/story['folder']
    separator='═'*22+'\nThreads：主文與依序回覆\n'+'═'*22
    assert story['facebook'].startswith('【'+theme+'】\n')
    assert len(story['threads'])==3
    copy=story['facebook'].strip()+'\n\n'+separator+'\n\n'+'\n\n'.join(story['threads'])+'\n'
    preserve_write(out/'發文內容.txt',copy.encode('utf-8'))
    report=[]
    for index,card in enumerate(story['cards']):
        canvas=Image.new('RGBA',(1080,1350),'#f2f4ed')
        draw=ImageDraw.Draw(canvas)
        draw.text((58,44),'2D 精靈圖研究',font=font(31),fill='#5c776f')
        draw.text((58,92),'骨架引導整圖實驗',font=font(66),fill='#203c42')
        wrapped(draw,card['title'],(58,190),960,size=39,gap=12)
        for image in card.get('images',[]):
            panel(canvas,APP/image['path'],image['box'],image.get('display_crop'))
        for block in card.get('text',[]):
            end=wrapped(draw,block['text'],tuple(block['xy']),block.get('width',960),size=block.get('size',30),gap=block.get('gap',13))
            assert end<1270,('Text overflow',index,end)
        draw.line((58,1260,1022,1260),fill='#b9ccc0',width=2)
        draw.text((58,1280),story.get('footer','AI 生成研究圖｜單格探索｜作者尚未驗收'),font=font(24),fill='#58736a')
        buffer=io.BytesIO()
        canvas.convert('RGB').save(buffer,format='PNG')
        path=out/f'{index+1:02}_{LABELS[index]}.png'
        preserve_write(path,buffer.getvalue())
        report.append({'path':path.relative_to(APP).as_posix(),'sha256':sha(path),'size':[1080,1350],'sources':card.get('images',[])})
    meta_path=APP/'evidence/publications/POSE-SERIES/posts/P001/post.json'
    meta={'post_id':'P001','number':1,'title':story['title'],'folder':out.relative_to(APP).as_posix(),'status':'draft','series_theme':theme,
          'source_record':'evidence/publications/POSE-R001-P001/story.json','sources':story['sources'],'review_state':'DRAFT_AWAITING_ASTRA','published_platforms':[]}
    if not meta_path.exists():
        preserve_write(meta_path,(json.dumps(meta,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    series_path=APP/'devlogs/series.json'
    series=json.loads(series_path.read_text(encoding='utf-8'))
    entry={'post_id':'P001','path':story['folder'],'metadata':meta_path.relative_to(ROOT).as_posix()}
    if not any(e['post_id']=='P001' for e in series['entries']):
        series['entries'].append(entry)
        series_path.write_text(json.dumps(series,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    receipt={'status':'BUILT_DRAFT_NOT_PUBLISHED','image_generation_calls':0,'theme':theme,'cards':report,'article_sha256':sha(out/'發文內容.txt'),
             'display_rule':'Crops/scales only within labelled evidence-card presentation; original generated sprites unchanged.','rebuild_command':'python -X utf8 sprite-pose-lab/evidence/publications/POSE-R001-P001/build.py'}
    preserve_write(BASE/'build-receipt.json',(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    subprocess.run([sys.executable,'-X','utf8',str(ROOT/'tools/devlog_series.py'),'--lab','pose'],cwd=ROOT,check=True)
    print(json.dumps({'post_id':'P001','cards':len(report),'status':'DRAFT'}))


if __name__=='__main__':
    main()
