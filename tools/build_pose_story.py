"""Guarded real-source Pose cards, including read-only rebuilds after relocation."""
from pathlib import Path
import argparse,hashlib,importlib.util,io,json,subprocess,sys
from PIL import Image,ImageDraw
from evidence_paths import REPO,resolve_lab_reference
from devlog_headings import number_post_headings
import add_cover_logo

APP=REPO/'sprite-pose-lab'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def source_path(value):
    if value.startswith('@repo/'):
        p=(REPO/value[6:]).resolve()
        if not p.is_relative_to(REPO):raise ValueError('Source outside repo')
        return p
    return resolve_lab_reference(APP,value)

def build(path,write=False):
    path=Path(path).resolve();base=path.parent
    if not base.is_relative_to(APP/'research/publications'):raise ValueError('Story must be in Pose research/publications')
    story=json.loads(path.read_text('utf-8'))
    for row in story['sources']:
        if sha(source_path(row['path']))!=row['sha256']:raise ValueError('Changed source: '+row['path'])
    for assertion in story.get('assertions',[]):
        value=json.loads(source_path(assertion['path']).read_text('utf-8'))
        for key in assertion['keys']:value=value[key]
        if 'contains'in assertion:
            if assertion['contains']not in value:raise ValueError('Text evidence assertion failed')
        elif value!=assertion['value']:raise ValueError('Evidence assertion failed')
    registry=json.loads((REPO/'lab-registry.json').read_text('utf-8'));lab=next(x for x in registry['labs']if x['id']=='pose')
    if story['theme']!=lab['theme']or len(story['cards'])!=6 or len(story['threads'])!=3:raise ValueError('Series format mismatch')
    helper=APP/'research/publications/POSE-R001-P001/build.py';spec=importlib.util.spec_from_file_location('pose_card_render',helper);render=importlib.util.module_from_spec(spec);spec.loader.exec_module(render)
    out=APP/'devlogs'/story['folder']
    if not out.resolve().is_relative_to(APP/'devlogs')or not out.name.startswith(story['post_id']+'_'):raise ValueError('Article destination')
    separator='═'*22+'\nThreads：主文與依序回覆\n'+'═'*22
    content=story['facebook'].strip()+'\n\n'+separator+'\n\n'+'\n\n'.join(story['threads'])+'\n';artifacts={out/'發文內容.txt':number_post_headings(content.encode('utf-8'),story['theme'],story['number'])};cards=[]
    for i,card in enumerate(story['cards']):
        canvas=Image.new('RGBA',(1080,1350),'#f2f4ed');draw=ImageDraw.Draw(canvas)
        draw.text((58,44),'2D 精靈圖研究',font=render.font(31),fill='#5c776f');draw.text((58,92),'骨架引導整圖實驗',font=render.font(66),fill='#203c42')
        render.wrapped(draw,card['title'],(58,190),960,size=39,gap=12)
        for image in card.get('images',[]):render.panel(canvas,source_path(image['path']),image['box'],image.get('display_crop'))
        for text in card.get('text',[]):
            end=render.wrapped(draw,text['text'],tuple(text['xy']),text.get('width',960),size=text.get('size',30),gap=text.get('gap',13))
            if end>=1260:raise ValueError('Card text overflow')
        draw.line((58,1260,1022,1260),fill='#b9ccc0',width=2);draw.text((58,1280),card.get('footer',story['footer']),font=render.font(23),fill='#58736a')
        if i==0:add_cover_logo.apply(canvas)  # owner 2026-12-13: every cover carries the CloudBox logo
        buffer=io.BytesIO();canvas.convert('RGB').save(buffer,format='PNG');dest=out/f'{i+1:02}_{render.LABELS[i]}.png';artifacts[dest]=buffer.getvalue()
        cards.append({'path':dest.relative_to(APP).as_posix(),'sha256':hashlib.sha256(buffer.getvalue()).hexdigest(),'size':[1080,1350],'sources':card.get('images',[])})
    # Check every existing author artifact before writing even one missing file.
    for target,data in artifacts.items():
        if target.exists()and target.read_bytes()!=data:raise ValueError('Preserve author artifact before revision: '+str(target))
        if not write and not target.exists():raise ValueError('Missing artifact: '+str(target))
    if write:
        for target,data in artifacts.items():render.preserve_write(target,data)
        meta_path=REPO/lab['post_metadata_root']/story['post_id']/'post.json'
        meta={'post_id':story['post_id'],'number':story['number'],'title':story['title'],'folder':out.relative_to(APP).as_posix(),'status':'draft','series_theme':story['theme'],
              'source_record':path.relative_to(APP).as_posix(),'sources':story['sources'],'review_state':'DRAFT_AWAITING_ASTRA','published_platforms':[],'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
        if not meta_path.exists():render.preserve_write(meta_path,(json.dumps(meta,ensure_ascii=False,indent=2)+'\n').encode())
        series_path=APP/'devlogs/series.json';series=json.loads(series_path.read_text('utf-8'))
        if not any(x['post_id']==story['post_id']for x in series['entries']):
            series['entries'].append({'post_id':story['post_id'],'path':story['folder'],'metadata':meta_path.relative_to(REPO).as_posix()});series_path.write_text(json.dumps(series,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        receipt={'status':'BUILT_LOCAL_DRAFT_NOT_PUBLISHED','cards':cards,'article_sha256':hashlib.sha256(artifacts[out/'發文內容.txt']).hexdigest(),'image_generation_calls_for_cards':0,'counts':story['counts'],
                 'art_changes':0,'renderer_dependency':str(helper),'renderer_sha256':sha(Path(__file__)),'rebuild_command':'python -B -X utf8 tools/build_pose_story.py --story '+path.relative_to(REPO).as_posix()+' --write'}
        render.preserve_write(base/'build-receipt.json',(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps({'post':story['post_id'],'cards':6,'mode':'WRITE_DRAFT'if write else'EXACT_REBUILD_CHECK','image_calls':0}))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--story',required=True,type=Path);parser.add_argument('--write',action='store_true');args=parser.parse_args();build(args.story,args.write)
