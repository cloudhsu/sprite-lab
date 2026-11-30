"""Copy exact native candidates and publish a partial/complete viewer projection.

No image generation, art edits, recentering or resizing. APNG and atlas are
derived exports; decoded animation pixels must equal the native PNG inputs.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
from PIL import Image, ImageDraw, ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
LABELS=['平常持劍','抬肘','舉劍過頭','前踏啟斬','主斬','隨揮','回收','回站姿']
TIMES=[90,90,140,65,65,95,110,90]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def exact_copy(src,dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():assert dest.read_bytes()==src.read_bytes(),'Refusing changed export'
    else:shutil.copyfile(src,dest)
    assert sha(src)==sha(dest)


def collect(complete=False):
    out=BASE/'exports/SE'
    entries=[]
    for n,label in enumerate(LABELS,1):
        frame=f'F{n:02}'
        src=BASE/f'attempts/POSE-R002-SE-{frame}-A01/raw.png'
        note='新格，作者尚未驗收。'
        if n==5:src=BASE/'inputs/anchor-B-F05.png';note='原R001/B逐位元沿用；此單格美術、姿勢和掌指已獲作者接受。'
        if n==8:src=out/'F01.png';note='逐位元重用F01，回站姿曝光，不算新圖。'
        dest=out/f'{frame}.png'
        guide=BASE/f'guides/SE-{frame}.png'
        if n==5:guide=APP/'evidence/experiments/R001/guides/B-skeleton-volume.png'
        if n==8:guide=BASE/'guides/SE-F01.png'
        row={'id':frame,'label':label,'duration_ms':TIMES[n-1],
             'guide':'../'+guide.relative_to(APP).as_posix() if guide.exists() else None,'raw':None,'note':note}
        if src.exists():
            with Image.open(src) as im:
                assert im.size==(1254,1254) and im.mode=='RGBA',f'Native canvas/mode mismatch: {frame}'
            exact_copy(src,dest)
            row.update(raw='../'+dest.relative_to(APP).as_posix(),sha256=sha(dest),source=src.relative_to(APP).as_posix())
        entries.append(row)
    ready=all(r['raw'] for r in entries)
    if complete:assert ready,'Incomplete sequence; no complete export'
    if complete:
        images=[Image.open(out/f'F{n:02}.png').convert('RGBA')for n in range(1,9)]
        apng=out/'atk01-SE-once.png'
        assert not apng.exists(),'Animation already exported; retain previous run'
        images[0].save(apng,save_all=True,append_images=images[1:],duration=TIMES,loop=1,disposal=0,blend=0)
        decoded=[]
        with Image.open(apng) as im:
            assert im.n_frames==8 and im.info['loop']==1
            for i,source in enumerate(images):
                im.seek(i);assert im.convert('RGBA').tobytes()==source.tobytes()
                assert im.info['duration']==TIMES[i]
                decoded.append({'frame':f'F{i+1:02}','duration_ms':im.info['duration'],'pixels_equal_native':True})
        atlas=Image.new('RGBA',(1254*8,1254))
        for i,im in enumerate(images):atlas.paste(im,(1254*i,0))
        atlas.save(out/'atk01-SE-atlas.png')
        save(BASE/'checks/animation-export.json',{'exposures':8,'unique_contents':len({r['sha256']for r in entries}),
             'new_image_calls':6,'total_ms':sum(TIMES),'loop_count':1,'decoded':decoded,'F05_exact_B':entries[4]['sha256']==sha(BASE/'inputs/anchor-B-F05.png'),
             'F08_exact_F01':entries[7]['sha256']==entries[0]['sha256'],'per_frame_art_transforms':[],'world_displacement_owner':'RUNTIME',
             'pivot':[627,959.7679596858778],'animation_sha256':sha(apng),'atlas_sha256':sha(out/'atk01-SE-atlas.png')})
    returned=sum((BASE/f'attempts/POSE-R002-SE-F{n:02}-A01/raw.png').exists()for n in [1,2,3,4,6,7])
    catalog=APP/'viewer/catalog.json';data=json.loads(catalog.read_text(encoding='utf-8'))
    stage=json.loads((BASE/'stage-state.json').read_text(encoding='utf-8')) if (BASE/'stage-state.json').exists() else {}
    seq={'id':'R002','kind':'sequence','status':f'SE：新圖{returned}/6；'+stage.get('message',('八曝光已組成，待AI連播與作者驗收。' if ready else '逐批生成中，缺格不播放。'))+' F05沿用已接受B；其他七向待後續階段。',
         'directions':{'SE':{'scope':'atk01：8曝光／7種內容／6張新圖；90/90/140/65/65/95/110/90ms，共745ms。主播放一次停F08，診斷循環另選。','frames':entries}},
         'summary':[['目標','完整atk01八方向，先SE後其餘七向'],['SE來源','F05保留B像素，F08 copy F01；其餘六格各一次'],['生成狀態',f'{returned}/6張新格已回傳'],['作者接受','只有原F05已接受；新格與動畫作者尚未驗收'],['座標','同一1254畫布、pivot、相機；無逐格置中或縮放']]}
    data['sequences']=[s for s in data.get('sequences',[]) if s['id']!='R002']+[seq]
    save(catalog,data)
    save(BASE/'exports/sequence-recipe.json',{'lab_id':'pose','experiment':'R002','direction':'SE','action':'atk01','ready':ready,'frames':entries,
       'pivot':[627,959.7679596858778],'canvas':[1254,1254],'world_displacement_owner':'RUNTIME','art_transforms':[],'owner_animation':'NOT_REVIEWED'})
    # Presentation contact only: all full cells receive the same scale.
    contact=Image.new('RGB',(1400,800),'#e5ebe4');draw=ImageDraw.Draw(contact);font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',23)
    for i,r in enumerate(entries):
        x=(i%4)*350;y=(i//4)*400
        if r['raw']:
            im=Image.open(out/(r['id']+'.png')).convert('RGBA').resize((350,350),Image.Resampling.LANCZOS)
            contact.paste(im,(x,y+40),im)
        draw.text((x+8,y+5),r['id']+' '+r['label'],font=font,fill='#24483f')
    contact.save(BASE/'exports/SE-contact.png')
    print(json.dumps({'ready':ready,'new_raws':returned,'frames_available':sum(bool(r['raw'])for r in entries)}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--complete',action='store_true');collect(parser.parse_args().complete)
